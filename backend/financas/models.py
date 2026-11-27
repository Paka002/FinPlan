"""Finanças do cliente: transações (entidade multidimensional), metas,
investimentos e os domínios controlados (categorias e tipos)."""
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from contas.models import Cliente

POSITIVO = [MinValueValidator(0.01)]
NAO_NEGATIVO = [MinValueValidator(0)]


class CategoriaTransacao(models.Model):
    class Tipo(models.TextChoices):
        RECEITA = "receita", "Receita"
        DESPESA = "despesa", "Despesa"

    id = models.SmallAutoField(primary_key=True)
    nome = models.CharField(max_length=60, unique=True)
    tipo = models.CharField(max_length=10, choices=Tipo.choices)
    ativa = models.BooleanField(default=True)

    class Meta:
        db_table = "categoria_transacao"
        ordering = ["tipo", "id"]
        verbose_name = "categoria de transação"
        verbose_name_plural = "categorias de transação"

    def __str__(self):
        return self.nome


class Transacao(models.Model):
    """Entidade multidimensional: cada fato (valor) é analisado pelas
    dimensões cliente × categoria (e seu tipo) × tempo (mês/ano)."""

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name="transacoes")
    categoria = models.ForeignKey(CategoriaTransacao, on_delete=models.PROTECT, related_name="transacoes")
    descricao = models.CharField(max_length=255)
    valor = models.DecimalField(max_digits=14, decimal_places=2, validators=POSITIVO)
    data_transacao = models.DateField()
    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "transacao"
        ordering = ["-data_transacao", "-id"]
        indexes = [models.Index(fields=["cliente", "data_transacao"])]
        verbose_name = "transação"
        verbose_name_plural = "transações"

    @property
    def tipo(self):
        return self.categoria.tipo

    def __str__(self):
        return f"{self.data_transacao} {self.descricao} {self.valor}"


class MetaFinanceira(models.Model):
    class Status(models.TextChoices):
        ATIVA = "ativa", "Ativa"
        CONCLUIDA = "concluida", "Concluída"
        CANCELADA = "cancelada", "Cancelada"

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name="metas")
    nome = models.CharField(max_length=100)
    valor_alvo = models.DecimalField(max_digits=14, decimal_places=2, validators=POSITIVO)
    valor_acumulado = models.DecimalField(max_digits=14, decimal_places=2, default=0, validators=NAO_NEGATIVO)
    data_limite = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ATIVA)
    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "meta_financeira"
        ordering = ["status", "data_limite"]
        verbose_name = "meta financeira"
        verbose_name_plural = "metas financeiras"

    def __str__(self):
        return self.nome


class TipoInvestimento(models.Model):
    id = models.SmallAutoField(primary_key=True)
    nome = models.CharField(max_length=60, unique=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        db_table = "tipo_investimento"
        ordering = ["id"]
        verbose_name = "tipo de investimento"
        verbose_name_plural = "tipos de investimento"

    def __str__(self):
        return self.nome


class Investimento(models.Model):
    class Status(models.TextChoices):
        ATIVO = "ativo", "Ativo"
        RESGATADO = "resgatado", "Resgatado"

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name="investimentos")
    tipo = models.ForeignKey(TipoInvestimento, on_delete=models.PROTECT, related_name="investimentos")
    nome_ativo = models.CharField(max_length=100)
    valor_aplicado = models.DecimalField(max_digits=14, decimal_places=2, validators=POSITIVO)
    data_aplicacao = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ATIVO)

    class Meta:
        db_table = "investimento"
        ordering = ["-data_aplicacao", "-id"]

    def __str__(self):
        return self.nome_ativo

    def valor_em(self, data):
        """Último valor de mercado registrado até `data` (ou o valor
        aplicado, se ainda não houver histórico)."""
        if data < self.data_aplicacao:
            return None
        hist = [h for h in self.historico.all() if h.data_referencia <= data]
        if hist:
            return max(hist, key=lambda h: h.data_referencia).valor_mercado
        return self.valor_aplicado

    @property
    def valor_atual(self):
        return self.valor_em(timezone.localdate())


class HistoricoInvestimento(models.Model):
    investimento = models.ForeignKey(Investimento, on_delete=models.CASCADE, related_name="historico")
    data_referencia = models.DateField()
    valor_mercado = models.DecimalField(max_digits=14, decimal_places=2, validators=NAO_NEGATIVO)

    class Meta:
        db_table = "historico_investimento"
        ordering = ["data_referencia"]
        constraints = [
            models.UniqueConstraint(
                fields=["investimento", "data_referencia"], name="uq_historico_inv_data"
            )
        ]
        verbose_name = "histórico de investimento"
