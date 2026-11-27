"""Gera docs/entrega/Casos_de_Uso_v2.docx a partir do template do Moodle.

Uso: python gerar_casos_de_uso.py   (requer python-docx)
"""
import copy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from conteudo_casos_de_uso import CASOS, CONCEITOS
from docx_util import add_runs, figura, remover, remover_depois, tabela

RAIZ = Path(__file__).resolve().parents[2]
TEMPLATE = RAIZ / "template_casos_de_uso.docx"
TELAS = RAIZ / "docs" / "telas"
SAIDA = RAIZ / "docs" / "entrega" / "Casos_de_Uso_v2.docx"
SISTEMA = "Plataforma Integrada de Finanças Pessoais e Consultoria de Investimentos"


def substituir_texto(par, novo):
    """Troca o texto do parágrafo preservando a formatação do primeiro run."""
    runs = par.runs
    if not runs:
        par.add_run(novo)
        return
    runs[0].text = novo
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def main():
    doc = Document(TEMPLATE)
    corpo = doc.element.body
    pars = doc.paragraphs

    # ---------------- capa
    capa = pars[0]
    for r in capa.runs:
        r.text = ""
    capa.runs[0].text = "Especificação de Casos de Uso para"
    capa.runs[0].add_break()
    capa.add_run("Entrega Final")
    substituir_texto(pars[1], SISTEMA)
    trocas = {"x.y": "2.0", "Nome do sistema": "FinPlan - Finanças Pessoais e Consultoria",
              "Nome do documento": "Especificação de Casos de Uso", "17/02/80": "25/11/2026",
              "Nome do arquivo": "Casos_de_Uso_v2.docx"}
    for secao in doc.sections:
        for parte in (secao.header, secao.first_page_header, secao.footer):
            for r in parte._element.iter(qn("w:t")):
                for velho, novo in trocas.items():
                    if velho in (r.text or ""):
                        r.text = r.text.replace(velho, novo)
    for r in corpo.iter(qn("w:t")):
        if (r.text or "").strip() == "x.y":
            r.text = r.text.replace("x.y", "2.0")

    # ---------------- histórico de revisões
    t = doc.tables[0]
    hist = [
        ("17/09/2026", "1.0", "Especificação inicial dos casos de uso.", "Bernardo, Gustavo, Paulo F., Paulo V."),
        ("25/11/2026", "2.0", "Revisão para a entrega final: adequação ao template, novos casos de uso "
         "(HOM001, TRN001, VIN001, VIN002, DCO001, PLN002, ACE001), inclusão do CPF, diagrama UML e "
         "protótipos obtidos do sistema implementado.", "Bernardo, Gustavo, Paulo F., Paulo V."),
    ]
    for i, linha in enumerate(hist, start=1):
        for j, v in enumerate(linha):
            c = t.rows[i].cells[j]
            c.text = ""
            add_runs(c.paragraphs[0], v, 9)
    for row in list(t.rows)[len(hist) + 1:]:
        row._tr.getparent().remove(row._tr)

    # ---------------- remove índice antigo e todo o conteúdo-exemplo
    primeiro_toc = next(p for p in doc.paragraphs if p.style.name.lower().startswith("toc"))
    indice = primeiro_toc._p.getprevious()
    remover_depois(indice)

    # ---------------- índice (manual)
    def h(texto, nivel):
        return doc.add_paragraph(texto, style=f"Heading {nivel}")

    def p(texto, estilo="Body Text"):
        par = doc.add_paragraph(style=estilo)
        add_runs(par, texto)
        return par

    itens = ["1 Apresentação", "   1.1 Objetivo", "   1.2 Escopo", "   1.3 Diagrama de Casos de Uso",
             "2 Conceitos Gerais", "   2.1 Dicionário de conceitos"]
    itens += [f"{i} {c['nome']} - {c['codigo']}" for i, c in enumerate(CASOS, start=3)]
    for it in itens:
        p(it, "Normal")
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ---------------- 1 Apresentação
    h("Apresentação", 1)
    h("Objetivo", 2)
    p("O objetivo deste documento é a especificação textual dos casos de uso da " + SISTEMA +
      ", detalhando o comportamento externo do sistema sob a perspectiva dos seus atores: Visitante, Cliente e "
      "Consultor Financeiro. Esta versão 2.0 corresponde ao sistema efetivamente implementado na entrega final; "
      "as telas apresentadas foram capturadas do próprio sistema.")
    h("Escopo", 2)
    p("A plataforma é uma aplicação web composta por uma API REST (Django + Django REST Framework, banco "
      "SQLite) e por um frontend em React que consome essa API. O Cliente registra receitas, despesas, metas e "
      "investimentos e acompanha sua situação em dashboards; pode contratar um Consultor Financeiro, que passa "
      "a acompanhar seus dados, conversar por mensagens, enviar planejamentos de gastos e gerar relatórios.")
    p("Fora do escopo (projeto acadêmico): integração com bancos e corretoras (Open Finance), cotações "
      "automáticas de ativos, pagamentos da consultoria, videoconferência e envio real de e-mails.")
    p("A tabela a seguir relaciona os casos de uso, os atores e as telas do sistema (numeração da proposta):")
    tabela(doc, ["Código", "Caso de uso", "Ator(es)", "Tela(s)"],
           [(c["codigo"], c["nome"], c["atores"].rstrip("."), c["telas"]) for c in CASOS],
           larguras=[2.0, 6.0, 4.0, 4.5])
    h("Diagrama de Casos de Uso", 2)
    figura(doc, RAIZ / "docs" / "casos_de_uso" / "diagrama_casos_de_uso.png",
           "Figura 1 - Diagrama UML de casos de uso", 15.5)

    # ---------------- 2 Conceitos
    h("Conceitos Gerais", 1)
    h("Dicionário de conceitos", 2)
    for nome, desc in CONCEITOS:
        p(f"**{nome}:** {desc}")

    # ---------------- casos de uso
    nfig = 2
    for c in CASOS:
        h(f"{c['nome']} - {c['codigo']}", 1)
        h("Breve Descrição", 2)
        p(c["descricao"], "Normal")
        h("Atores", 2)
        p(c["atores"], "Normal")
        h("Pré-Condições", 2)
        for item in c["pre"]:
            p(item, "Normal")
        h("Fluxo de Eventos", 2)
        h("Fluxo Básico", 3)
        n = 0
        for passo in c["basico"]:
            if isinstance(passo, list):
                for k, sub in enumerate(passo):
                    par = p(f"{chr(97 + k)}. {sub}", "Normal")
                    par.paragraph_format.left_indent = Cm(1.5)
            else:
                n += 1
                par = p(f"{n}. {passo}", "Normal")
                par.paragraph_format.left_indent = Cm(0.5)
        if c["figuras"]:
            p("A interação dá-se através do seguinte formato de tela:", "Normal")
            for arq, leg in c["figuras"]:
                figura(doc, TELAS / arq, f"Figura {nfig} - {leg}", 15)
                nfig += 1
        h("Fluxos Alternativos", 3)
        if not c["alternativos"]:
            p("Não aplicável.", "Normal")
        for k, (titulo, passos) in enumerate(c["alternativos"]):
            p(f"**{chr(97 + k)}. {titulo}**", "Normal")
            for j, ps in enumerate(passos, 1):
                par = p(f"{j}. {ps}", "Normal")
                par.paragraph_format.left_indent = Cm(1.0)
        h("Requerimentos Especiais", 3)
        for e in c["especiais"]:
            p(e, "Normal")
        h("Pós-Condições", 3)
        for e in c["pos"]:
            p(e, "Normal")
        h("Pontos de Extensão", 3)
        p("Nenhum.", "Normal")

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    doc.save(SAIDA)
    print("gerado", SAIDA)


if __name__ == "__main__":
    main()
