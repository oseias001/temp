from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Scammer, Report, Evidence, Validation
from .forms import ReportForm, ScammerForm, EvidenceForm, CustomUserCreationForm

def home(request):
    query = request.GET.get('q', '')
    
    # Por padrão, apenas scammers aprovados são visíveis publicamente
    if request.user.is_superuser:
        scammers = Scammer.objects.all().order_by('-id')
    else:
        scammers = Scammer.objects.filter(is_approved=True).order_by('-id')
    
    if query:
        # Tenta limpar a query para buscar apenas números (para CPF/Telefone)
        clean_query = ''.join(filter(str.isdigit, query))
        
        scammers = scammers.filter(
            Q(name__icontains=query) |
            Q(phone__icontains=query) |
            Q(phone__icontains=clean_query) | # Busca por números limpos também
            Q(cpf__icontains=query) |
            Q(cpf__icontains=clean_query)
        ).distinct()

    context = {
        'scammers': scammers,
        'query': query
    }
    return render(request, 'core/home.html', context)

def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Conta criada com sucesso para {username}! Você já pode fazer login.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'core/signup.html', {'form': form})

@login_required
def add_report(request):
    if request.method == 'POST':
        scammer_form = ScammerForm(request.POST)
        report_form = ReportForm(request.POST)
        
        if scammer_form.is_valid() and report_form.is_valid():
            # Create or get scammer
            # Se já existir um scammer com esse telefone, deveríamos usar o existente?
            # Por simplificação, o form salva um novo. Idealmente verificaria duplicatas.
            # O ScammerForm é ModelForm, ele tenta salvar novo.
            
            scammer = scammer_form.save(commit=False)
            scammer.is_approved = False # Garante que nasça desaprovado
            scammer.save()
            
            # Create report
            report = report_form.save(commit=False)
            report.scammer = scammer
            report.author = request.user
            report.save()
            
            # Handle multiple image uploads
            images = request.FILES.getlist('image')
            for image in images:
                Evidence.objects.create(report=report, image=image)
            
            messages.success(request, 'Denúncia enviada para análise! Ela será publicada na lista após verificação da moderação.')
            return redirect('home')
    else:
        scammer_form = ScammerForm()
        report_form = ReportForm()
    
    context = {
        'scammer_form': scammer_form,
        'report_form': report_form,
    }
    return render(request, 'core/add_report.html', context)

def report_detail(request, pk):
    # Superuser vê tudo, usuário comum só vê aprovados (ou se tiver link direto, ok, mas mascarado)
    scammer = get_object_or_404(Scammer, pk=pk)
    
    if not scammer.is_approved and not request.user.is_superuser:
        messages.warning(request, 'Esta denúncia está em análise pela moderação.')
        return redirect('home')
    
    # Processar novo comentário (Report)
    if request.method == 'POST' and request.user.is_authenticated:
        report_form = ReportForm(request.POST)
        if report_form.is_valid():
            report = report_form.save(commit=False)
            report.scammer = scammer
            report.author = request.user
            report.save()
            
            # Processar imagens
            images = request.FILES.getlist('image')
            for image in images:
                Evidence.objects.create(report=report, image=image)
            
            messages.success(request, 'Seu relato foi adicionado com sucesso.')
            return redirect('report_detail', pk=pk)
    else:
        report_form = ReportForm()

    # Verificar validação
    user_has_validated = False
    validation_count = scammer.validations.count()
    
    if request.user.is_authenticated:
        user_has_validated = Validation.objects.filter(scammer=scammer, user=request.user).exists()
    
    reports = scammer.reports.all().order_by('-created_at')

    context = {
        'scammer': scammer,
        'reports': reports,
        'report_form': report_form,
        'user_has_validated': user_has_validated,
        'validation_count': validation_count
    }
    return render(request, 'core/report_detail.html', context)

@login_required
def validate_scammer(request, pk):
    scammer = get_object_or_404(Scammer, pk=pk)
    if not scammer.is_approved and not request.user.is_superuser:
        return redirect('home')

    validation = Validation.objects.filter(scammer=scammer, user=request.user).first()
    if validation:
        validation.delete()
        messages.info(request, 'Validação removida.')
    else:
        Validation.objects.create(scammer=scammer, user=request.user)
        messages.success(request, 'Você validou esta denúncia.')
        
    return redirect('report_detail', pk=pk)

@login_required
def approve_scammer(request, pk):
    if not request.user.is_superuser:
        messages.error(request, 'Ação não permitida.')
        return redirect('home')
    
    scammer = get_object_or_404(Scammer, pk=pk)
    scammer.is_approved = True
    scammer.save()
    messages.success(request, f'Denúncia contra {scammer.name} aprovada e publicada!')
    
    # Redireciona para o dashboard se vier de lá, senão para o detalhe
    next_page = request.GET.get('next')
    if next_page == 'dashboard':
        return redirect('moderation_dashboard')
    return redirect('report_detail', pk=pk)

@login_required
def moderation_dashboard(request):
    if not request.user.is_superuser:
        messages.error(request, 'Acesso restrito a administradores.')
        return redirect('home')
    
    pending_scammers = Scammer.objects.filter(is_approved=False).order_by('-id')
    
    context = {
        'pending_scammers': pending_scammers
    }
    return render(request, 'core/moderation_dashboard.html', context)

# Placeholder views
@login_required
def delete_scammer(request, pk):
    if not request.user.is_superuser:
        messages.error(request, 'Ação não permitida.')
        return redirect('home')
    
    scammer = get_object_or_404(Scammer, pk=pk)
    name = scammer.name
    scammer.delete()
    messages.success(request, f'O registro de {name} foi excluído permanentemente.')
    
    # Se estava no dashboard, volta pra lá. Se estava no detalhe, vai pra home.
    # Mas como deletou, detalhe não existe mais.
    if request.META.get('HTTP_REFERER') and 'moderation' in request.META.get('HTTP_REFERER'):
        return redirect('moderation_dashboard')
    return redirect('home')

@login_required
def delete_report(request, pk):
    if not request.user.is_superuser:
        messages.error(request, 'Ação não permitida.')
        return redirect('home')
    
    report = get_object_or_404(Report, pk=pk)
    scammer_pk = report.scammer.pk
    report.delete()
    messages.success(request, 'Relato removido com sucesso.')
    return redirect('report_detail', pk=scammer_pk)

@login_required
def edit_scammer(request, pk):
    # Placeholder melhorado
    messages.info(request, 'Funcionalidade de edição em desenvolvimento.')
    return redirect('report_detail', pk=pk)
