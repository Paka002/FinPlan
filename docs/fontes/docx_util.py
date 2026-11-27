"""Funções auxiliares para gerar os documentos .docx da entrega."""
import copy
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


def add_runs(par, texto, tamanho=None, cor=None):
    """Adiciona texto ao parágrafo; trechos entre **asteriscos** ficam em negrito
    e entre __sublinhados__ ficam em itálico."""
    for parte in re.split(r"(\*\*.+?\*\*|__.+?__)", texto):
        if not parte:
            continue
        if parte.startswith("**"):
            r = par.add_run(parte[2:-2]); r.bold = True
        elif parte.startswith("__"):
            r = par.add_run(parte[2:-2]); r.italic = True
        else:
            r = par.add_run(parte)
        if tamanho:
            r.font.size = Pt(tamanho)
        if cor:
            r.font.color.rgb = RGBColor.from_string(cor)
    return par


def remover_depois(elemento):
    """Remove todos os irmãos seguintes do elemento (exceto sectPr)."""
    prox = elemento.getnext()
    while prox is not None:
        seguinte = prox.getnext()
        if prox.tag != qn("w:sectPr"):
            prox.getparent().remove(prox)
        prox = seguinte


def remover(elemento):
    elemento.getparent().remove(elemento)


def quebra_pagina(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def tabela(doc, cabecalho, linhas, larguras=None, estilo="Table Grid", tamanho=9):
    t = doc.add_table(rows=1, cols=len(cabecalho))
    try:
        t.style = estilo
    except KeyError:
        pass
    bordas(t)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(cabecalho):
        c = t.rows[0].cells[i]
        c.text = ""
        add_runs(c.paragraphs[0], f"**{h}**", tamanho)
        sombrear(c, "D9EDEA")
    for linha in linhas:
        cells = t.add_row().cells
        for i, v in enumerate(linha):
            cells[i].text = ""
            add_runs(cells[i].paragraphs[0], str(v), tamanho)
    for row in t.rows:
        for c in row.cells:
            for par in c.paragraphs:
                par.alignment = WD_ALIGN_PARAGRAPH.LEFT
                par.paragraph_format.space_before = Pt(1)
                par.paragraph_format.space_after = Pt(1)
    if larguras:
        t.autofit = False
        grid = t._tbl.tblGrid
        for i, gc in enumerate(grid.findall(qn("w:gridCol"))):
            gc.set(qn("w:w"), str(int(larguras[i] * 567)))
        for row in t.rows:
            for i, w in enumerate(larguras):
                row.cells[i].width = Cm(w)
    return t


def bordas(t, cor="7A9E9A"):
    tblPr = t._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), cor)
        b.append(e)
    tblPr.append(b)


def sombrear(celula, cor):
    tcPr = celula._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor)
    tcPr.append(shd)


def figura(doc, caminho, legenda, largura_cm=16, altura_max_cm=19):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    from PIL import Image
    with Image.open(caminho) as im:
        proporcao = im.height / im.width
    if largura_cm * proporcao > altura_max_cm:
        p.add_run().add_picture(str(caminho), height=Cm(altura_max_cm))
    else:
        p.add_run().add_picture(str(caminho), width=Cm(largura_cm))
    lg = doc.add_paragraph()
    lg.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_runs(lg, legenda, 9)
    return p
