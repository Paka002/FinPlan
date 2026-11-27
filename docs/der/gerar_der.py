"""Gera os artefatos do DER a partir de uma única especificação:
  - der_dbdesigner4.xml  (modelo no formato XML do DBDesigner 4)
  - der.mmd              (diagrama Mermaid, usado para gerar a imagem do DER)

Uso: python gerar_der.py
"""
from pathlib import Path
from xml.sax.saxutils import quoteattr

AQUI = Path(__file__).parent

# (nome, tipo, parâmetros, pk, nn, autoinc, fk_para)
T = {
    "usuario": [
        ("id_usuario", "BIGINT", "", 1, 1, 1, None),
        ("nome_completo", "VARCHAR", "(150)", 0, 1, 0, None),
        ("email", "VARCHAR", "(255)", 0, 1, 0, None),
        ("cpf", "CHAR", "(11)", 0, 0, 0, None),
        ("senha_hash", "VARCHAR", "(128)", 0, 1, 0, None),
        ("telefone", "VARCHAR", "(20)", 0, 0, 0, None),
        ("foto_perfil_url", "VARCHAR", "(500)", 0, 0, 0, None),
        ("status_cadastro", "VARCHAR", "(20)", 0, 1, 0, None),
        ("criado_em", "DATETIME", "", 0, 1, 0, None),
    ],
    "cliente": [("id_usuario", "BIGINT", "", 1, 1, 0, "usuario")],
    "consultor": [
        ("id_usuario", "BIGINT", "", 1, 1, 0, "usuario"),
        ("registro_profissional", "VARCHAR", "(30)", 0, 1, 0, None),
        ("cnpj", "CHAR", "(14)", 0, 0, 0, None),
        ("especialidade", "VARCHAR", "(120)", 0, 0, 0, None),
        ("biografia", "VARCHAR", "(500)", 0, 0, 0, None),
        ("valor_mensal", "DECIMAL", "(10,2)", 0, 1, 0, None),
    ],
    "categoria_transacao": [
        ("id_categoria", "SMALLINT", "", 1, 1, 1, None),
        ("nome", "VARCHAR", "(60)", 0, 1, 0, None),
        ("tipo", "VARCHAR", "(10)", 0, 1, 0, None),
        ("ativa", "BOOL", "", 0, 1, 0, None),
    ],
    "tipo_investimento": [
        ("id_tipo", "SMALLINT", "", 1, 1, 1, None),
        ("nome", "VARCHAR", "(60)", 0, 1, 0, None),
        ("ativo", "BOOL", "", 0, 1, 0, None),
    ],
    "transacao": [
        ("id_transacao", "BIGINT", "", 1, 1, 1, None),
        ("id_cliente", "BIGINT", "", 0, 1, 0, "cliente"),
        ("id_categoria", "SMALLINT", "", 0, 1, 0, "categoria_transacao"),
        ("descricao", "VARCHAR", "(255)", 0, 1, 0, None),
        ("valor", "DECIMAL", "(14,2)", 0, 1, 0, None),
        ("data_transacao", "DATE", "", 0, 1, 0, None),
        ("criado_em", "DATETIME", "", 0, 1, 0, None),
    ],
    "meta_financeira": [
        ("id_meta", "BIGINT", "", 1, 1, 1, None),
        ("id_cliente", "BIGINT", "", 0, 1, 0, "cliente"),
        ("nome", "VARCHAR", "(100)", 0, 1, 0, None),
        ("valor_alvo", "DECIMAL", "(14,2)", 0, 1, 0, None),
        ("valor_acumulado", "DECIMAL", "(14,2)", 0, 1, 0, None),
        ("data_limite", "DATE", "", 0, 1, 0, None),
        ("status", "VARCHAR", "(20)", 0, 1, 0, None),
        ("criado_em", "DATETIME", "", 0, 1, 0, None),
    ],
    "investimento": [
        ("id_investimento", "BIGINT", "", 1, 1, 1, None),
        ("id_cliente", "BIGINT", "", 0, 1, 0, "cliente"),
        ("id_tipo", "SMALLINT", "", 0, 1, 0, "tipo_investimento"),
        ("nome_ativo", "VARCHAR", "(100)", 0, 1, 0, None),
        ("valor_aplicado", "DECIMAL", "(14,2)", 0, 1, 0, None),
        ("data_aplicacao", "DATE", "", 0, 1, 0, None),
        ("status", "VARCHAR", "(20)", 0, 1, 0, None),
    ],
    "historico_investimento": [
        ("id_historico", "BIGINT", "", 1, 1, 1, None),
        ("id_investimento", "BIGINT", "", 0, 1, 0, "investimento"),
        ("data_referencia", "DATE", "", 0, 1, 0, None),
        ("valor_mercado", "DECIMAL", "(14,2)", 0, 1, 0, None),
    ],
    "vinculo_consultoria": [
        ("id_vinculo", "BIGINT", "", 1, 1, 1, None),
        ("id_cliente", "BIGINT", "", 0, 1, 0, "cliente"),
        ("id_consultor", "BIGINT", "", 0, 1, 0, "consultor"),
        ("status", "VARCHAR", "(20)", 0, 1, 0, None),
        ("valor_mensal", "DECIMAL", "(10,2)", 0, 1, 0, None),
        ("solicitado_em", "DATETIME", "", 0, 1, 0, None),
        ("iniciado_em", "DATETIME", "", 0, 0, 0, None),
        ("encerrado_em", "DATETIME", "", 0, 0, 0, None),
    ],
    "mensagem": [
        ("id_mensagem", "BIGINT", "", 1, 1, 1, None),
        ("id_vinculo", "BIGINT", "", 0, 1, 0, "vinculo_consultoria"),
        ("id_remetente", "BIGINT", "", 0, 1, 0, "usuario"),
        ("conteudo", "VARCHAR", "(1000)", 0, 1, 0, None),
        ("enviada_em", "DATETIME", "", 0, 1, 0, None),
        ("lida_em", "DATETIME", "", 0, 0, 0, None),
    ],
    "planejamento": [
        ("id_planejamento", "BIGINT", "", 1, 1, 1, None),
        ("id_vinculo", "BIGINT", "", 0, 1, 0, "vinculo_consultoria"),
        ("numero_versao", "INTEGER", "", 0, 1, 0, None),
        ("observacoes", "VARCHAR", "(500)", 0, 0, 0, None),
        ("status", "VARCHAR", "(20)", 0, 1, 0, None),
        ("criado_em", "DATETIME", "", 0, 1, 0, None),
    ],
    "limite_orcamentario": [
        ("id_limite", "BIGINT", "", 1, 1, 1, None),
        ("id_planejamento", "BIGINT", "", 0, 1, 0, "planejamento"),
        ("id_categoria", "SMALLINT", "", 0, 1, 0, "categoria_transacao"),
        ("valor_limite_mensal", "DECIMAL", "(14,2)", 0, 1, 0, None),
    ],
}

# posição (x, y) de cada tabela no canvas do DBDesigner
POS = {
    "usuario": (40, 40), "cliente": (40, 360), "consultor": (40, 480),
    "vinculo_consultoria": (360, 40), "mensagem": (360, 320), "planejamento": (360, 540),
    "limite_orcamentario": (360, 760),
    "transacao": (700, 40), "meta_financeira": (700, 290), "investimento": (700, 540),
    "historico_investimento": (700, 790),
    "categoria_transacao": (1040, 40), "tipo_investimento": (1040, 540),
}

# relações 1:1 (especialização) - as demais são 1:n
UM_PARA_UM = {("cliente", "usuario"), ("consultor", "usuario")}

# tipos de dado (IDs próprios deste arquivo, declarados em <DATATYPES>)
TIPOS = {"BIGINT": 1, "SMALLINT": 2, "INTEGER": 3, "VARCHAR": 4, "CHAR": 5, "DECIMAL": 6,
         "DATE": 7, "DATETIME": 8, "BOOL": 9}


def gerar_xml():
    nid = [1000]

    def novo():
        nid[0] += 1
        return nid[0]

    tab_id = {t: novo() for t in T}
    col_id = {(t, c[0]): novo() for t, cols in T.items() for c in cols}
    rels = []
    for t, cols in T.items():
        for c in cols:
            if c[6]:
                destino = c[6]
                pk_dest = T[destino][0][0]
                rels.append({"id": novo(), "src": destino, "dst": t, "campo": c[0], "pk": pk_dest,
                             "kind": 0 if (t, destino) in UM_PARA_UM else 1})

    s = ['<?xml version="1.0" standalone="yes" ?>', '<DBMODEL Version="4.0">', "<SETTINGS>",
         '<GLOBALSETTINGS ModelName="PlataformaFinancas" IDModel="0" IDVersion="0" VersionStr="2.0.0.0" '
         'Comments="PMR3304 - Plataforma Integrada de Financas Pessoais e Consultoria de Investimentos" '
         'UseVersionHistroy="1" AutoIncVersion="1" DatabaseType="MySQL" ZoomFac="100.00" XPos="0" YPos="0" '
         'DefaultDataType="4" DefaultTablePrefix="0" DefSaveDBConn="" DefSyncDBConn="" DefQueryDBConn="" '
         'Printer="" HPageCount="4.0" PageAspectRatio="1.440892512336408" PageOrientation="1" '
         'PageFormat="A4 (210x297 mm, 8.26x11.7 inches)" SelectedPages="" UsePositionGrid="0" '
         'PositionGridX="20" PositionGridY="20" TableNameInRefs="0" DefaultTableType="0" '
         'ActivateRefDefForNewRelations="1" FKPrefix="" FKPostfix="" CreateFKRefDefIndex="0" '
         'DBQuoteCharacter="`" CreateSQLforLinkedObjects="0" DefModelFont="Tahoma" CanvasWidth="1500" CanvasHeight="1100" />',
         "<DATATYPEGROUPS>",
         '<DATATYPEGROUP Name="Numeric Types" Icon="1" />',
         '<DATATYPEGROUP Name="Date and Time Types" Icon="2" />',
         '<DATATYPEGROUP Name="String Types" Icon="3" />',
         "</DATATYPEGROUPS>", "<DATATYPES>"]
    grupos = {"BIGINT": 0, "SMALLINT": 0, "INTEGER": 0, "DECIMAL": 0, "BOOL": 0,
              "DATE": 1, "DATETIME": 1, "VARCHAR": 2, "CHAR": 2}
    for nome, i in TIPOS.items():
        params = 1 if nome in ("VARCHAR", "CHAR", "DECIMAL") else 0
        s.append(f'<DATATYPE ID="{i}" IDGroup="{grupos[nome]}" TypeName="{nome}" Description="" '
                 f'ParamCount="{params}" OptionCount="0" ParamRequired="{params}" EditParamsAsString="0" '
                 f'SynonymGroup="0" PhysicalMapping="0" PhysicalTypeName="" >')
        if params:
            s.append('<PARAMS><PARAM Name="length" /></PARAMS>')
        s.append("</DATATYPE>")
    s += ["</DATATYPES>", "<COMMON_DATATYPES>"]
    s += [f'<COMMON_DATATYPE ID="{i}" />' for i in TIPOS.values()]
    s += ["</COMMON_DATATYPES>", "<TABLEPREFIXES>", '<TABLEPREFIX Name="Default (no prefix)" />',
          "</TABLEPREFIXES>", "<REGIONCOLORS>", '<REGIONCOLOR Color="Red=#FFEEEC" />', "</REGIONCOLORS>",
          "<POSITIONMARKERS>", "</POSITIONMARKERS>", "</SETTINGS>", "<METADATA>", "<REGIONS>", "</REGIONS>",
          "<TABLES>"]

    for ordem, (t, cols) in enumerate(T.items(), 1):
        x, y = POS[t]
        s.append(
            f'<TABLE ID="{tab_id[t]}" Tablename="{t}" PrevTableName="" XPos="{x}" YPos="{y}" TableType="0" '
            f'TablePrefix="0" nmTable="0" Temporary="0" UseStandardInserts="0" StandardInserts="\\n" '
            f'TableOptions="DelayKeyTblUpdates=0\\nPackKeys=0\\nRowChecksum=0\\nRowFormat=0\\nUseRaid=0\\nRaidType=0\\n" '
            f'Comments="" Collapsed="0" IsLinkedObject="0" IDLinkedModel="-1" Obj_id_Linked="-1" OrderPos="{ordem}" >'
        )
        s.append("<COLUMNS>")
        for pos, (nome, tipo, par, pk, nn, ai, fk) in enumerate(cols):
            s.append(
                f'<COLUMN ID="{col_id[(t, nome)]}" ColName="{nome}" PrevColName="" Pos="{pos}" '
                f'idDatatype="{TIPOS[tipo]}" DatatypeParams={quoteattr(par)} Width="-1" Prec="-1" '
                f'PrimaryKey="{pk}" NotNull="{nn}" AutoInc="{ai}" IsForeignKey="{1 if fk else 0}" '
                f'DefaultValue="" Comments="">'
            )
            s.append("<OPTIONSELECTED>\n</OPTIONSELECTED>\n</COLUMN>")
        s.append("</COLUMNS>")
        inicio = [r for r in rels if r["src"] == t]
        fim = [r for r in rels if r["dst"] == t]
        if inicio:
            s.append("<RELATIONS_START>" + "".join(f'<RELATION_START ID="{r["id"]}" />' for r in inicio) + "</RELATIONS_START>")
        if fim:
            s.append("<RELATIONS_END>" + "".join(f'<RELATION_END ID="{r["id"]}" />' for r in fim) + "</RELATIONS_END>")
        pks = [c for c in cols if c[3]]
        s.append("<INDICES>")
        s.append(f'<INDEX ID="{novo()}" IndexName="PRIMARY" IndexKind="0" FKRefDef_Obj_id="-1">')
        s.append("<INDEXCOLUMNS>" + "".join(f'<INDEXCOLUMN idColumn="{col_id[(t, c[0])]}" LengthParam="0" />' for c in pks) + "</INDEXCOLUMNS>")
        s.append("</INDEX>")
        s.append("</INDICES>")
        s.append("</TABLE>")
    s.append("</TABLES>")

    s.append("<RELATIONS>")
    for ordem, r in enumerate(rels, 1):
        nome = f'{r["src"]}_{r["dst"]}_{r["campo"]}'
        s.append(
            f'<RELATION ID="{r["id"]}" RelationName="{nome}" Kind="{r["kind"]}" SrcTable="{tab_id[r["src"]]}" '
            f'DestTable="{tab_id[r["dst"]]}" FKFields="{r["pk"]}={r["campo"]}\\n" FKFieldsComments="\\n" '
            f'relDirection="1" MidOffset="0" OptionalStart="0" OptionalEnd="0" CaptionOffsetX="0" CaptionOffsetY="0" '
            f'StartIntervalOffsetX="0" StartIntervalOffsetY="0" EndIntervalOffsetX="0" EndIntervalOffsetY="0" '
            f'CreateRefDef="1" Invisible="0" RefDef="Matching=0\\nOnDelete=3\\nOnUpdate=3\\n" Comments="" '
            f'FKRefDefIndex_Obj_id="-1" Splitted="0" IsLinkedObject="0" IDLinkedModel="-1" Obj_id_Linked="-1" OrderPos="{ordem}" />'
        )
    s += ["</RELATIONS>", "<NOTES>", "</NOTES>", "<IMAGES>", "</IMAGES>", "<STORED_SQLS>", "</STORED_SQLS>",
          "<QUERYTABLES>", "</QUERYTABLES>", "<LINKEDMODELS>", "</LINKEDMODELS>", "</METADATA>",
          "<PLUGINDATA>", "<PLUGINDATARECORDS>", "</PLUGINDATARECORDS>", "</PLUGINDATA>",
          "<QUERYDATA>", "<QUERYRECORDS>", "</QUERYRECORDS>", "</QUERYDATA>",
          "<LINKEDMODELS>", "</LINKEDMODELS>", "</DBMODEL>"]
    (AQUI / "der_dbdesigner4.xml").write_text("\n".join(s), encoding="utf-8")
    return rels


def gerar_mermaid(rels):
    linhas = ["erDiagram"]
    rotulo = {
        ("usuario", "cliente"): "é", ("usuario", "consultor"): "é", ("usuario", "mensagem"): "envia",
        ("cliente", "vinculo_consultoria"): "contrata", ("consultor", "vinculo_consultoria"): "atende",
        ("vinculo_consultoria", "mensagem"): "contém", ("vinculo_consultoria", "planejamento"): "possui",
        ("planejamento", "limite_orcamentario"): "define", ("categoria_transacao", "limite_orcamentario"): "limita",
        ("cliente", "transacao"): "registra", ("categoria_transacao", "transacao"): "classifica",
        ("cliente", "meta_financeira"): "define", ("cliente", "investimento"): "possui",
        ("tipo_investimento", "investimento"): "classifica", ("investimento", "historico_investimento"): "registra",
    }
    for r in rels:
        card = "||--o|" if r["kind"] == 0 else ("||--|{" if (r["src"], r["dst"]) == ("planejamento", "limite_orcamentario") else "||--o{")
        linhas.append(f'    {r["src"].upper()} {card} {r["dst"].upper()} : "{rotulo.get((r["src"], r["dst"]), "")}"')
    for t, cols in T.items():
        linhas.append(f"    {t.upper()} {{")
        for nome, tipo, par, pk, nn, ai, fk in cols:
            chave = "PK" if pk and not fk else ("PK, FK" if pk and fk else ("FK" if fk else ""))
            tipo_m = tipo.lower() + par.replace(",", "_").replace("(", "").replace(")", "")
            if par:
                tipo_m = f"{tipo.lower()}_{par.strip('()').replace(',', '_')}"
            extra = "" if nn else ' "opcional"'
            linhas.append(f"        {tipo_m} {nome} {chave}{extra}".rstrip())
        linhas.append("    }")
    (AQUI / "der.mmd").write_text("\n".join(linhas), encoding="utf-8")


if __name__ == "__main__":
    r = gerar_xml()
    gerar_mermaid(r)
    print(f"{len(T)} tabelas, {len(r)} relacionamentos")
