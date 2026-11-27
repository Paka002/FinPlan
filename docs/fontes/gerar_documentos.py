"""Gera a Proposta (v2) e o documento do DER (v2) em .docx.

Uso: python gerar_documentos.py   (requer python-docx e pillow)
"""
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from docx_util import add_runs, figura, tabela

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "docs" / "der"))
from gerar_der import T  # noqa: E402

ENTREGA = RAIZ / "docs" / "entrega"
TELAS = RAIZ / "docs" / "telas"
TITULO_SISTEMA = "PLATAFORMA INTEGRADA DE FINANÇAS PESSOAIS E CONSULTORIA DE INVESTIMENTOS BASEADA EM TECNOLOGIA WEB"
MEMBROS = [
    "Bernardo Granado Teixeira — 15443030",
    "Gustavo Dias da Silva — 15495331",
    "Paulo Fernando Meirinho Boamar Filho — 15640941",
    "Paulo Vinícius Tavares Mondini — 14601952",
]


# ------------------------------------------------------------------ base
def novo_documento():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin, sec.top_margin = Cm(3), Cm(3)
    sec.right_margin, sec.bottom_margin = Cm(2), Cm(2)
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = 1.5
    for nome, tam in (("Heading 1", 13), ("Heading 2", 12), ("Heading 3", 12)):
        h = doc.styles[nome]
        h.font.name = "Times New Roman"
        h.font.size = Pt(tam)
        h.font.bold = True
        h.font.color.rgb = RGBColor(0, 0, 0)
        rfonts = h.element.rPr.rFonts
        for att in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            rfonts.attrib.pop(qn(att), None)
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(6)
    # rodapé com número de página
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run()
    for tipo, texto in (("begin", None), (None, "PAGE"), ("end", None)):
        if tipo:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tipo)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = texto
        r._r.append(e)
    return doc


def centro(doc, texto, negrito=True, tamanho=12, depois=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(depois)
    r = p.add_run(texto)
    r.bold = negrito
    r.font.size = Pt(tamanho)
    return p


def capa(doc, titulo_doc):
    for linha in ("UNIVERSIDADE DE SÃO PAULO", "ESCOLA POLITÉCNICA", "DEPARTAMENTO DE ENGENHARIA MECATRÔNICA"):
        centro(doc, linha)
    centro(doc, "PMR3304 — Sistemas de Informação", False)
    for _ in range(4):
        doc.add_paragraph()
    for m in MEMBROS:
        centro(doc, m, False)
    for _ in range(4):
        doc.add_paragraph()
    centro(doc, titulo_doc, True, 14, 6)
    centro(doc, TITULO_SISTEMA, True, 12)
    centro(doc, "Versão 2.0 — Entrega Final", False)
    for _ in range(4):
        doc.add_paragraph()
    centro(doc, "São Paulo", False)
    centro(doc, "2026", False)
    quebra(doc)


def quebra(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def sumario(doc, itens):
    p = doc.add_paragraph()
    add_runs(p, "**SUMÁRIO**")
    for it in itens:
        q = doc.add_paragraph(it)
        q.paragraph_format.space_after = Pt(2)
        if it.startswith("   "):
            q.paragraph_format.left_indent = Cm(0.8)
    quebra(doc)


def par(doc, texto, recuo=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if recuo:
        p.paragraph_format.first_line_indent = Cm(1.25)
    add_runs(p, texto)
    return p


def item(doc, texto):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_runs(p, texto)
    return p


def historico(doc, linhas):
    p = doc.add_paragraph()
    add_runs(p, "**HISTÓRICO DE REVISÕES**")
    tabela(doc, ["Data", "Versão", "Descrição"], linhas, larguras=[2.5, 1.5, 12])
    doc.add_paragraph()


# ================================================================== PROPOSTA
TELAS_DESC = [
    ("Área Comum", [
        ("1. Home", "Apresentação da plataforma, simulador rápido de poupança (juros compostos com aportes mensais), recursos, depoimentos ilustrativos e chamadas para cadastro e login."),
        ("2. Login", "Autenticação única por e-mail e senha; o sistema identifica o perfil e direciona ao dashboard correspondente."),
        ("3. Cadastro", "Seleção do perfil (Gerenciar Finanças ou Prestar Consultoria) e coleta de dados pessoais, com validação de CPF, e-mail único e senha forte; consultores informam registro profissional, CNPJ, especialidade e valor mensal."),
        ("4. Esqueci a senha", "Geração de senha temporária enviada por e-mail (no projeto, registrada no console e exibida em modo demonstração)."),
        ("5. Perfil e Preferências", "Edição de dados pessoais, foto de perfil (URL), dados profissionais do consultor e alteração de senha."),
    ]),
    ("Visão do Cliente", [
        ("6. Dashboard Financeiro", "Receitas, despesas e saldo do mês, patrimônio investido, score de saúde financeira, alertas, gráficos de pizza (gastos por categoria), barras (receitas × despesas) e linha (evolução patrimonial), metas e planejamento recebido do consultor."),
        ("7. Extrato de Transações", "Cadastro, edição e exclusão de transações; filtros por período, tipo, categoria, valor e descrição; e a tabela categoria × mês com totalizações (exibição da entidade multidimensional)."),
        ("8. Planejador de Metas", "Criação de metas com valor-alvo e prazo, simulação da economia mensal necessária, aportes/retiradas e barra de progresso."),
        ("9. Carteira de Investimentos", "Cadastro de ações, fundos, renda fixa e poupança; registro do valor de mercado ao longo do tempo; rentabilidade, distribuição por tipo e evolução patrimonial."),
        ("10. Chat com Consultor", "Escolha e contratação de um consultor (quando não há vínculo) e troca de mensagens com o consultor contratado, com histórico e indicação de leitura."),
    ]),
    ("Visão do Consultor Financeiro", [
        ("11. Dashboard do Consultor", "Clientes ativos, faturamento do mês e dos últimos 6 meses, novos pedidos de consultoria (aceitar/recusar), clientes com alerta, score médio e mensagens não lidas."),
        ("12. Painel de Clientes", "Lista dos clientes atendidos com alertas de gasto elevado e de limites excedidos, status de engajamento, última interação, saldo do mês e score."),
        ("13. Análise de Perfil", "Raio-x financeiro do cliente: score com componentes, histórico de 12 meses por categoria, tabela categoria × mês, padrões de consumo, metas, investimentos e planejamento vigente."),
        ("14. Criador de Planejamento", "Definição de limites orçamentários mensais por categoria (com sugestão automática) e observações; cada envio gera uma nova versão para o cliente."),
        ("15. Central de Relatórios", "Relatório de evolução patrimonial e análise de investimentos de um período, exportável em PDF pela impressão do navegador."),
    ]),
    ("Módulo Adicional", [
        ("16. Erro 404 / Bloqueio", "Aviso com redirecionamento amigável quando o usuário acessa área de outro perfil ou endereço inexistente."),
    ]),
]

ENDPOINTS = [
    ("POST", "/auth/cadastro/", "Visitante", "Cadastro de usuário (CAD001)"),
    ("POST", "/auth/login/  ·  /auth/logout/", "Visitante / autenticado", "Login (gera token) e logout (LOG001)"),
    ("POST", "/auth/recuperar-senha/", "Visitante", "Senha temporária (REC001)"),
    ("GET/PATCH", "/auth/me/  ·  POST /auth/alterar-senha/", "Autenticado", "Perfil e senha (PRF001)"),
    ("GET", "/categorias/  ·  /tipos-investimento/", "Autenticado", "Domínios"),
    ("GET/POST", "/transacoes/  ·  /transacoes/<id>/", "Cliente", "CRUD e filtros de transações (TRN001, EXT001)"),
    ("GET", "/transacoes/tabela/?meses=12", "Cliente", "Tabela categoria × mês com totais"),
    ("GET/POST", "/metas/  ·  /metas/<id>/  ·  /metas/<id>/aporte/", "Cliente", "Metas e aportes (MET001)"),
    ("GET/POST", "/investimentos/  ·  /<id>/  ·  /<id>/historico/  ·  /resumo/", "Cliente", "Carteira (INV001)"),
    ("GET", "/dashboard/cliente/", "Cliente", "Dados consolidados (DAS001)"),
    ("GET", "/consultores/", "Autenticado", "Consultores disponíveis (VIN001)"),
    ("GET/POST", "/vinculos/  ·  POST /vinculos/<id>/aceitar|recusar|encerrar/", "Cliente / Consultor", "Vínculos (VIN001, VIN002)"),
    ("GET/POST", "/vinculos/<id>/mensagens/", "Partes do vínculo", "Chat (CHT001)"),
    ("GET/POST", "/vinculos/<id>/planejamentos/  ·  POST /planejamentos/<id>/visualizar/", "Consultor / Cliente", "Planejamentos (PLN001, PLN002)"),
    ("GET", "/dashboard/consultor/", "Consultor", "Indicadores (DCO001)"),
    ("GET", "/consultor/clientes/  ·  /<id>/analise/  ·  /<id>/relatorio/", "Consultor", "Painel, análise e relatório (PCL001, ANL001, REL001)"),
]


def proposta():
    doc = novo_documento()
    capa(doc, "PROPOSTA DO SISTEMA")
    historico(doc, [
        ("13/08/2026", "1.0", "Proposta inicial."),
        ("25/11/2026", "2.0", "Atualização para a entrega final: descrição do sistema efetivamente implementado, "
         "tecnologias, mapeamento dos requisitos da disciplina, API REST, regras de negócio e escopo. Removidos itens "
         "fora do escopo (videoconferência, comunicação em tempo real por WebSockets e integrações externas)."),
    ])
    sumario(doc, ["INTRODUÇÃO", "1 OBJETIVOS", "2 ATORES E PERFIS DE USUÁRIO", "3 ARQUITETURA E TECNOLOGIAS",
                  "4 ATENDIMENTO AOS REQUISITOS DA DISCIPLINA", "5 MÓDULOS E TELAS", "6 REGRAS DE NEGÓCIO",
                  "7 API REST", "8 ESCOPO, SIMPLIFICAÇÕES E LIMITAÇÕES", "9 EXECUÇÃO E IMPLANTAÇÃO", "CONCLUSÃO"])

    doc.add_heading("INTRODUÇÃO", 1)
    par(doc, "A educação financeira é um desafio para grande parte da população brasileira: muitas pessoas não "
        "acompanham para onde vai o próprio dinheiro, não possuem reserva de emergência e têm dificuldade em "
        "transformar objetivos (como comprar um carro ou fazer uma viagem) em um plano concreto. Ao mesmo tempo, "
        "consultores financeiros precisam de ferramentas para acompanhar seus clientes de forma organizada.")
    par(doc, "Este projeto apresenta o **FinPlan**, uma plataforma web que reúne, em um só lugar, o controle de "
        "receitas e despesas, metas e investimentos do usuário e a conexão com consultores financeiros, que "
        "acompanham a evolução do cliente, trocam mensagens com ele, enviam planejamentos de gastos personalizados "
        "e geram relatórios de evolução patrimonial.")

    doc.add_heading("1 OBJETIVOS", 1)
    for t in ["Permitir ao Cliente registrar e analisar suas receitas e despesas por categoria e período;",
              "Oferecer metas financeiras com acompanhamento do progresso e da economia mensal necessária;",
              "Acompanhar a carteira de investimentos e a evolução patrimonial;",
              "Conectar clientes e consultores, com chat, planejamentos versionados e relatórios em PDF;",
              "Fornecer ao consultor uma visão gerencial dos clientes, com alertas de gastos e score de saúde financeira;",
              "Aplicar os conteúdos da disciplina: requisitos e casos de uso, modelagem entidade-relacionamento, "
              "desenvolvimento web com Django, API REST e frontend em framework JavaScript (React)."]:
        item(doc, t)

    doc.add_heading("2 ATORES E PERFIS DE USUÁRIO", 1)
    tabela(doc, ["Ator", "Descrição", "Principais funcionalidades"], [
        ("Visitante", "Pessoa não autenticada", "Home e simulador, cadastro, login, recuperação de senha"),
        ("Cliente", "Usuário que gerencia as próprias finanças", "Dashboard, extrato, metas, investimentos, contratação de consultor, chat, planejamento recebido"),
        ("Consultor Financeiro", "Profissional (CFP, CEA etc.) que presta consultoria", "Dashboard gerencial, pedidos, painel de clientes, análise de perfil, planejamentos, relatórios, chat"),
    ], larguras=[3.5, 5, 7.5])
    par(doc, "O perfil é escolhido no cadastro e é exclusivo: cada usuário é Cliente ou Consultor. A tela de "
        "login é única e o sistema direciona cada perfil para a sua área; o acesso às funcionalidades do outro "
        "perfil é bloqueado tanto no frontend quanto na API.")

    doc.add_heading("3 ARQUITETURA E TECNOLOGIAS", 1)
    par(doc, "O sistema segue a arquitetura cliente-servidor com separação entre backend e frontend. O backend é "
        "uma **API REST** desenvolvida em **Django** com **Django REST Framework**, que concentra as regras de "
        "negócio e o acesso ao banco **SQLite** por meio do ORM. O frontend é uma aplicação de página única (SPA) "
        "em **React**, que consome a API via requisições HTTP/JSON (fetch) autenticadas por token.")
    figura(doc, RAIZ / "docs" / "proposta" / "arquitetura.png", "Figura 1 — Arquitetura do sistema", 16)
    tabela(doc, ["Camada", "Tecnologia", "Uso no projeto"], [
        ("Backend", "Python 3, Django 5.2", "Modelos (ORM), migrações, administração, comando de dados de demonstração"),
        ("API", "Django REST Framework 3.18", "Serializers, views genéricas, autenticação por token e permissões por perfil"),
        ("Banco de dados", "SQLite", "Persistência (pode ser trocado por PostgreSQL via DATABASE_URL)"),
        ("Frontend", "React 18 + Vite, React Router", "16 telas, rotas protegidas por perfil, consumo da API com fetch"),
        ("Interface", "Bootstrap 5, Bootstrap Icons", "Layout responsivo (computador, tablet e celular)"),
        ("Gráficos", "Chart.js (react-chartjs-2)", "Pizza, barras, barras empilhadas e linhas"),
        ("Versionamento", "Git / GitHub", "Controle de versões do código e documentos"),
        ("Implantação", "Render", "API (gunicorn + whitenoise) e frontend (site estático)"),
    ], larguras=[3, 5, 8])

    doc.add_heading("4 ATENDIMENTO AOS REQUISITOS DA DISCIPLINA", 1)
    tabela(doc, ["Requisito", "Como é atendido"], [
        ("Pelo menos dois tipos de usuários (atores)", "Cliente e Consultor Financeiro (além do Visitante)."),
        ("Autenticação e tela de autenticação", "Tela de Login única; autenticação por token do Django REST Framework; senhas armazenadas como hash."),
        ("Sistema de cadastro", "Tela de Cadastro com seleção de perfil e validações (CPF, e-mail, senha, registro profissional)."),
        ("Relação 1:n", "Cliente → Transações, Metas e Investimentos; Investimento → Histórico; Vínculo → Mensagens e Planejamentos."),
        ("Relação n:n", "Cliente × Consultor por meio de VINCULO_CONSULTORIA; Planejamento × Categoria por meio de LIMITE_ORCAMENTARIO."),
        ("Entidade multidimensional", "TRANSACAO: o fato valor é analisado pelas dimensões cliente, categoria (e seu tipo) e tempo (mês/ano)."),
        ("Tela de exibição com totalizações", "Extrato (aba Resumo por categoria × mês), Análise de Perfil e Relatórios: tabela cruzada categoria × mês com totais por linha, coluna, saldo e total geral."),
        ("API + frontend em framework JavaScript", "API REST /api/v1 em Django REST Framework consumida pelo frontend em React."),
    ], larguras=[5, 11])

    doc.add_heading("5 MÓDULOS E TELAS", 1)
    par(doc, "O sistema possui 16 telas, distribuídas entre a área comum, a visão do cliente e a visão do consultor, "
        "mais o módulo de erro/bloqueio. Os casos de uso de cada tela estão detalhados no documento de "
        "Especificação de Casos de Uso (versão 2.0).")
    for grupo, telas in TELAS_DESC:
        doc.add_heading(grupo, 2)
        for nome, desc in telas:
            item(doc, f"**{nome}:** {desc}")
    figura(doc, TELAS / "06_dashboard_cliente.png", "Figura 2 — Dashboard Financeiro do cliente", 14)
    figura(doc, TELAS / "13_analise_perfil.png", "Figura 3 — Análise de Perfil (visão do consultor)", 12)

    doc.add_heading("6 REGRAS DE NEGÓCIO", 1)
    for t in [
        "**Vínculo de consultoria:** o cliente solicita um consultor (estado Pendente); o consultor aceita (Ativo) ou recusa. Cada cliente tem no máximo um vínculo pendente/ativo. Só com vínculo ativo o consultor vê os dados do cliente e as partes trocam mensagens.",
        "**Planejamento:** o consultor define limites mensais por categoria de despesa; cada envio gera uma nova versão e a anterior é marcada como substituída. O cliente vê os limites comparados aos gastos do mês.",
        "**Alertas:** gasto elevado quando as despesas do mês superam 90% das receitas; limite excedido quando o gasto de uma categoria passa do limite do planejamento vigente; meta vencida.",
        "**Score de saúde financeira (0 a 1000):** últimos 3 meses; até 500 pontos pela taxa de poupança (30% = máximo), até 300 pela reserva investida em meses de despesa (6 meses = máximo) e até 200 pela proporção de meses sem déficit. Exige ao menos 30 dias de histórico.",
        "**Engajamento:** cliente Ativo se registrou transação ou enviou mensagem nos últimos 30 dias.",
        "**Faturamento do consultor:** soma dos valores mensais dos vínculos ativos em cada mês.",
        "**Atributos derivados:** saldo, totais, progresso, rentabilidade, score e alertas são calculados a cada consulta e não são armazenados.",
    ]:
        item(doc, t)

    doc.add_heading("7 API REST", 1)
    par(doc, "Todos os endpoints ficam sob o prefixo **/api/v1** e trocam dados em JSON. Exceto cadastro, login e "
        "recuperação de senha, exigem o cabeçalho Authorization: Token <token>. A API pode ser explorada pela "
        "interface navegável do Django REST Framework ou por ferramentas como Postman/Thunder Client.")
    tabela(doc, ["Método", "Endpoint", "Perfil", "Função"], ENDPOINTS, larguras=[2, 7, 3, 4], tamanho=8)

    doc.add_heading("8 ESCOPO, SIMPLIFICAÇÕES E LIMITAÇÕES", 1)
    par(doc, "Por se tratar de um projeto educativo, foram adotadas as seguintes simplificações em relação à proposta inicial:")
    for t in [
        "**Chat:** atualização por consultas periódicas à API (a cada 4 segundos) em vez de comunicação em tempo real por WebSockets.",
        "**Videoconferência:** removida do escopo.",
        "**E-mails:** confirmação de cadastro e senha temporária são registradas no console do servidor (sem servidor SMTP); em modo demonstração a senha temporária também é exibida na tela.",
        "**Investimentos:** os valores de mercado são informados manualmente pelo cliente; não há integração com cotações ou instituições financeiras (Open Finance).",
        "**Pagamentos:** o valor mensal da consultoria é apenas registrado, sem cobrança real.",
        "**Exportação em PDF:** feita pela impressão do navegador, com layout próprio para impressão.",
        "**Segurança:** senhas com hash, tokens de acesso e controle de permissões por perfil; requisitos avançados de plataformas financeiras reais (MFA, criptografia de dados em repouso, auditoria) estão fora do escopo.",
    ]:
        item(doc, t)

    doc.add_heading("9 EXECUÇÃO E IMPLANTAÇÃO", 1)
    par(doc, "O repositório contém as pastas backend (Django), frontend (React) e docs (documentação). As instruções "
        "detalhadas estão no arquivo README.md. Um comando de dados de demonstração (python manage.py seed) cria "
        "consultores e clientes com 12 meses de transações, metas, investimentos, vínculos, mensagens e "
        "planejamentos. A implantação no Render é descrita no arquivo render.yaml (API e frontend).")

    doc.add_heading("CONCLUSÃO", 1)
    par(doc, "O FinPlan integra gestão de finanças pessoais e consultoria financeira em uma única plataforma web. "
        "A versão final implementa as 16 telas propostas, com API REST em Django REST Framework consumida por um "
        "frontend React, atendendo aos requisitos da disciplina: dois perfis de usuário com autenticação e cadastro, "
        "relações 1:n e n:n, e a entidade multidimensional TRANSAÇÃO exibida com totalizações por categoria e mês.")
    par(doc, "As simplificações adotadas mantiveram o conceito geral da proposta e permitiram concentrar o "
        "desenvolvimento nas funcionalidades centrais. Como trabalhos futuros destacam-se a integração com dados "
        "bancários via Open Finance, cotações automáticas de ativos, notificações em tempo real e pagamentos.")

    caminho = ENTREGA / "Proposta_v2.docx"
    doc.save(caminho)
    print("gerado", caminho)


# ================================================================== DER
DESCR = {
    "id_usuario": "Identificador do usuário", "nome_completo": "Nome completo", "email": "E-mail (login)",
    "cpf": "CPF, 11 dígitos (opcional apenas para o administrador)", "senha_hash": "Hash da senha (PBKDF2)",
    "telefone": "Telefone com DDD", "foto_perfil_url": "URL da foto de perfil",
    "status_cadastro": "ativo | inativo", "criado_em": "Data/hora de criação",
    "registro_profissional": "Registro profissional (CFP, CEA...)", "cnpj": "CNPJ, 14 dígitos",
    "especialidade": "Área de atuação", "biografia": "Apresentação exibida aos clientes",
    "valor_mensal": "Valor mensal da consultoria", "id_categoria": "Identificador da categoria",
    "nome": "Nome", "tipo": "receita | despesa", "ativa": "Disponível para novos lançamentos",
    "id_tipo": "Identificador do tipo de investimento", "ativo": "Disponível para novos cadastros",
    "id_transacao": "Identificador da transação", "id_cliente": "Cliente (usuário)",
    "descricao": "Descrição", "valor": "Valor (> 0)", "data_transacao": "Data da transação",
    "id_meta": "Identificador da meta", "valor_alvo": "Valor-alvo (> 0)", "valor_acumulado": "Valor já guardado (≥ 0)",
    "data_limite": "Prazo da meta", "status": "Estado (ver regras)", "id_investimento": "Identificador do investimento",
    "nome_ativo": "Nome do ativo (ex.: Tesouro Selic)", "valor_aplicado": "Valor aplicado (> 0)",
    "data_aplicacao": "Data da aplicação", "id_historico": "Identificador do registro",
    "data_referencia": "Data de referência do valor", "valor_mercado": "Valor de mercado (≥ 0)",
    "id_vinculo": "Identificador do vínculo", "id_consultor": "Consultor (usuário)",
    "solicitado_em": "Data/hora da solicitação", "iniciado_em": "Data/hora do aceite",
    "encerrado_em": "Data/hora do encerramento/recusa", "id_mensagem": "Identificador da mensagem",
    "id_remetente": "Usuário remetente (cliente ou consultor do vínculo)", "conteudo": "Texto (até 1000)",
    "enviada_em": "Data/hora do envio", "lida_em": "Data/hora da leitura", "id_planejamento": "Identificador do planejamento",
    "numero_versao": "Versão sequencial por vínculo", "observacoes": "Recomendações do consultor",
    "id_limite": "Identificador do limite", "valor_limite_mensal": "Limite mensal (≥ 0)",
}
UNICOS = {("usuario", "email"), ("usuario", "cpf"), ("consultor", "registro_profissional"), ("consultor", "cnpj"),
          ("categoria_transacao", "nome"), ("tipo_investimento", "nome")}
DESCR_TABELA = {
    "usuario": "Dados de identificação e acesso, comuns a clientes e consultores (generalização).",
    "cliente": "Especialização de USUARIO para quem gerencia as próprias finanças.",
    "consultor": "Especialização de USUARIO para o consultor financeiro.",
    "categoria_transacao": "Domínio de categorias de receitas e despesas.",
    "tipo_investimento": "Domínio de tipos de investimento.",
    "transacao": "Receitas e despesas do cliente. Entidade multidimensional (cliente × categoria × tempo).",
    "meta_financeira": "Objetivos financeiros do cliente.",
    "investimento": "Aplicações financeiras do cliente.",
    "historico_investimento": "Valores de mercado de cada investimento ao longo do tempo.",
    "vinculo_consultoria": "Entidade associativa da relação n:n entre CLIENTE e CONSULTOR.",
    "mensagem": "Mensagens trocadas no contexto de um vínculo.",
    "planejamento": "Versões do planejamento de gastos enviadas pelo consultor.",
    "limite_orcamentario": "Entidade associativa da relação n:n entre PLANEJAMENTO e CATEGORIA_TRANSACAO.",
}


def der():
    doc = novo_documento()
    capa(doc, "DIAGRAMA ENTIDADE–RELACIONAMENTO")
    historico(doc, [
        ("15/10/2026", "1.0", "Modelo lógico inicial."),
        ("25/11/2026", "2.0", "Modelo revisado conforme a implementação: correção da tabela LIMITE_ORCAMENTARIO, "
         "inclusão de CPF, tipo da categoria, dados comerciais do consultor e datas do vínculo; dicionário de dados "
         "completo; mapeamento para o Django; script SQL e XML do DBDesigner."),
    ])
    sumario(doc, ["INTRODUÇÃO", "1 ESCOPO E PREMISSAS DA MODELAGEM", "2 DIAGRAMA ENTIDADE–RELACIONAMENTO",
                  "3 DICIONÁRIO DE DADOS", "4 CARDINALIDADES E REGRAS DE INTEGRIDADE", "5 NORMALIZAÇÃO",
                  "6 MODELO FÍSICO E IMPLEMENTAÇÃO", "7 ALTERAÇÕES EM RELAÇÃO À VERSÃO 1.0", "CONCLUSÃO"])

    doc.add_heading("INTRODUÇÃO", 1)
    par(doc, "Este documento apresenta o modelo de dados da Plataforma Integrada de Finanças Pessoais e "
        "Consultoria de Investimentos (FinPlan), na versão efetivamente implementada na entrega final. São "
        "descritos as entidades, atributos, chaves e relacionamentos, as regras de integridade, a normalização e "
        "o mapeamento para o banco de dados gerado pelo Django.")

    doc.add_heading("1 ESCOPO E PREMISSAS DA MODELAGEM", 1)
    par(doc, "O DER concentra as informações persistentes do negócio: cadastro de usuários, transações, metas, "
        "investimentos, vínculos de consultoria, mensagens e planejamentos financeiros.")
    doc.add_heading("1.1 Premissas adotadas", 2)
    for t in ["Cada usuário é cadastrado em exatamente um perfil: cliente ou consultor financeiro (especialização total e exclusiva).",
              "Um cliente pode ter diferentes consultores ao longo do tempo, mas no máximo um vínculo pendente ou ativo por vez.",
              "Mensagens e planejamentos somente podem ser criados quando o vínculo está ativo.",
              "Categorias de transação e tipos de investimento são domínios controlados pelo sistema; o tipo (receita/despesa) é atributo da categoria.",
              "O histórico de valores de mercado sustenta a evolução patrimonial e o cálculo de rentabilidade."]:
        item(doc, t)
    doc.add_heading("1.2 Atributos derivados", 2)
    par(doc, "Saldo, totais de receitas e despesas, tabela categoria × mês, progresso das metas, valor atual e "
        "rentabilidade dos investimentos, status de engajamento, alertas, score de saúde financeira e faturamento "
        "do consultor são obtidos por cálculo e não são armazenados.")
    doc.add_heading("1.3 Limites do modelo", 2)
    par(doc, "Tokens de autenticação, sessões, permissões e grupos são estruturas técnicas criadas pelo próprio "
        "Django (tabelas authtoken_token, django_session, auth_permission etc.) e não fazem parte do DER de domínio.")

    doc.add_heading("2 DIAGRAMA ENTIDADE–RELACIONAMENTO", 1)
    par(doc, "A Figura 1 apresenta o modelo em notação pé-de-galinha (crow's foot). PK indica chave primária, FK "
        "chave estrangeira e \"opcional\" os atributos que aceitam nulo. O mesmo modelo é entregue em SQL "
        "(modelo_fisico.sql) e no formato XML do DBDesigner (der_dbdesigner4.xml).")
    paisagem = doc.add_section(WD_SECTION.NEW_PAGE)
    paisagem.orientation = WD_ORIENT.LANDSCAPE
    paisagem.page_width, paisagem.page_height = Cm(29.7), Cm(21)
    paisagem.left_margin = paisagem.right_margin = Cm(1.5)
    paisagem.top_margin = paisagem.bottom_margin = Cm(1.5)
    figura(doc, RAIZ / "docs" / "der" / "der.png", "Figura 1 — Diagrama Entidade–Relacionamento", 26, 16.5)
    retrato = doc.add_section(WD_SECTION.NEW_PAGE)
    retrato.orientation = WD_ORIENT.PORTRAIT
    retrato.page_width, retrato.page_height = Cm(21), Cm(29.7)
    retrato.left_margin, retrato.top_margin = Cm(3), Cm(3)
    retrato.right_margin, retrato.bottom_margin = Cm(2), Cm(2)

    doc.add_heading("3 DICIONÁRIO DE DADOS", 1)
    for t, cols in T.items():
        doc.add_heading(f"{t.upper()}", 2)
        par(doc, DESCR_TABELA[t], recuo=False)
        linhas = []
        for nome, tipo, params, pk, nn, ai, fk in cols:
            restr = []
            if pk:
                restr.append("PK")
            if fk:
                restr.append(f"FK → {fk.upper()}")
            if (t, nome) in UNICOS:
                restr.append("UNIQUE")
            restr.append("NOT NULL" if nn else "NULL")
            if ai:
                restr.append("auto-incremento")
            linhas.append((nome, tipo + params, ", ".join(restr), DESCR.get(nome, "")))
        tabela(doc, ["Atributo", "Tipo", "Restrições", "Descrição"], linhas, larguras=[4, 2.8, 4.2, 5], tamanho=8)

    doc.add_heading("4 CARDINALIDADES E REGRAS DE INTEGRIDADE", 1)
    doc.add_heading("4.1 Cardinalidades", 2)
    tabela(doc, ["Relacionamento", "Cardinalidade", "Tipo"], [
        ("USUARIO — CLIENTE / CONSULTOR", "1 : 0..1", "Especialização (total e exclusiva)"),
        ("CLIENTE — VINCULO_CONSULTORIA — CONSULTOR", "N : N", "n:n via entidade associativa"),
        ("PLANEJAMENTO — LIMITE_ORCAMENTARIO — CATEGORIA_TRANSACAO", "N : N", "n:n via entidade associativa"),
        ("CLIENTE — TRANSACAO", "1 : 0..N", "1:n"),
        ("CATEGORIA_TRANSACAO — TRANSACAO", "1 : 0..N", "1:n"),
        ("CLIENTE — META_FINANCEIRA", "1 : 0..N", "1:n"),
        ("CLIENTE — INVESTIMENTO", "1 : 0..N", "1:n"),
        ("TIPO_INVESTIMENTO — INVESTIMENTO", "1 : 0..N", "1:n"),
        ("INVESTIMENTO — HISTORICO_INVESTIMENTO", "1 : 0..N", "1:n"),
        ("VINCULO_CONSULTORIA — MENSAGEM", "1 : 0..N", "1:n"),
        ("USUARIO — MENSAGEM (remetente)", "1 : 0..N", "1:n"),
        ("VINCULO_CONSULTORIA — PLANEJAMENTO", "1 : 0..N", "1:n"),
        ("PLANEJAMENTO — LIMITE_ORCAMENTARIO", "1 : 1..N", "1:n"),
    ], larguras=[8.5, 2.5, 5])
    doc.add_heading("4.2 Regras de integridade", 2)
    for t in ["E-mail, CPF, registro profissional e CNPJ são únicos quando informados.",
              "Valores de transação, valor-alvo e valor aplicado são maiores que zero; valor acumulado, valor de mercado e limites são maiores ou iguais a zero.",
              "No máximo um vínculo pendente ou ativo por cliente (índice único parcial).",
              "O remetente de uma mensagem deve ser o cliente ou o consultor do vínculo.",
              "Cada planejamento possui no máximo um limite por categoria (UNIQUE id_planejamento, id_categoria), e o número de versão é único por vínculo.",
              "Cada investimento possui no máximo um valor de mercado por data de referência.",
              "Estados válidos — vínculo: pendente, ativo, recusado, encerrado; planejamento: enviado, visualizado, substituido; meta: ativa, concluida, cancelada; investimento: ativo, resgatado.",
              "Categorias e tipos referenciados não podem ser excluídos (PROTECT); a exclusão de um usuário remove seus dados (CASCADE)."]:
        item(doc, t)
    doc.add_heading("4.3 Entidade multidimensional", 2)
    par(doc, "TRANSACAO é a entidade multidimensional do modelo: cada registro é um fato (valor) associado às "
        "dimensões **cliente**, **categoria** (com o seu tipo, receita ou despesa) e **tempo** (data, agregada por "
        "mês e ano). O sistema exibe essa entidade na tabela cruzada categoria × mês, com totais por categoria, por "
        "mês, saldo mensal e total geral (telas Extrato, Análise de Perfil e Relatórios).")

    doc.add_heading("5 NORMALIZAÇÃO", 1)
    item(doc, "**1FN:** todos os atributos são atômicos; não há grupos repetidos (os limites por categoria ficam em LIMITE_ORCAMENTARIO, e os valores históricos em HISTORICO_INVESTIMENTO).")
    item(doc, "**2FN:** as tabelas com chave natural composta (limite por planejamento e categoria; histórico por investimento e data) têm atributos que dependem da chave inteira.")
    item(doc, "**3FN:** não há dependências transitivas: o tipo da transação depende da categoria e por isso está em CATEGORIA_TRANSACAO; nomes de usuário, categoria e tipo não são repetidos nas tabelas de fatos; totais e indicadores são derivados.")
    par(doc, "O único dado intencionalmente copiado é o valor_mensal do vínculo, que registra o preço acordado "
        "na contratação e não deve mudar se o consultor alterar seu preço depois (dado histórico).")

    doc.add_heading("6 MODELO FÍSICO E IMPLEMENTAÇÃO", 1)
    par(doc, "As tabelas são criadas pelas migrações do Django a partir dos modelos das aplicações contas, "
        "financas e consultoria, com os mesmos nomes do DER (atributo db_table). Diferenças de implementação:")
    for t in ["USUARIO é o modelo de usuário do Django (AbstractBaseUser): o campo password corresponde a senha_hash e armazena o hash PBKDF2; o e-mail é o identificador de login.",
              "As chaves primárias são nomeadas id e as estrangeiras recebem o sufixo _id (ex.: cliente_id). CLIENTE e CONSULTOR usam usuario_id como chave primária e estrangeira (OneToOne).",
              "LIMITE_ORCAMENTARIO possui chave substituta id_limite (exigência do ORM), mantendo a chave natural como restrição UNIQUE.",
              "A regra de um vínculo aberto por cliente é implementada por índice único parcial (UniqueConstraint com condição).",
              "As categorias e os tipos de investimento são carregados por uma migração de dados.",
              "O banco padrão é SQLite; a configuração DATABASE_URL permite usar PostgreSQL sem alterar o código."]:
        item(doc, t)

    doc.add_heading("7 ALTERAÇÕES EM RELAÇÃO À VERSÃO 1.0", 1)
    for t in ["Corrigida a versão exportada do DBDesigner, que havia fundido LIMITE_ORCAMENTARIO em INVESTIMENTO (atributos id_planejamento e valor_limite_mensal); a entidade associativa foi restaurada.",
              "Removido id_vinculo de META_FINANCEIRA (presente apenas no script SQL), pois metas pertencem ao cliente.",
              "Completado o script SQL, que não continha INVESTIMENTO, HISTORICO_INVESTIMENTO e LIMITE_ORCAMENTARIO.",
              "USUARIO: incluído cpf (exigido no cadastro).",
              "CATEGORIA_TRANSACAO: incluído tipo; o atributo tipo foi retirado de TRANSACAO (3FN).",
              "CONSULTOR: incluídos especialidade, biografia e valor_mensal (necessários à escolha do consultor e ao faturamento).",
              "VINCULO_CONSULTORIA: incluídos valor_mensal e solicitado_em; iniciado_em passou a opcional (vínculo pendente) e o estado ganhou os valores pendente e recusado.",
              "TRANSACAO e META_FINANCEIRA: incluído criado_em (usado no engajamento)."]:
        item(doc, t)

    doc.add_heading("CONCLUSÃO", 1)
    par(doc, "O modelo final é coerente com a implementação e com os casos de uso, contém relações 1:n e n:n "
        "(duas entidades associativas) e a entidade multidimensional TRANSACAO, e está normalizado até a 3FN. Os "
        "atributos derivados são calculados pela aplicação, evitando redundância e inconsistências.")

    caminho = ENTREGA / "DER_v2.docx"
    doc.save(caminho)
    print("gerado", caminho)


if __name__ == "__main__":
    ENTREGA.mkdir(parents=True, exist_ok=True)
    proposta()
    der()
