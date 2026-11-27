from django.utils import timezone
from rest_framework import serializers

from . import analise
from .models import (
    CategoriaTransacao,
    HistoricoInvestimento,
    Investimento,
    MetaFinanceira,
    TipoInvestimento,
    Transacao,
)


class CategoriaTransacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaTransacao
        fields = ["id", "nome", "tipo", "ativa"]


class TipoInvestimentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoInvestimento
        fields = ["id", "nome", "ativo"]


class TransacaoSerializer(serializers.ModelSerializer):
    categoria_nome = serializers.CharField(source="categoria.nome", read_only=True)
    tipo = serializers.CharField(source="categoria.tipo", read_only=True)

    class Meta:
        model = Transacao
        fields = ["id", "categoria", "categoria_nome", "tipo", "descricao", "valor", "data_transacao", "criado_em"]
        read_only_fields = ["criado_em"]

    def validate_valor(self, v):
        if v <= 0:
            raise serializers.ValidationError("O valor deve ser maior que zero.")
        return v

    def validate_categoria(self, c):
        if not c.ativa:
            raise serializers.ValidationError("Categoria inativa.")
        return c


class MetaFinanceiraSerializer(serializers.ModelSerializer):
    progresso = serializers.SerializerMethodField()

    class Meta:
        model = MetaFinanceira
        fields = ["id", "nome", "valor_alvo", "valor_acumulado", "data_limite", "status", "criado_em", "progresso"]
        read_only_fields = ["criado_em"]

    def get_progresso(self, obj):
        return analise.progresso_meta(obj)

    def validate_valor_alvo(self, v):
        if v <= 0:
            raise serializers.ValidationError("O valor-alvo deve ser maior que zero.")
        return v

    def validate_valor_acumulado(self, v):
        if v < 0:
            raise serializers.ValidationError("O valor acumulado não pode ser negativo.")
        return v

    def validate_data_limite(self, d):
        if (self.instance is None or self.instance.data_limite != d) and d <= timezone.localdate():
            raise serializers.ValidationError("A data-limite deve ser posterior à data atual.")
        return d


class AporteSerializer(serializers.Serializer):
    valor = serializers.DecimalField(max_digits=14, decimal_places=2)

    def validate_valor(self, v):
        if v == 0:
            raise serializers.ValidationError("Informe um valor diferente de zero.")
        return v


class HistoricoInvestimentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistoricoInvestimento
        fields = ["id", "data_referencia", "valor_mercado"]

    def validate_valor_mercado(self, v):
        if v < 0:
            raise serializers.ValidationError("O valor de mercado não pode ser negativo.")
        return v


class InvestimentoSerializer(serializers.ModelSerializer):
    tipo_nome = serializers.CharField(source="tipo.nome", read_only=True)
    valor_atual = serializers.SerializerMethodField()
    rentabilidade_pct = serializers.SerializerMethodField()
    historico = HistoricoInvestimentoSerializer(many=True, read_only=True)

    class Meta:
        model = Investimento
        fields = [
            "id", "tipo", "tipo_nome", "nome_ativo", "valor_aplicado", "data_aplicacao", "status",
            "valor_atual", "rentabilidade_pct", "historico",
        ]

    def get_valor_atual(self, obj):
        return analise.dec(obj.valor_atual)

    def get_rentabilidade_pct(self, obj):
        atual = obj.valor_atual or 0
        return analise.dec((atual / obj.valor_aplicado - 1) * 100) if obj.valor_aplicado else 0.0

    def validate_valor_aplicado(self, v):
        if v <= 0:
            raise serializers.ValidationError("O valor aplicado deve ser maior que zero.")
        return v

    def validate_data_aplicacao(self, d):
        if d > timezone.localdate():
            raise serializers.ValidationError("A data da aplicação não pode estar no futuro.")
        return d
