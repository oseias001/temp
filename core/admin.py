from django.contrib import admin
from .models import Scammer, Report, Evidence

# Para exibir as evidências dentro da página de denúncia no admin
class EvidenceInline(admin.TabularInline):
    model = Evidence
    extra = 1 # Quantos campos de upload extra exibir

@admin.register(Scammer)
class ScammerAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'report_count')
    search_fields = ('name', 'phone')

    # Função para contar as denúncias na lista do admin
    def report_count(self, obj):
        return obj.reports.count()
    report_count.short_description = 'Nº de Denúncias'

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('scammer', 'author', 'created_at')
    list_filter = ('created_at', 'scammer')
    search_fields = ('description', 'scammer__name', 'author__username')
    inlines = [EvidenceInline] # Adiciona o formulário de evidências aqui

@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ('report', 'image')
    list_filter = ('report__scammer__name',)
