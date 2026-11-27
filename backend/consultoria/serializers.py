from rest_framework import serializers

from contas.models import Consultor
from financas.models import CategoriaTransacao

from .models import LimiteOrcamentario, Mensagem, Planejamento, VinculoConsultoria


class ConsultorPublicoSerializer(serializers.ModelSerializer):
    """Dados do consultor exibidos ao cliente que procura consultoria."""

    id = serializers.IntegerField(source="usuario_id", read_only=True)
    nome = serializers.CharField(source="usuario.nome_completo", read_only=True)
    email = serializers.CharField(source="usuario.email", read_only=True)
    clientes_ativos = serializers.IntegerField(read_only=True)

    class Meta:
        model = Consultor
        fields = [
            "id", "nome", "email", "registro_profissional", "especialidade", "biografia",
            "valor_mensal", "clientes_ativos",
        ]


class VinculoSerializer(serializers.ModelSerializer):
    cliente_nome = serializers.CharField(source="cliente.usuario.nome_completo", read_only=True)
    consultor_nome = serializers.CharField(source="consultor.usuario.nome_completo", read_only=True)
    consultor_especialidade = serializers.CharField(source="consultor.especialidade", read_only=True)

    class Meta:
        model = VinculoConsultoria
        fields = [
            "id", "cliente", "cliente_nome", "consultor", "consultor_nome", "consultor_especialidade",
            "status", "valor_mensal", "solicitado_em", "iniciado_em", "encerrado_em",
        ]
        read_only_fields = [
            "cliente", "status", "valor_mensal", "solicitado_em", "iniciado_em", "encerrado_em",
        ]


class MensagemSerializer(serializers.ModelSerializer):
    remetente_nome = serializers.CharField(source="remetente.nome_completo", read_only=True)
    minha = serializers.SerializerMethodField()

    class Meta:
        model = Mensagem
        fields = ["id", "vinculo", "remetente", "remetente_nome", "conteudo", "enviada_em", "lida_em", "minha"]
        read_only_fields = ["vinculo", "remetente", "enviada_em", "lida_em"]

    def get_minha(self, obj):
        req = self.context.get("request")
        return bool(req and obj.remetente_id == req.user.pk)

    def validate_conteudo(self, v):
        v = v.strip()
        if not v:
            raise serializers.ValidationError("A mensagem não pode ser vazia.")
        return v


class LimiteSerializer(serializers.ModelSerializer):
    categoria_nome = serializers.CharField(source="categoria.nome", read_only=True)
    categoria = serializers.PrimaryKeyRelatedField(
        queryset=CategoriaTransacao.objects.filter(tipo="despesa", ativa=True)
    )

    class Meta:
        model = LimiteOrcamentario
        fields = ["categoria", "categoria_nome", "valor_limite_mensal"]

    def validate_valor_limite_mensal(self, v):
        if v < 0:
            raise serializers.ValidationError("O limite deve ser maior ou igual a zero.")
        return v


class PlanejamentoSerializer(serializers.ModelSerializer):
    limites = LimiteSerializer(many=True)
    consultor_nome = serializers.CharField(source="vinculo.consultor.usuario.nome_completo", read_only=True)
    cliente_nome = serializers.CharField(source="vinculo.cliente.usuario.nome_completo", read_only=True)
    total_limites = serializers.SerializerMethodField()

    class Meta:
        model = Planejamento
        fields = [
            "id", "vinculo", "numero_versao", "observacoes", "status", "criado_em",
            "consultor_nome", "cliente_nome", "limites", "total_limites",
        ]
        read_only_fields = ["vinculo", "numero_versao", "status", "criado_em"]

    def get_total_limites(self, obj):
        return float(sum(l.valor_limite_mensal for l in obj.limites.all()))

    def validate_limites(self, limites):
        if not limites:
            raise serializers.ValidationError("Informe ao menos um limite orçamentário.")
        cats = [l["categoria"].id for l in limites]
        if len(cats) != len(set(cats)):
            raise serializers.ValidationError("Cada categoria pode ter apenas um limite.")
        return limites
