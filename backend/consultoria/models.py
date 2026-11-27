"""Consultoria: vínculo (relação n:n Cliente × Consultor), mensagens e
planejamentos (com limites orçamentários: relação n:n Planejamento ×
Categoria)."""
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone

from contas.models import Cliente, Consultor, Usuario
from financas.models import CategoriaTransacao


class VinculoConsultoria(models.Model):
    class Status(models.TextChoices):
        PENDENTE = "pendente", "Pendente"
        ATIVO = "ativo", "Ativo"
        RECUSADO = "recusado", "Recusado"
        ENCERRADO = "encerrado", "Encerrado"

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name="vinculos")
    consultor = models.ForeignKey(Consultor, on_delete=models.CASCADE, related_name="vinculos")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDENTE)
    valor_mensal = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)],
        help_text="Valor mensal acordado (copiado do consultor no momento da solicitação).",
    )
    solicitado_em = models.DateTimeField(default=timezone.now)
    iniciado_em = models.DateTimeField(null=True, blank=True)
    encerrado_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "vinculo_consultoria"
        ordering = ["-solicitado_em"]
        constraints = [
            # no máximo um vínculo pendente/ativo por cliente
            models.UniqueConstraint(
                fields=["cliente"],
                condition=Q(status__in=["pendente", "ativo"]),
                name="uq_vinculo_aberto_por_cliente",
            )
        ]
        verbose_name = "vínculo de consultoria"
        verbose_name_plural = "vínculos de consultoria"

    def __str__(self):
        return f"{self.cliente} ↔ {self.consultor} ({self.status})"

    def participa(self, usuario):
        return usuario.pk in (self.cliente_id, self.consultor_id)


class Mensagem(models.Model):
    vinculo = models.ForeignKey(VinculoConsultoria, on_delete=models.CASCADE, related_name="mensagens")
    remetente = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="mensagens_enviadas")
    conteudo = models.CharField(max_length=1000)
    enviada_em = models.DateTimeField(default=timezone.now)
    lida_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "mensagem"
        ordering = ["enviada_em", "id"]


class Planejamento(models.Model):
    class Status(models.TextChoices):
        ENVIADO = "enviado", "Enviado"
        VISUALIZADO = "visualizado", "Visualizado"
        SUBSTITUIDO = "substituido", "Substituído"

    vinculo = models.ForeignKey(VinculoConsultoria, on_delete=models.CASCADE, related_name="planejamentos")
    numero_versao = models.PositiveIntegerField()
    observacoes = models.CharField(max_length=500, blank=True, default="")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ENVIADO)
    criado_em = models.DateTimeField(default=timezone.now)
    categorias = models.ManyToManyField(
        CategoriaTransacao, through="LimiteOrcamentario", related_name="planejamentos"
    )

    class Meta:
        db_table = "planejamento"
        ordering = ["-numero_versao"]
        constraints = [
            models.UniqueConstraint(fields=["vinculo", "numero_versao"], name="uq_planejamento_versao")
        ]


class LimiteOrcamentario(models.Model):
    planejamento = models.ForeignKey(Planejamento, on_delete=models.CASCADE, related_name="limites")
    categoria = models.ForeignKey(CategoriaTransacao, on_delete=models.PROTECT, related_name="limites")
    valor_limite_mensal = models.DecimalField(
        max_digits=14, decimal_places=2, validators=[MinValueValidator(0)]
    )

    class Meta:
        db_table = "limite_orcamentario"
        constraints = [
            models.UniqueConstraint(fields=["planejamento", "categoria"], name="uq_limite_categoria")
        ]
        verbose_name = "limite orçamentário"
