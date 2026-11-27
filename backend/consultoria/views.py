from django.db import transaction
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from contas.models import Consultor
from contas.permissions import IsCliente, IsConsultor
from financas import analise
from financas.models import MetaFinanceira
from financas.serializers import MetaFinanceiraSerializer
from financas.views import meses_da_requisicao, parse_data

from .models import LimiteOrcamentario, Mensagem, Planejamento, VinculoConsultoria
from .serializers import (
    ConsultorPublicoSerializer,
    MensagemSerializer,
    PlanejamentoSerializer,
    VinculoSerializer,
)


def vinculo_do_usuario(request, pk, exigir_ativo=False):
    vinculo = get_object_or_404(
        VinculoConsultoria.objects.select_related("cliente__usuario", "consultor__usuario"), pk=pk
    )
    if not vinculo.participa(request.user):
        raise PermissionDenied("Você não participa deste vínculo de consultoria.")
    if exigir_ativo and vinculo.status != VinculoConsultoria.Status.ATIVO:
        raise ValidationError({"detail": "O vínculo de consultoria não está ativo."})
    return vinculo


def vinculo_ativo_com_cliente(request, cliente_id):
    """Garante que o consultor logado possui vínculo ativo com o cliente."""
    vinculo = (
        VinculoConsultoria.objects.select_related("cliente__usuario")
        .filter(consultor=request.user.consultor, cliente_id=cliente_id, status="ativo")
        .first()
    )
    if not vinculo:
        raise PermissionDenied("O cliente não possui vínculo ativo de consultoria com você.")
    return vinculo


# ------------------------------------------------------------ consultores
class ConsultorListView(generics.ListAPIView):
    """GET /api/v1/consultores/ - consultores disponíveis (VIN001)."""

    serializer_class = ConsultorPublicoSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        return (
            Consultor.objects.select_related("usuario")
            .filter(usuario__status_cadastro="ativo")
            .annotate(clientes_ativos=Count("vinculos", filter=Q(vinculos__status="ativo")))
            .order_by("usuario__nome_completo")
        )


# ------------------------------------------------------------ vínculos
class VinculoListCreateView(generics.ListCreateAPIView):
    """GET: vínculos do usuário logado. POST (cliente): solicitar
    consultoria a um consultor -> vínculo 'pendente'."""

    serializer_class = VinculoSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        u = self.request.user
        return VinculoConsultoria.objects.filter(
            Q(cliente_id=u.pk) | Q(consultor_id=u.pk)
        ).select_related("cliente__usuario", "consultor__usuario")

    def perform_create(self, serializer):
        if not hasattr(self.request.user, "cliente"):
            raise PermissionDenied("Apenas clientes podem solicitar consultoria.")
        cliente = self.request.user.cliente
        if VinculoConsultoria.objects.filter(cliente=cliente, status__in=["pendente", "ativo"]).exists():
            raise ValidationError({"detail": "Você já possui uma consultoria ativa ou pendente."})
        consultor = serializer.validated_data["consultor"]
        serializer.save(cliente=cliente, valor_mensal=consultor.valor_mensal)


class VinculoAcaoView(APIView):
    """POST /api/v1/vinculos/<id>/<acao>/ com acao em
    aceitar | recusar (consultor) e encerrar (qualquer das partes)."""

    def post(self, request, pk, acao):
        vinculo = vinculo_do_usuario(request, pk)
        agora = timezone.now()
        eh_consultor = request.user.pk == vinculo.consultor_id
        S = VinculoConsultoria.Status
        if acao in ("aceitar", "recusar"):
            if not eh_consultor:
                raise PermissionDenied("Apenas o consultor pode responder à solicitação.")
            if vinculo.status != S.PENDENTE:
                raise ValidationError({"detail": "A solicitação não está pendente."})
            if acao == "aceitar":
                vinculo.status, vinculo.iniciado_em = S.ATIVO, agora
            else:
                vinculo.status, vinculo.encerrado_em = S.RECUSADO, agora
        elif acao == "encerrar":
            if vinculo.status not in (S.PENDENTE, S.ATIVO):
                raise ValidationError({"detail": "O vínculo já está encerrado."})
            vinculo.status, vinculo.encerrado_em = S.ENCERRADO, agora
        else:
            raise ValidationError({"detail": "Ação inválida."})
        vinculo.save()
        return Response(VinculoSerializer(vinculo).data)


# ------------------------------------------------------------ mensagens
class MensagemListCreateView(APIView):
    """GET/POST /api/v1/vinculos/<id>/mensagens/ - CHT001. O GET marca
    como lidas as mensagens recebidas. Parâmetro opcional ?apos=<id>
    devolve apenas mensagens mais novas (usado na atualização periódica)."""

    def get(self, request, pk):
        vinculo = vinculo_do_usuario(request, pk)
        Mensagem.objects.filter(vinculo=vinculo, lida_em__isnull=True).exclude(
            remetente=request.user
        ).update(lida_em=timezone.now())
        qs = vinculo.mensagens.select_related("remetente")
        if request.query_params.get("apos"):
            qs = qs.filter(id__gt=request.query_params["apos"])
        return Response({
            "vinculo": VinculoSerializer(vinculo).data,
            "mensagens": MensagemSerializer(qs, many=True, context={"request": request}).data,
        })

    def post(self, request, pk):
        vinculo = vinculo_do_usuario(request, pk, exigir_ativo=True)
        ser = MensagemSerializer(data=request.data, context={"request": request})
        ser.is_valid(raise_exception=True)
        ser.save(vinculo=vinculo, remetente=request.user)
        return Response(ser.data, status=status.HTTP_201_CREATED)


# ------------------------------------------------------------ planejamentos
class PlanejamentoListCreateView(APIView):
    """GET/POST /api/v1/vinculos/<id>/planejamentos/ - PLN001/PLN002.
    O POST (consultor) cria uma nova versão e marca a anterior como
    substituída."""

    def get(self, request, pk):
        vinculo = vinculo_do_usuario(request, pk)
        qs = vinculo.planejamentos.prefetch_related("limites__categoria")
        return Response(PlanejamentoSerializer(qs, many=True).data)

    @transaction.atomic
    def post(self, request, pk):
        vinculo = vinculo_do_usuario(request, pk, exigir_ativo=True)
        if request.user.pk != vinculo.consultor_id:
            raise PermissionDenied("Apenas o consultor pode criar planejamentos.")
        ser = PlanejamentoSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ultima = vinculo.planejamentos.order_by("-numero_versao").first()
        vinculo.planejamentos.exclude(status="substituido").update(status="substituido")
        plan = Planejamento.objects.create(
            vinculo=vinculo,
            numero_versao=(ultima.numero_versao + 1) if ultima else 1,
            observacoes=ser.validated_data.get("observacoes", ""),
        )
        LimiteOrcamentario.objects.bulk_create([
            LimiteOrcamentario(planejamento=plan, **lim) for lim in ser.validated_data["limites"]
        ])
        return Response(PlanejamentoSerializer(plan).data, status=status.HTTP_201_CREATED)


class PlanejamentoVisualizarView(APIView):
    """POST /api/v1/planejamentos/<id>/visualizar/ - cliente confirma
    que visualizou a recomendação."""

    permission_classes = [IsCliente]

    def post(self, request, pk):
        plan = get_object_or_404(Planejamento, pk=pk, vinculo__cliente=request.user.cliente)
        if plan.status == Planejamento.Status.ENVIADO:
            plan.status = Planejamento.Status.VISUALIZADO
            plan.save()
        return Response(PlanejamentoSerializer(plan).data)


# ------------------------------------------------------------ área do consultor
def resumo_cliente(vinculo, usuario_consultor):
    cliente = vinculo.cliente
    alertas = analise.alertas(cliente)
    score = analise.score_saude_financeira(cliente)
    ult = analise.ultima_interacao(cliente)
    return {
        "cliente_id": cliente.pk,
        "vinculo_id": vinculo.id,
        "nome": cliente.usuario.nome_completo,
        "email": cliente.usuario.email,
        "status_engajamento": analise.status_engajamento(cliente),
        "ultima_interacao": ult,
        "alertas": alertas,
        "gasto_elevado": any(a["tipo"] == "gasto_elevado" for a in alertas),
        "score": score["valor"] if score else None,
        "mensagens_nao_lidas": vinculo.mensagens.filter(lida_em__isnull=True)
        .exclude(remetente=usuario_consultor).count(),
        "cliente_desde": vinculo.iniciado_em,
        "mes_atual": analise.resumo_mes(cliente),
    }


class PainelClientesView(APIView):
    """GET /api/v1/consultor/clientes/ - PCL001"""

    permission_classes = [IsConsultor]

    def get(self, request):
        vinculos = VinculoConsultoria.objects.filter(
            consultor=request.user.consultor, status="ativo"
        ).select_related("cliente__usuario")
        clientes = [resumo_cliente(v, request.user) for v in vinculos]
        clientes.sort(key=lambda c: (not c["alertas"], c["nome"]))
        return Response(clientes)


class DashboardConsultorView(APIView):
    """GET /api/v1/dashboard/consultor/ - DCO001"""

    permission_classes = [IsConsultor]

    def get(self, request):
        consultor = request.user.consultor
        vinculos = VinculoConsultoria.objects.filter(consultor=consultor).select_related("cliente__usuario")
        ativos = [v for v in vinculos if v.status == "ativo"]
        pendentes = [v for v in vinculos if v.status == "pendente"]
        resumos = [resumo_cliente(v, request.user) for v in ativos]
        scores = [r["score"] for r in resumos if r["score"] is not None]

        # faturamento: soma dos valores mensais dos vínculos ativos em cada mês
        meses = analise.ultimos_meses(6)
        faturamento = []
        for m in meses:
            fim = analise.fim_mes(m)
            total = sum(
                float(v.valor_mensal) for v in vinculos
                if v.iniciado_em and v.iniciado_em.date() <= fim
                and (v.encerrado_em is None or v.encerrado_em.date() >= m)
            )
            faturamento.append(round(total, 2))
        hoje = timezone.localdate()
        novos_mes = sum(
            1 for v in ativos if v.iniciado_em and v.iniciado_em.date() >= analise.inicio_mes(hoje)
        )
        return Response({
            "clientes_ativos": len(ativos),
            "faturamento_mes": faturamento[-1],
            "faturamento_serie": {"rotulos": [analise.rotulo_mes(m) for m in meses], "valores": faturamento},
            "novos_clientes_mes": novos_mes,
            "pedidos_pendentes": VinculoSerializer(pendentes, many=True).data,
            "clientes_com_alerta": sum(1 for r in resumos if r["alertas"]),
            "clientes_engajados": sum(1 for r in resumos if r["status_engajamento"] == "Ativo"),
            "score_medio": round(sum(scores) / len(scores)) if scores else None,
            "mensagens_nao_lidas": sum(r["mensagens_nao_lidas"] for r in resumos),
            "planejamentos_enviados": Planejamento.objects.filter(vinculo__consultor=consultor).count(),
            "distribuicao_scores": [
                {"nome": r["nome"], "score": r["score"]} for r in resumos if r["score"] is not None
            ],
        })


class AnalisePerfilView(APIView):
    """GET /api/v1/consultor/clientes/<cliente_id>/analise/ - ANL001"""

    permission_classes = [IsConsultor]

    def get(self, request, cliente_id):
        vinculo = vinculo_ativo_com_cliente(request, cliente_id)
        cliente = vinculo.cliente
        meses = analise.ultimos_meses(12)
        plan = analise.planejamento_vigente(cliente)
        return Response({
            "cliente": {
                "id": cliente.pk,
                "nome": cliente.usuario.nome_completo,
                "email": cliente.usuario.email,
                "telefone": cliente.usuario.telefone,
                "cliente_desde": vinculo.iniciado_em,
            },
            "vinculo_id": vinculo.id,
            "status_engajamento": analise.status_engajamento(cliente),
            "score": analise.score_saude_financeira(cliente),
            "tabela": analise.tabela_categoria_mes(cliente, meses),
            "padroes_consumo": analise.padroes_consumo(cliente),
            "mes_atual": analise.resumo_mes(cliente),
            "alertas": analise.alertas(cliente),
            "investimentos": analise.resumo_investimentos(cliente),
            "metas": MetaFinanceiraSerializer(
                MetaFinanceira.objects.filter(cliente=cliente, status="ativa"), many=True
            ).data,
            "planejamento": {
                **PlanejamentoSerializer(plan).data,
                "comparacao": analise.comparar_com_planejamento(cliente, plan),
            } if plan else None,
        })


class RelatorioClienteView(APIView):
    """GET /api/v1/consultor/clientes/<cliente_id>/relatorio/?inicio=&fim=
    REL001 - relatório de evolução patrimonial do período."""

    permission_classes = [IsConsultor]

    def get(self, request, cliente_id):
        vinculo = vinculo_ativo_com_cliente(request, cliente_id)
        cliente = vinculo.cliente
        if not (request.query_params.get("inicio") and request.query_params.get("fim")):
            raise ValidationError({"detail": "Informe a data inicial e a data final."})
        inicio = parse_data(request.query_params["inicio"], "inicio")
        fim = parse_data(request.query_params["fim"], "fim")
        meses = meses_da_requisicao(request)
        tabela = analise.tabela_categoria_mes(cliente, meses)
        receitas, despesas = analise.totais_periodo(cliente, inicio, fim)
        sem_dados = not receitas and not despesas
        evolucao = analise.evolucao_patrimonial(cliente, meses)
        patrimonio_ini = evolucao[0]["investido"] if evolucao else 0
        patrimonio_fim = evolucao[-1]["investido"] if evolucao else 0
        return Response({
            "cliente": {"id": cliente.pk, "nome": cliente.usuario.nome_completo, "email": cliente.usuario.email},
            "consultor": request.user.nome_completo,
            "periodo": {"inicio": inicio, "fim": fim},
            "gerado_em": timezone.now(),
            "sem_dados": sem_dados,
            "resumo": {
                "receitas": analise.dec(receitas),
                "despesas": analise.dec(despesas),
                "saldo": analise.dec(receitas - despesas),
                "patrimonio_inicio": patrimonio_ini,
                "patrimonio_fim": patrimonio_fim,
                "variacao_patrimonio": round(patrimonio_fim - patrimonio_ini, 2),
            },
            "tabela": tabela,
            "evolucao_patrimonial": evolucao,
            "investimentos": analise.resumo_investimentos(cliente),
            "metas": MetaFinanceiraSerializer(MetaFinanceira.objects.filter(cliente=cliente), many=True).data,
            "score": analise.score_saude_financeira(cliente),
        })
