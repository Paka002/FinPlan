from django.contrib import admin

from .models import (CategoriaTransacao, HistoricoInvestimento, Investimento,
                     MetaFinanceira, TipoInvestimento, Transacao)


@admin.register(Transacao)
class TransacaoAdmin(admin.ModelAdmin):
    list_display = ["data_transacao", "cliente", "categoria", "descricao", "valor"]
    list_filter = ["categoria", "categoria__tipo"]
    search_fields = ["descricao"]


class HistoricoInline(admin.TabularInline):
    model = HistoricoInvestimento
    extra = 0


@admin.register(Investimento)
class InvestimentoAdmin(admin.ModelAdmin):
    list_display = ["nome_ativo", "cliente", "tipo", "valor_aplicado", "data_aplicacao", "status"]
    inlines = [HistoricoInline]


admin.site.register([CategoriaTransacao, TipoInvestimento, MetaFinanceira])
