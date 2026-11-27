"""Cálculos derivados (não armazenados no banco, conforme o DER):
totalizações da entidade multidimensional TRANSACAO, saldo, evolução
patrimonial, score de saúde financeira, alertas e engajamento."""
from datetime import date, timedelta
from decimal import Decimal

from django.db.models import Max, Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone

from .models import CategoriaTransacao, Investimento, MetaFinanceira, Transacao

ZERO = Decimal("0")
NOMES_MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


# ------------------------------------------------------------------ datas
def inicio_mes(d):
    return d.replace(day=1)


def fim_mes(d):
    prox = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
    return prox - timedelta(days=1)


def somar_meses(d, n):
    m = d.month - 1 + n
    return date(d.year + m // 12, m % 12 + 1, 1)


def ultimos_meses(qtd, referencia=None):
    """Lista com o 1º dia dos `qtd` últimos meses, do mais antigo ao atual."""
    ref = inicio_mes(referencia or timezone.localdate())
    return [somar_meses(ref, -i) for i in range(qtd - 1, -1, -1)]


def meses_entre(inicio, fim):
    atual, saida = inicio_mes(inicio), []
    while atual <= fim:
        saida.append(atual)
        atual = somar_meses(atual, 1)
    return saida


def rotulo_mes(d):
    return f"{NOMES_MESES[d.month - 1]}/{str(d.year)[2:]}"


def dec(v):
    return float(round(v or ZERO, 2))


def brl(v):
    """Formata um valor no padrão monetário brasileiro (R$ 1.234,56)."""
    return "R$ " + f"{float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ------------------------------------------------------- totalizações
def totais_periodo(cliente, inicio, fim):
    qs = Transacao.objects.filter(cliente=cliente, data_transacao__range=(inicio, fim))
    receitas = qs.filter(categoria__tipo="receita").aggregate(t=Sum("valor"))["t"] or ZERO
    despesas = qs.filter(categoria__tipo="despesa").aggregate(t=Sum("valor"))["t"] or ZERO
    return receitas, despesas


def resumo_mes(cliente, referencia=None):
    ref = referencia or timezone.localdate()
    receitas, despesas = totais_periodo(cliente, inicio_mes(ref), fim_mes(ref))
    return {"receitas": dec(receitas), "despesas": dec(despesas), "saldo": dec(receitas - despesas)}


def saldo_acumulado(cliente):
    receitas, despesas = totais_periodo(cliente, date(1900, 1, 1), date(2999, 12, 31))
    return receitas - despesas


def tabela_categoria_mes(cliente, meses):
    """Tabela cruzada (pivot) CATEGORIA × MÊS com totais por linha, por
    coluna e total geral, separada por tipo (receita/despesa)."""
    inicio, fim = meses[0], fim_mes(meses[-1])
    dados = (
        Transacao.objects.filter(cliente=cliente, data_transacao__range=(inicio, fim))
        .annotate(mes=TruncMonth("data_transacao"))
        .values("mes", "categoria_id")
        .annotate(total=Sum("valor"))
    )
    celulas = {}
    for d in dados:
        mes = d["mes"].date() if hasattr(d["mes"], "date") else d["mes"]
        celulas[(d["categoria_id"], mes)] = d["total"]

    linhas = []
    tot_col = {"receita": [ZERO] * len(meses), "despesa": [ZERO] * len(meses)}
    for cat in CategoriaTransacao.objects.all():
        valores = [celulas.get((cat.id, m), ZERO) for m in meses]
        if not any(valores) and not cat.ativa:
            continue
        for i, v in enumerate(valores):
            tot_col[cat.tipo][i] += v
        linhas.append({
            "categoria_id": cat.id,
            "categoria": cat.nome,
            "tipo": cat.tipo,
            "valores": [dec(v) for v in valores],
            "total": dec(sum(valores)),
            "media": dec(sum(valores) / len(meses)),
        })
    receitas, despesas = tot_col["receita"], tot_col["despesa"]
    return {
        "meses": [m.isoformat() for m in meses],
        "rotulos": [rotulo_mes(m) for m in meses],
        "linhas": linhas,
        "totais": {
            "receitas": [dec(v) for v in receitas],
            "despesas": [dec(v) for v in despesas],
            "saldo": [dec(r - d) for r, d in zip(receitas, despesas)],
        },
        "total_geral": {
            "receitas": dec(sum(receitas)),
            "despesas": dec(sum(despesas)),
            "saldo": dec(sum(receitas) - sum(despesas)),
        },
    }


def gastos_por_categoria(cliente, inicio, fim):
    dados = (
        Transacao.objects.filter(
            cliente=cliente, categoria__tipo="despesa", data_transacao__range=(inicio, fim)
        )
        .values("categoria_id", "categoria__nome")
        .annotate(total=Sum("valor"))
        .order_by("-total")
    )
    return [
        {"categoria_id": d["categoria_id"], "categoria": d["categoria__nome"], "total": dec(d["total"])}
        for d in dados
    ]


# ------------------------------------------------------- investimentos
def investimentos_do(cliente):
    return Investimento.objects.filter(cliente=cliente).select_related("tipo").prefetch_related("historico")


def patrimonio_investido(cliente, data=None, investimentos=None):
    data = data or timezone.localdate()
    total = ZERO
    for inv in investimentos if investimentos is not None else investimentos_do(cliente):
        if inv.status == "resgatado" and inv.historico.all() and data > max(
            h.data_referencia for h in inv.historico.all()
        ):
            continue
        v = inv.valor_em(data)
        if v is not None:
            total += v
    return total


def evolucao_patrimonial(cliente, meses):
    invs = list(investimentos_do(cliente))
    pontos = []
    for m in meses:
        fim = min(fim_mes(m), timezone.localdate())
        pontos.append({
            "mes": m.isoformat(),
            "rotulo": rotulo_mes(m),
            "investido": dec(patrimonio_investido(cliente, fim, invs)),
            "aplicado": dec(sum((i.valor_aplicado for i in invs if i.data_aplicacao <= fim), ZERO)),
        })
    return pontos


def resumo_investimentos(cliente):
    itens, total_aplicado, total_atual = [], ZERO, ZERO
    por_tipo = {}
    for inv in investimentos_do(cliente):
        atual = inv.valor_atual or ZERO
        if inv.status == "ativo":
            total_aplicado += inv.valor_aplicado
            total_atual += atual
            por_tipo[inv.tipo.nome] = por_tipo.get(inv.tipo.nome, ZERO) + atual
        rent = (atual / inv.valor_aplicado - 1) * 100 if inv.valor_aplicado else ZERO
        itens.append({
            "id": inv.id,
            "nome_ativo": inv.nome_ativo,
            "tipo": inv.tipo.nome,
            "status": inv.status,
            "valor_aplicado": dec(inv.valor_aplicado),
            "valor_atual": dec(atual),
            "rentabilidade_pct": dec(rent),
        })
    return {
        "itens": itens,
        "total_aplicado": dec(total_aplicado),
        "total_atual": dec(total_atual),
        "rentabilidade_pct": dec((total_atual / total_aplicado - 1) * 100) if total_aplicado else 0.0,
        "por_tipo": [{"tipo": k, "total": dec(v)} for k, v in por_tipo.items()],
    }


# ------------------------------------------------------- metas
def progresso_meta(meta):
    pct = float(meta.valor_acumulado / meta.valor_alvo * 100) if meta.valor_alvo else 0.0
    hoje = timezone.localdate()
    meses_rest = max((meta.data_limite.year - hoje.year) * 12 + meta.data_limite.month - hoje.month, 1)
    falta = max(meta.valor_alvo - meta.valor_acumulado, ZERO)
    return {
        "progresso_pct": round(min(pct, 100.0), 1),
        "valor_faltante": dec(falta),
        "meses_restantes": meses_rest if meta.data_limite >= hoje else 0,
        "economia_mensal_necessaria": dec(falta / meses_rest) if meta.data_limite >= hoje else dec(falta),
    }


# ------------------------------------------------------- score / alertas
def score_saude_financeira(cliente):
    """Score de 0 a 1000, calculado sobre os últimos 3 meses:
      - até 500 pts: taxa de poupança ((receitas - despesas) / receitas);
        30% ou mais de poupança vale a pontuação máxima;
      - até 300 pts: reserva investida, medida em meses de despesa
        (6 meses de despesas investidos = pontuação máxima);
      - até 200 pts: disciplina, proporção dos 3 meses em que as
        despesas não superaram as receitas.
    Retorna None se o cliente tiver menos de 30 dias de histórico."""
    primeira = Transacao.objects.filter(cliente=cliente).order_by("data_transacao").first()
    hoje = timezone.localdate()
    if not primeira or (hoje - primeira.data_transacao).days < 30:
        return None

    meses = ultimos_meses(3)
    receitas, despesas = totais_periodo(cliente, meses[0], hoje)
    taxa = (receitas - despesas) / receitas if receitas else Decimal("-1")
    p_poupanca = max(min(taxa / Decimal("0.30"), 1), 0) * 500

    desp_media = despesas / 3 if despesas else Decimal("1")
    reserva_meses = patrimonio_investido(cliente) / desp_media
    p_reserva = min(reserva_meses / 6, 1) * 300

    meses_ok = 0
    for m in meses:
        r, d = totais_periodo(cliente, m, fim_mes(m))
        if d <= r:
            meses_ok += 1
    p_disciplina = Decimal(meses_ok) / 3 * 200

    total = int(round(p_poupanca + p_reserva + p_disciplina))
    if total >= 750:
        faixa = "Excelente"
    elif total >= 500:
        faixa = "Boa"
    elif total >= 300:
        faixa = "Atenção"
    else:
        faixa = "Crítica"
    return {
        "valor": total,
        "faixa": faixa,
        "componentes": {
            "poupanca": int(round(p_poupanca)),
            "reserva": int(round(p_reserva)),
            "disciplina": int(round(p_disciplina)),
        },
        "taxa_poupanca_pct": dec(taxa * 100),
        "reserva_meses": dec(reserva_meses),
    }


def comparar_com_planejamento(cliente, planejamento, referencia=None):
    """Compara os gastos do mês com os limites do planejamento."""
    if not planejamento:
        return []
    ref = referencia or timezone.localdate()
    gastos = {g["categoria_id"]: g["total"] for g in gastos_por_categoria(cliente, inicio_mes(ref), fim_mes(ref))}
    saida = []
    for lim in planejamento.limites.select_related("categoria"):
        gasto = gastos.get(lim.categoria_id, 0.0)
        limite = dec(lim.valor_limite_mensal)
        saida.append({
            "categoria_id": lim.categoria_id,
            "categoria": lim.categoria.nome,
            "limite": limite,
            "gasto": gasto,
            "percentual": round(gasto / limite * 100, 1) if limite else (100.0 if gasto else 0.0),
            "excedido": gasto > limite,
        })
    return saida


def planejamento_vigente(cliente):
    from consultoria.models import Planejamento

    return (
        Planejamento.objects.filter(vinculo__cliente=cliente, vinculo__status="ativo")
        .exclude(status="substituido")
        .order_by("-numero_versao")
        .first()
    )


def alertas(cliente):
    saida = []
    mes = resumo_mes(cliente)
    if mes["receitas"] and mes["despesas"] > 0.9 * mes["receitas"]:
        saida.append({
            "tipo": "gasto_elevado",
            "mensagem": f"Gasto elevado: despesas do mês ({brl(mes['despesas'])}) acima de 90% das receitas ({brl(mes['receitas'])}).",
        })
    elif not mes["receitas"] and mes["despesas"]:
        saida.append({"tipo": "gasto_elevado", "mensagem": "Despesas registradas no mês sem nenhuma receita."})
    for c in comparar_com_planejamento(cliente, planejamento_vigente(cliente)):
        if c["excedido"]:
            saida.append({
                "tipo": "limite_excedido",
                "mensagem": f"Limite de {c['categoria']} excedido: gasto de {brl(c['gasto'])} para um limite de {brl(c['limite'])}.",
            })
    for meta in MetaFinanceira.objects.filter(cliente=cliente, status="ativa"):
        if meta.data_limite < timezone.localdate():
            saida.append({"tipo": "meta_vencida", "mensagem": f"A meta \"{meta.nome}\" passou da data-limite."})
    return saida


def ultima_interacao(cliente):
    from consultoria.models import Mensagem

    datas = [
        Transacao.objects.filter(cliente=cliente).aggregate(m=Max("criado_em"))["m"],
        Mensagem.objects.filter(remetente_id=cliente.pk).aggregate(m=Max("enviada_em"))["m"],
    ]
    datas = [d for d in datas if d]
    return max(datas) if datas else None


def status_engajamento(cliente):
    ult = ultima_interacao(cliente)
    if ult and (timezone.now() - ult).days <= 30:
        return "Ativo"
    return "Inativo"


def padroes_consumo(cliente):
    """Padrões simples: maior categoria de gasto, maior variação entre o
    trimestre atual e o anterior, e média mensal de despesas."""
    meses = ultimos_meses(6)
    tabela = tabela_categoria_mes(cliente, meses)
    despesas = [l for l in tabela["linhas"] if l["tipo"] == "despesa" and l["total"]]
    if not despesas:
        return []
    padroes = []
    maior = max(despesas, key=lambda l: l["total"])
    total_desp = tabela["total_geral"]["despesas"] or 1
    padroes.append(
        f"{maior['categoria']} é a maior categoria de gasto ({maior['total'] / total_desp * 100:.0f}% das despesas dos últimos 6 meses)."
    )
    variacoes = []
    for l in despesas:
        ant, atual = sum(l["valores"][:3]), sum(l["valores"][3:])
        if ant > 0:
            variacoes.append(((atual - ant) / ant * 100, l["categoria"]))
    if variacoes:
        var, cat = max(variacoes, key=lambda v: abs(v[0]))
        direcao = "aumentaram" if var > 0 else "diminuíram"
        padroes.append(f"Os gastos com {cat} {direcao} {abs(var):.0f}% no último trimestre em relação ao anterior.")
    media = sum(tabela["totais"]["despesas"]) / len(meses)
    padroes.append(f"Média mensal de despesas: {brl(media)}.")
    return padroes
