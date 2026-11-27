from django.contrib import admin

from .models import LimiteOrcamentario, Mensagem, Planejamento, VinculoConsultoria


class LimiteInline(admin.TabularInline):
    model = LimiteOrcamentario
    extra = 0


@admin.register(Planejamento)
class PlanejamentoAdmin(admin.ModelAdmin):
    list_display = ["vinculo", "numero_versao", "status", "criado_em"]
    inlines = [LimiteInline]


@admin.register(VinculoConsultoria)
class VinculoAdmin(admin.ModelAdmin):
    list_display = ["cliente", "consultor", "status", "valor_mensal", "iniciado_em"]


admin.site.register(Mensagem)
