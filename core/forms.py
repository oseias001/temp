# filepath: c:\Users\osile\OneDrive\Documentos\#Osilei\Consultnos\06 - Colletor\BlackList\core\forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Report, Scammer, Evidence

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Minimalist styling - delicate borders, clean design
        input_classes = 'w-full px-4 py-2.5 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 rounded-lg border border-gray-300 dark:border-gray-600 focus:outline-none focus:ring-1 focus:ring-red-500 focus:border-red-500 transition-all placeholder-gray-400 dark:placeholder-gray-500'
        
        self.fields['username'].widget.attrs.update({'class': input_classes, 'placeholder': 'Digite seu usuário'})
        self.fields['email'].widget.attrs.update({'class': input_classes, 'placeholder': 'seu@email.com'})
        self.fields['password1'].widget.attrs.update({'class': input_classes, 'placeholder': 'Crie uma senha'})
        self.fields['password2'].widget.attrs.update({'class': input_classes, 'placeholder': 'Confirme sua senha'})
        
        # Remover help_text dos campos de senha
        self.fields['password1'].help_text = None
        self.fields['password2'].help_text = None
        self.fields['username'].help_text = None

class CustomAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        input_classes = 'w-full px-4 py-2.5 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 rounded-lg border border-gray-300 dark:border-gray-600 focus:outline-none focus:ring-1 focus:ring-red-500 focus:border-red-500 transition-all placeholder-gray-400 dark:placeholder-gray-500'
        
        self.fields['username'].widget.attrs.update({'class': input_classes, 'placeholder': 'Usuário'})
        self.fields['password'].widget.attrs.update({'class': input_classes, 'placeholder': 'Senha'})

class ScammerForm(forms.ModelForm):
    class Meta:
        model = Scammer
        fields = ['name', 'phone']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        input_classes = 'w-full px-4 py-2.5 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 rounded-lg border border-gray-300 dark:border-gray-600 focus:outline-none focus:ring-1 focus:ring-red-500 focus:border-red-500 transition-all placeholder-gray-400 dark:placeholder-gray-500'
        
        self.fields['name'].widget.attrs.update({'class': input_classes, 'placeholder': 'Nome completo'})
        self.fields['phone'].widget.attrs.update({'class': input_classes, 'placeholder': '(00) 00000-0000'})

class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['description']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['description'].widget.attrs.update({
            'class': 'w-full px-4 py-3 bg-white dark:bg-gray-800 text-gray-900 dark:text-gray-100 rounded-lg border border-gray-300 dark:border-gray-600 focus:outline-none focus:ring-1 focus:ring-red-500 focus:border-red-500 transition-all placeholder-gray-400 dark:placeholder-gray-500 resize-none',
            'rows': 6,
            'placeholder': 'Descreva detalhadamente o golpe ou fraude...'
        })

class EvidenceForm(forms.ModelForm):
    class Meta:
        model = Evidence
        fields = ['image']