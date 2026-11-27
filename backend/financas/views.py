from datetime import date

from django.db import transaction as db_transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from contas.permissions import IsCliente

from . import analise
from .models import (
    CategoriaTransacao,
    HistoricoInvestimento,
    Investimento,
    MetaFinanceira,
    TipoInvestimento,
    Transacao,
)
from .serializers import (
    AporteSerializer,
    CategoriaTransacaoSerializer,
    HistoricoInvestimentoSerializer,
    InvestimentoSerializer,
    MetaFinanceiraSerializer,
    TipoInvestimentoSerializer,
    TransacaoSerializer,
)


def parse_data(valor, campo):
    if not valor:
        return None
    try:
        return date.fromisoformat(valor)
    except ValueError:
        raise ValidationError({campo: "Data inválida (use AAAA-MM-DD)."})


# ------------------------------------------------------------ domínios
class CategoriaListView(generics.ListAPIView):
    serializer_class = CategoriaTransacaoSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None
    queryset = CategoriaTransacao.objects.filter(ativa=True)


class TipoInvestimentoListView(generics.ListAPIView):
    serializer_class = TipoInvestimentoSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None
    queryset = TipoInvestimento.objects.filter(ativo=True)


# ------------------------------------------------------------ base
class DoClienteMixin:
    """Restringe o queryset aos registros do cliente logado e associa o
    cliente na criação."""

    permission_classes = [IsCliente]

    def get_queryset(self):
        return self.model.objects.filter(cliente=self.request.user.cliente)

    def perform_create(self, serializer):
        serializer.save(cliente=self.request.user.cliente)


# ------------------------------------------------------------ transações
class TransacaoListCreateView(DoClienteMixin, generics.ListCreateAPIView):
    """GET/POST /api/v1/transacoes/ - EXT001 / TRN001.
    Filtros: inicio, fim, categoria, tipo, busca, valor_min, valor_max."""

    model = Transacao
    serializer_class = TransacaoSerializer

    def get_queryset(self):
        qs = super().get_queryset().select_related("categoria")
        p = self.request.query_params
        if inicio := parse_data(p.get("inicio"), "inicio"):
            qs = qs.filter(data_transacao__gte=inicio)
        if fim := parse_data(p.get("fim"), "fim"):
            qs = qs.filter(data_transacao__lte=fim)
        if p.get("categoria"):
            qs = qs.filter(categoria_id=p["categoria"])
        if p.get("tipo") in ("receita", "despesa"):
            qs = qs.filter(categoria__tipo=p["tipo"])
        if p.get("busca"):
            qs = qs.filter(descricao__icontains=p["busca"])
        if p.get("valor_min"):
            qs = qs.filter(valor__gte=p["valor_min"])
        if p.get("valor_max"):
            qs = qs.filter(valor__lte=p["valor_max"])
        return qs

    def list(self, request, *args, **kwargs):
        qs = self.get_queryset()
        dados = self.get_serializer(qs, many=True).data
        receitas = sum(t["valor"] for t in dados if t["tipo"] == "receita")
        despesas = sum(t["valor"] for t in dados if t["tipo"] == "despesa")
        return Response({
            "resultados": dados,
            "totais": {
                "quantidade": len(dados),
                "receitas": round(receitas, 2),
                "despesas": round(despesas, 2),
                "saldo": round(receitas - despesas, 2),
            },
        })


class TransacaoDetailView(DoClienteMixin, generics.RetrieveUpdateDestroyAPIView):
    model = Transacao
    serializer_class = TransacaoSerializer


class TabelaCategoriaMesView(APIView):
    """GET /api/v1/transacoes/tabela/?meses=12 (ou ?inicio=&fim=)
    Tabela cruzada categoria × mês com totalizações (entidade
    multidimensional)."""

    permission_classes = [IsCliente]

    def get(self, request):
        meses = meses_da_requisicao(request)
        return Response(analise.tabela_categoria_mes(request.user.cliente, meses))


def meses_da_requisicao(request, padrao=12):
    p = request.query_params
    inicio, fim = parse_data(p.get("inicio"), "inicio"), parse_data(p.get("fim"), "fim")
    if inicio and fim:
        if fim < inicio:
            raise ValidationError({"fim": "A data final deve ser posterior à inicial."})
        meses = analise.meses_entre(inicio, fim)
        if len(meses) > 36:
            raise ValidationError({"inicio": "Período máximo de 36 meses."})
        return meses
    try:
        qtd = min(max(int(p.get("meses", padrao)), 1), 36)
    except ValueError:
        qtd = padrao
    return analise.ultimos_meses(qtd)


# ------------------------------------------------------------ metas
class MetaListCreateView(DoClienteMixin, generics.ListCreateAPIView):
    model = MetaFinanceira
    serializer_class = MetaFinanceiraSerializer
    pagination_class = None


class MetaDetailView(DoClienteMixin, generics.RetrieveUpdateDestroyAPIView):
    model = MetaFinanceira
    serializer_class = MetaFinanceiraSerializer


class MetaAporteView(APIView):
    """POST /api/v1/metas/<id>/aporte/ - registra um aporte (ou retirada,
    se negativo) na meta e conclui a meta ao atingir o valor-alvo."""

    permission_classes = [IsCliente]

    @db_transaction.atomic
    def post(self, request, pk):
        meta = get_object_or_404(MetaFinanceira, pk=pk, cliente=request.user.cliente)
        ser = AporteSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        novo = meta.valor_acumulado + ser.validated_data["valor"]
        if novo < 0:
            raise ValidationError({"valor": "A retirada é maior que o valor acumulado."})
        meta.valor_acumulado = novo
        if novo >= meta.valor_alvo:
            meta.status = MetaFinanceira.Status.CONCLUIDA
        elif meta.status == MetaFinanceira.Status.CONCLUIDA:
            meta.status = MetaFinanceira.Status.ATIVA
        meta.save()
        return Response(MetaFinanceiraSerializer(meta).data)


# ------------------------------------------------------------ investimentos
class InvestimentoListCreateView(DoClienteMixin, generics.ListCreateAPIView):
    model = Investimento
    serializer_class = InvestimentoSerializer
    pagination_class = None

    def get_queryset(self):
        return super().get_queryset().select_related("tipo").prefetch_related("historico")


class InvestimentoDetailView(DoClienteMixin, generics.RetrieveUpdateDestroyAPIView):
    model = Investimento
    serializer_class = InvestimentoSerializer


class HistoricoCreateView(APIView):
    """POST /api/v1/investimentos/<id>/historico/ - registra (ou atualiza)
    o valor de mercado do ativo em uma data de referência."""

    permission_classes = [IsCliente]

    def post(self, request, pk):
        inv = get_object_or_404(Investimento, pk=pk, cliente=request.user.cliente)
        ser = HistoricoInvestimentoSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        d = ser.validated_data["data_referencia"]
        if d < inv.data_aplicacao:
            raise ValidationError({"data_referencia": "Data anterior à aplicação."})
        HistoricoInvestimento.objects.update_or_create(
            investimento=inv, data_referencia=d,
            defaults={"valor_mercado": ser.validated_data["valor_mercado"]},
        )
        inv = Investimento.objects.prefetch_related("historico").get(pk=inv.pk)
        return Response(InvestimentoSerializer(inv).data, status=status.HTTP_201_CREATED)


class CarteiraResumoView(APIView):
    """GET /api/v1/investimentos/resumo/ - totais da carteira e evolução."""

    permission_classes = [IsCliente]

    def get(self, request):
        cliente = request.user.cliente
        return Response({
            **analise.resumo_investimentos(cliente),
            "evolucao": analise.evolucao_patrimonial(cliente, analise.ultimos_meses(12)),
        })


# ------------------------------------------------------------ dashboard
class DashboardClienteView(APIView):
    """GET /api/v1/dashboard/cliente/ - DAS001"""

    permission_classes = [IsCliente]

    def get(self, request):
        from consultoria.models import Mensagem, VinculoConsultoria
        from consultoria.serializers import PlanejamentoSerializer, VinculoSerializer

        cliente = request.user.cliente
        hoje = analise.timezone.localdate()
        meses = analise.ultimos_meses(6)
        tabela = analise.tabela_categoria_mes(cliente, meses)
        metas = MetaFinanceira.objects.filter(cliente=cliente, status="ativa")[:4]
        vinculo = VinculoConsultoria.objects.filter(
            cliente=cliente, status__in=["pendente", "ativo"]
        ).select_related("consultor__usuario").first()
        plan = analise.planejamento_vigente(cliente)
        nao_lidas = 0
        if vinculo:
            nao_lidas = Mensagem.objects.filter(vinculo=vinculo, lida_em__isnull=True).exclude(
                remetente=request.user
            ).count()
        carteira = analise.resumo_investimentos(cliente)
        return Response({
            "mes_atual": analise.resumo_mes(cliente),
            "saldo_acumulado": analise.dec(analise.saldo_acumulado(cliente)),
            "gastos_por_categoria": analise.gastos_por_categoria(
                cliente, analise.inicio_mes(hoje), analise.fim_mes(hoje)
            ),
            "serie_mensal": {
                "rotulos": tabela["rotulos"],
                "receitas": tabela["totais"]["receitas"],
                "despesas": tabela["totais"]["despesas"],
                "saldo": tabela["totais"]["saldo"],
            },
            "investimentos": {
                "total_aplicado": carteira["total_aplicado"],
                "total_atual": carteira["total_atual"],
                "rentabilidade_pct": carteira["rentabilidade_pct"],
            },
            "evolucao_patrimonial": analise.evolucao_patrimonial(cliente, analise.ultimos_meses(12)),
            "metas": MetaFinanceiraSerializer(metas, many=True).data,
            "alertas": analise.alertas(cliente),
            "score": analise.score_saude_financeira(cliente),
            "vinculo": VinculoSerializer(vinculo, context={"request": request}).data if vinculo else None,
            "mensagens_nao_lidas": nao_lidas,
            "planejamento": {
                **PlanejamentoSerializer(plan).data,
                "comparacao": analise.comparar_com_planejamento(cliente, plan),
            } if plan else None,
        })
