"""Gera a Documentação do Sistema (documento consolidado) em .docx.

Reúne, em um único documento, o conteúdo da Proposta, dos Casos de Uso e do
DER, além dos links do projeto, da execução local e da implantação no Render.

Uso: python gerar_documentacao.py   (requer python-docx e pillow)
"""
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from conteudo_casos_de_uso import CASOS
from docx_util import add_runs, figura, sombrear, tabela
from gerar_documentos import (DESCR_TABELA, ENDPOINTS, ENTREGA, RAIZ, TELAS, TELAS_DESC, capa, historico,
                              item, novo_documento, par, sumario)

REPOSITORIO = "https://github.com/Paka002/FinPlan"
SITE = "https://finplan-web-yxoh.onrender.com/"
API = "https://finplan-api-63mg.onrender.com/api/v1/"
ADMIN = "https://finplan-api-63mg.onrender.com/admin/"


# ------------------------------------------------------------------ auxiliares
def link(paragrafo, url, texto=None, tamanho=None):
    """Insere um hiperlink clicável no parágrafo."""
    r_id = paragrafo.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    cor = OxmlElement("w:color"); cor.set(qn("w:val"), "0563C1"); rpr.append(cor)
    sub = OxmlElement("w:u"); sub.set(qn("w:val"), "single"); rpr.append(sub)
    if tamanho:
        sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(tamanho * 2)); rpr.append(sz)
    run.append(rpr)
    t = OxmlElement("w:t"); t.text = texto or url
    run.append(t)
    h.append(run)
    paragrafo._p.append(h)
    return paragrafo


def tabela_links(doc, linhas):
    """Tabela Recurso | Endereço, com o endereço clicável."""
    t = tabela(doc, ["Recurso", "Endereço"], [(r, "") for r, _ in linhas], larguras=[4.5, 11.5], tamanho=10)
    for i, (_, url) in enumerate(linhas, start=1):
        link(t.rows[i].cells[1].paragraphs[0], url, tamanho=10)
    doc.add_paragraph()
    return t


def codigo(doc, linhas):
    """Bloco de comandos em fonte monoespaçada, com fundo cinza."""
    t = doc.add_table(rows=1, cols=1)
    c = t.rows[0].cells[0]
    sombrear(c, "F2F2F2")
    c.text = ""
    p = c.paragraphs[0]
    p.paragraph_format.line_spacing = 1.0
    for i, linha in enumerate(linhas):
        r = p.add_run(linha)
        r.font.name = "Courier New"
        r.font.size = Pt(9)
        if i < len(linhas) - 1:
            r.add_break()
    doc.add_paragraph()


def passo(doc, numero, texto):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.6)
    add_runs(p, f"**{numero}.** {texto}")
    return p


# ================================================================== documento
def documentacao():
    doc = novo_documento()
    capa(doc, "DOCUMENTAÇÃO DO SISTEMA")
    historico(doc, [
        ("26/11/2026", "1.0", "Documento consolidado da entrega final: visão geral, links do repositório e do "
         "sistema publicado, arquitetura, telas, casos de uso, modelo de dados, regras de negócio, API REST, "
         "execução local, testes e implantação no Render."),
    ])
    sumario(doc, [
        "LINKS DO PROJETO", "INTRODUÇÃO", "1 OBJETIVOS", "2 ATORES E PERFIS DE USUÁRIO",
        "3 ARQUITETURA E TECNOLOGIAS", "4 ESTRUTURA DO REPOSITÓRIO", "5 ATENDIMENTO AOS REQUISITOS DA DISCIPLINA",
        "6 MÓDULOS E TELAS", "7 CASOS DE USO", "8 MODELO DE DADOS", "9 REGRAS DE NEGÓCIO", "10 API REST",
        "11 SEGURANÇA E CONTROLE DE ACESSO", "12 EXECUÇÃO LOCAL", "13 DADOS DE DEMONSTRAÇÃO", "14 TESTES",
        "15 IMPLANTAÇÃO NO RENDER", "16 ESCOPO, SIMPLIFICAÇÕES E LIMITAÇÕES", "17 DOCUMENTOS RELACIONADOS",
        "CONCLUSÃO",
    ])

    # ------------------------------------------------------------ links
    doc.add_heading("LINKS DO PROJETO", 1)
    tabela_links(doc, [
        ("Repositório (GitHub)", REPOSITORIO),
        ("Sistema publicado", SITE),
        ("API REST", API),
        ("Administração (Django)", ADMIN),
    ])
    par(doc, "O sistema está hospedado no plano gratuito do Render. A API é suspensa após cerca de 15 minutos "
        "sem acesso; por isso, o primeiro acesso depois de um período parado pode levar até um minuto. Para "
        "entrar, use as contas de demonstração da seção 13 (por exemplo, **joao@demo.com** / **Senha123**).")

    # ------------------------------------------------------------ introdução
    doc.add_heading("INTRODUÇÃO", 1)
    par(doc, "A educação financeira é um desafio para grande parte da população brasileira: muitas pessoas não "
        "acompanham para onde vai o próprio dinheiro, não possuem reserva de emergência e têm dificuldade em "
        "transformar objetivos (como comprar um carro ou fazer uma viagem) em um plano concreto. Ao mesmo tempo, "
        "consultores financeiros precisam de ferramentas para acompanhar seus clientes de forma organizada.")
    par(doc, "O **FinPlan** é uma plataforma web que reúne, em um só lugar, o controle de receitas e despesas, "
        "metas e investimentos do usuário e a conexão com consultores financeiros, que acompanham a evolução do "
        "cliente, trocam mensagens com ele, enviam planejamentos de gastos personalizados e geram relatórios de "
        "evolução patrimonial. Este documento descreve o sistema completo, da modelagem à implantação, e serve "
        "de guia para executá-lo e avaliá-lo.")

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

    # ------------------------------------------------------------ arquitetura
    doc.add_heading("3 ARQUITETURA E TECNOLOGIAS", 1)
    par(doc, "O sistema segue a arquitetura cliente-servidor com separação entre backend e frontend. O backend é "
        "uma **API REST** desenvolvida em **Django** com **Django REST Framework**, que concentra as regras de "
        "negócio e o acesso ao banco **SQLite** por meio do ORM. O frontend é uma aplicação de página única (SPA) "
        "em **React**, que consome a API via requisições HTTP/JSON (fetch) autenticadas por token. Em produção, "
        "os dois são publicados como serviços separados no Render.")
    figura(doc, RAIZ / "docs" / "proposta" / "arquitetura.png", "Figura 1 — Arquitetura do sistema", 16)
    tabela(doc, ["Camada", "Tecnologia", "Uso no projeto"], [
        ("Backend", "Python 3.12, Django 5.2", "Modelos (ORM), migrações, administração, comando de dados de demonstração"),
        ("API", "Django REST Framework 3.18", "Serializers, views genéricas, autenticação por token e permissões por perfil"),
        ("Banco de dados", "SQLite", "Persistência (pode ser trocado por PostgreSQL via DATABASE_URL)"),
        ("Frontend", "React 18 + Vite 5, React Router 6", "16 telas, rotas protegidas por perfil, consumo da API com fetch"),
        ("Interface", "Bootstrap 5, Bootstrap Icons", "Layout responsivo (computador, tablet e celular)"),
        ("Gráficos", "Chart.js 4 (react-chartjs-2)", "Pizza, barras, barras empilhadas e linhas"),
        ("Servidor", "gunicorn, whitenoise, django-cors-headers", "Execução da API, arquivos estáticos do admin e CORS"),
        ("Versionamento", "Git / GitHub", "Controle de versões do código e documentos"),
        ("Implantação", "Render (Blueprint render.yaml)", "API (Web Service Python) e frontend (Static Site)"),
    ], larguras=[3, 5, 8])

    doc.add_heading("4 ESTRUTURA DO REPOSITÓRIO", 1)
    tabela(doc, ["Caminho", "Conteúdo"], [
        ("backend/config/", "Configurações do Django (settings.py), rotas raiz (urls.py) e rotas da API (api_urls.py)"),
        ("backend/contas/", "Usuário, Cliente e Consultor; cadastro, login, perfil, senha e permissões por perfil"),
        ("backend/financas/", "Categorias, transações, metas, investimentos e histórico; cálculos em analise.py; testes"),
        ("backend/financas/management/commands/seed.py", "Comando que cria os dados de demonstração"),
        ("backend/consultoria/", "Vínculos, mensagens, planejamentos, limites e área do consultor"),
        ("backend/build.sh", "Script de build usado pelo Render (dependências, estáticos, migrações e seed)"),
        ("frontend/src/", "SPA React: api.js, auth.jsx, App.jsx (rotas), components/ e pages/{comum,cliente,consultor}"),
        ("frontend/public/_redirects", "Redireciona todas as rotas para index.html (navegação da SPA)"),
        ("docs/entrega/", "Documentos finais (.docx e .pdf): Proposta, Casos de Uso, DER e esta Documentação"),
        ("docs/der/", "DER: modelo_fisico.sql, der_dbdesigner4.xml, der.png e gerador"),
        ("docs/casos_de_uso/", "Diagrama UML (PlantUML) dos casos de uso"),
        ("docs/telas/", "Capturas de tela do sistema (usadas como protótipos)"),
        ("docs/fontes/", "Scripts que geram os .docx da pasta entrega"),
        ("render.yaml", "Blueprint do Render: define os serviços finplan-api e finplan-web"),
    ], larguras=[6, 10], tamanho=8)

    doc.add_heading("5 ATENDIMENTO AOS REQUISITOS DA DISCIPLINA", 1)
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

    # ------------------------------------------------------------ telas
    doc.add_heading("6 MÓDULOS E TELAS", 1)
    par(doc, "O sistema possui 16 telas, distribuídas entre a área comum, a visão do cliente e a visão do "
        "consultor, mais o módulo de erro/bloqueio.")
    for grupo, telas in TELAS_DESC:
        doc.add_heading(grupo, 2)
        for nome, desc in telas:
            item(doc, f"**{nome}:** {desc}")
    for arquivo, legenda, largura in [
        ("01_home.png", "Figura 2 — Home com o simulador de poupança", 14),
        ("06_dashboard_cliente.png", "Figura 3 — Dashboard Financeiro do cliente", 14),
        ("07b_tabela_categoria_mes.png", "Figura 4 — Tabela categoria × mês com totalizações (entidade multidimensional)", 15),
        ("11_dashboard_consultor.png", "Figura 5 — Dashboard do Consultor", 14),
        ("13_analise_perfil.png", "Figura 6 — Análise de Perfil (visão do consultor)", 12),
    ]:
        figura(doc, TELAS / arquivo, legenda, largura)
    par(doc, "As capturas de todas as telas estão na pasta docs/telas do repositório e no documento de "
        "Especificação de Casos de Uso.", recuo=False)

    # ------------------------------------------------------------ casos de uso
    doc.add_heading("7 CASOS DE USO", 1)
    par(doc, f"O sistema implementa {len(CASOS)} casos de uso. A especificação completa de cada um (pré-condições, "
        "fluxo básico, fluxos alternativos, requerimentos especiais e pós-condições) está no documento "
        "Especificação de Casos de Uso (versão 2.0).")
    figura(doc, RAIZ / "docs" / "casos_de_uso" / "diagrama_casos_de_uso.png", "Figura 7 — Diagrama de casos de uso (UML)", 16)
    tabela(doc, ["Código", "Caso de uso", "Ator(es)", "Tela(s)"],
           [(c["codigo"], c["nome"], c["atores"].rstrip("."), c["telas"]) for c in CASOS],
           larguras=[1.8, 5.2, 4.5, 4.5], tamanho=8)

    # ------------------------------------------------------------ dados
    doc.add_heading("8 MODELO DE DADOS", 1)
    par(doc, "O modelo possui 13 tabelas, criadas pelas migrações do Django com os mesmos nomes do DER. O "
        "dicionário de dados completo, as regras de integridade e a normalização estão no documento do DER "
        "(versão 2.0); o modelo também é entregue em SQL (docs/der/modelo_fisico.sql) e no formato do "
        "DBDesigner (docs/der/der_dbdesigner4.xml).")
    paisagem = doc.add_section(WD_SECTION.NEW_PAGE)
    paisagem.orientation = WD_ORIENT.LANDSCAPE
    paisagem.page_width, paisagem.page_height = Cm(29.7), Cm(21)
    paisagem.left_margin = paisagem.right_margin = Cm(1.5)
    paisagem.top_margin = paisagem.bottom_margin = Cm(1.5)
    figura(doc, RAIZ / "docs" / "der" / "der.png", "Figura 8 — Diagrama Entidade–Relacionamento", 26, 16.5)
    retrato = doc.add_section(WD_SECTION.NEW_PAGE)
    retrato.orientation = WD_ORIENT.PORTRAIT
    retrato.page_width, retrato.page_height = Cm(21), Cm(29.7)
    retrato.left_margin, retrato.top_margin = Cm(3), Cm(3)
    retrato.right_margin, retrato.bottom_margin = Cm(2), Cm(2)
    tabela(doc, ["Tabela", "Descrição"], [(t.upper(), d) for t, d in DESCR_TABELA.items()], larguras=[5, 11], tamanho=9)
    doc.add_paragraph()
    par(doc, "**Atributos derivados:** saldo, totais de receitas e despesas, tabela categoria × mês, progresso das "
        "metas, valor atual e rentabilidade dos investimentos, status de engajamento, alertas, score de saúde "
        "financeira e faturamento do consultor são calculados pela aplicação (backend/financas/analise.py) a "
        "cada consulta e não são armazenados.")

    # ------------------------------------------------------------ regras
    doc.add_heading("9 REGRAS DE NEGÓCIO", 1)
    for t in [
        "**Vínculo de consultoria:** o cliente solicita um consultor (estado Pendente); o consultor aceita (Ativo) ou recusa. Cada cliente tem no máximo um vínculo pendente/ativo. Só com vínculo ativo o consultor vê os dados do cliente e as partes trocam mensagens. Qualquer das partes pode encerrar o vínculo.",
        "**Planejamento:** o consultor define limites mensais por categoria de despesa; cada envio gera uma nova versão e a anterior é marcada como substituída. O cliente vê os limites comparados aos gastos do mês.",
        "**Alertas:** gasto elevado quando as despesas do mês superam 90% das receitas; limite excedido quando o gasto de uma categoria passa do limite do planejamento vigente; meta vencida.",
        "**Score de saúde financeira (0 a 1000):** últimos 3 meses; até 500 pontos pela taxa de poupança (30% = máximo), até 300 pela reserva investida em meses de despesa (6 meses = máximo) e até 200 pela proporção de meses sem déficit. Faixas: Excelente (≥ 750), Boa (≥ 500), Atenção (≥ 300) e Crítica. Exige ao menos 30 dias de histórico.",
        "**Engajamento:** cliente Ativo se registrou transação ou enviou mensagem nos últimos 30 dias.",
        "**Faturamento do consultor:** soma dos valores mensais dos vínculos ativos em cada mês.",
        "**Metas:** a economia mensal necessária é o valor faltante dividido pelos meses restantes até a data-limite.",
    ]:
        item(doc, t)

    # ------------------------------------------------------------ API
    doc.add_heading("10 API REST", 1)
    par(doc, "Todos os endpoints ficam sob o prefixo **/api/v1** e trocam dados em JSON. Exceto cadastro, login e "
        "recuperação de senha, exigem o cabeçalho Authorization: Token <token>, obtido no login. Em produção, "
        "a base da API é:")
    link(doc.add_paragraph(), API)
    tabela(doc, ["Método", "Endpoint", "Perfil", "Função"], ENDPOINTS, larguras=[2, 7, 3, 4], tamanho=8)
    doc.add_paragraph()
    par(doc, "Exemplo de login e de uma consulta autenticada:", recuo=False)
    codigo(doc, [
        f"curl -X POST {API}auth/login/ \\",
        "     -H \"Content-Type: application/json\" \\",
        "     -d '{\"email\": \"joao@demo.com\", \"senha\": \"Senha123\"}'",
        "# resposta: {\"token\": \"<token>\", \"usuario\": {...}}",
        "",
        f"curl {API}dashboard/cliente/ -H \"Authorization: Token <token>\"",
    ])
    par(doc, "A API também pode ser explorada pela interface navegável do Django REST Framework (após entrar no "
        "/admin/) ou por ferramentas como Postman e Thunder Client.")

    # ------------------------------------------------------------ segurança
    doc.add_heading("11 SEGURANÇA E CONTROLE DE ACESSO", 1)
    for t in [
        "**Senhas:** armazenadas como hash PBKDF2 (padrão do Django), com tamanho mínimo de 8 caracteres e validação de senha forte no cadastro.",
        "**Autenticação:** token do Django REST Framework, gerado no login e removido no logout; o frontend guarda o token e o envia em cada requisição.",
        "**Permissões por perfil:** cada view da API exige o perfil adequado (Cliente ou Consultor); o consultor só acessa dados de clientes com vínculo ativo; mensagens e planejamentos só são aceitos das partes do vínculo.",
        "**Frontend:** rotas protegidas por perfil; o acesso à área do outro perfil exibe a tela de bloqueio e endereços inexistentes exibem a tela 404.",
        "**Configuração:** em produção, SECRET_KEY é gerada pelo Render, DEBUG fica desligado, os hosts permitidos e as origens CORS são restritos aos endereços do sistema, e o tráfego é servido por HTTPS.",
    ]:
        item(doc, t)

    # ------------------------------------------------------------ execução local
    doc.add_heading("12 EXECUÇÃO LOCAL", 1)
    par(doc, "Pré-requisitos: Git, Python 3.12 ou superior e Node.js 20 ou superior.", recuo=False)
    doc.add_heading("12.1 Obter o código", 2)
    codigo(doc, [f"git clone {REPOSITORIO}.git", "cd FinPlan"])
    doc.add_heading("12.2 Backend (terminal 1)", 2)
    codigo(doc, [
        "cd backend",
        "python -m venv .venv",
        "# Windows: .venv\\Scripts\\activate     Linux/Mac: source .venv/bin/activate",
        "pip install -r requirements.txt",
        "python manage.py migrate",
        "python manage.py seed          # dados de demonstração (use --reset para recriar)",
        "python manage.py runserver     # http://127.0.0.1:8000",
    ])
    doc.add_heading("12.3 Frontend (terminal 2)", 2)
    codigo(doc, [
        "cd frontend",
        "npm install",
        "npm run dev                    # http://localhost:5173",
    ])
    par(doc, "Se a API estiver em outro endereço, crie o arquivo frontend/.env com "
        "VITE_API_URL=<endereço da API>/api/v1 (veja frontend/.env.example).")
    doc.add_heading("12.4 Variáveis de ambiente do backend", 2)
    tabela(doc, ["Variável", "Padrão (local)", "Função"], [
        ("SECRET_KEY", "chave de desenvolvimento", "Chave criptográfica do Django (gerada pelo Render em produção)"),
        ("DEBUG", "True", "Modo de depuração; False em produção"),
        ("ALLOWED_HOSTS", "localhost,127.0.0.1", "Hosts aceitos; no Render o host do serviço é incluído automaticamente"),
        ("CORS_ALLOWED_ORIGINS", "endereços locais do Vite", "Origens do frontend autorizadas a chamar a API"),
        ("DATABASE_URL", "SQLite (backend/db.sqlite3)", "Permite usar PostgreSQL sem alterar o código"),
        ("DEMO_EXIBIR_SENHA_TEMPORARIA", "True", "Exibe na tela a senha temporária da recuperação de senha"),
    ], larguras=[5, 4, 7], tamanho=8)

    # ------------------------------------------------------------ demo
    doc.add_heading("13 DADOS DE DEMONSTRAÇÃO", 1)
    par(doc, "O comando python manage.py seed cria consultores e clientes com 12 meses de transações, metas, "
        "investimentos, vínculos, mensagens e planejamentos. No Render ele é executado a cada deploy. A senha "
        "de todas as contas é **Senha123**, exceto a do administrador.")
    tabela(doc, ["Perfil", "E-mail", "Situação"], [
        ("Cliente", "joao@demo.com", "Finanças equilibradas, consultoria ativa com a Ana, planejamento v2"),
        ("Cliente", "maria@demo.com", "Gastos elevados, limites excedidos, planejamento novo não lido"),
        ("Cliente", "pedro@demo.com", "Poupador, sem atividade há 45 dias (engajamento inativo)"),
        ("Cliente", "lucia@demo.com", "Atendida pelo consultor Carlos"),
        ("Cliente", "bruno@demo.com", "Solicitação pendente para a Ana"),
        ("Cliente", "carla@demo.com", "Sem consultor (demonstra a contratação)"),
        ("Consultor", "ana@demo.com", "3 clientes ativos + 1 pedido pendente"),
        ("Consultor", "carlos@demo.com · beatriz@demo.com", "Outros consultores"),
        ("Administrador", "admin@demo.com (senha Admin123)", "Painel /admin/ do Django"),
    ], larguras=[3, 5.5, 7.5], tamanho=9)

    # ------------------------------------------------------------ testes
    doc.add_heading("14 TESTES", 1)
    par(doc, "Os testes automatizados ficam em backend/financas/tests.py e exercitam a API de ponta a ponta. "
        "Para executá-los:")
    codigo(doc, ["cd backend", "python manage.py test"])
    tabela(doc, ["Teste", "O que verifica"], [
        ("test_cadastro_login_e_validacoes", "Cadastro de cliente e consultor, login e validações (CPF, e-mail, senha)"),
        ("test_login_invalido_e_rota_protegida", "Credenciais inválidas e rotas que exigem token"),
        ("test_recuperar_senha", "Geração da senha temporária"),
        ("test_cliente_transacoes_e_tabela", "CRUD de transações e tabela categoria × mês com totais"),
        ("test_cliente_dashboard_metas_investimentos", "Dashboard do cliente, metas e carteira de investimentos"),
        ("test_cliente_nao_acessa_area_consultor", "Bloqueio da área do consultor para o cliente"),
        ("test_fluxo_vinculo_mensagem_planejamento", "Solicitação, aceite, chat e versões do planejamento"),
        ("test_consultor_sem_vinculo_nao_ve_cliente", "Consultor sem vínculo ativo não acessa os dados do cliente"),
        ("test_painel_consultor", "Dashboard e painel de clientes do consultor"),
    ], larguras=[6.5, 9.5], tamanho=8)
    doc.add_paragraph()
    par(doc, "Na versão entregue, os 9 testes passam, o comando manage.py check não aponta problemas e não há "
        "migrações pendentes.")

    # ------------------------------------------------------------ render
    doc.add_heading("15 IMPLANTAÇÃO NO RENDER", 1)
    par(doc, "A implantação é descrita no arquivo render.yaml (Blueprint), que cria os dois serviços a partir do "
        "repositório. Cada push na branch main gera um novo deploy automaticamente.")
    tabela(doc, ["Serviço", "Tipo", "Pasta", "Build", "Execução"], [
        ("finplan-api", "Web Service (Python 3.12, plano Free)", "backend", "bash build.sh", "gunicorn config.wsgi:application"),
        ("finplan-web", "Static Site", "frontend", "npm install && npm run build", "Publica a pasta dist"),
    ], larguras=[2.6, 3.8, 2, 3.6, 4], tamanho=8)
    doc.add_paragraph()
    par(doc, "O script backend/build.sh instala as dependências, coleta os arquivos estáticos, aplica as migrações "
        "e executa o seed. O site estático reescreve todas as rotas para index.html, permitindo a navegação "
        "direta por qualquer endereço da SPA.")
    doc.add_heading("15.1 Variáveis de ambiente em produção", 2)
    tabela(doc, ["Serviço", "Variável", "Valor"], [
        ("finplan-api", "PYTHON_VERSION", "3.12.8"),
        ("finplan-api", "SECRET_KEY", "gerada automaticamente pelo Render"),
        ("finplan-api", "DEBUG", "False"),
        ("finplan-api", "CORS_ALLOWED_ORIGINS", SITE.rstrip("/")),
        ("finplan-web", "VITE_API_URL", API.rstrip("/")),
    ], larguras=[3, 4.5, 8.5], tamanho=8)
    doc.add_heading("15.2 Passo a passo", 2)
    for i, t in enumerate([
        "Criar uma conta em render.com usando o login do GitHub.",
        "No painel, clicar em **+ New → Blueprint** e conectar o repositório. O app do Render deve estar instalado "
        "na conta do GitHub dona do repositório (Configure account → Only select repositories → FinPlan).",
        "Preencher **Blueprint Name** (finplan), **Branch** (main) e manter **Blueprint Path** como render.yaml.",
        "Conferir os serviços listados (finplan-api no plano Free e finplan-web) e clicar em **Deploy Blueprint**.",
        "Acompanhar os logs de cada serviço até a mensagem \"Your service is live\".",
        "Conferir as URLs geradas. Se o Render acrescentar um sufixo ao nome (como -yxoh e -63mg), atualizar "
        "CORS_ALLOWED_ORIGINS na API e VITE_API_URL no frontend, e refazer o build do frontend em **Manual Deploy → "
        "Clear build cache & deploy**, pois a variável VITE_API_URL é incorporada ao código no build.",
        "Testar o acesso ao /admin/ da API e o login no site com uma conta de demonstração.",
    ], start=1):
        passo(doc, i, t)
    doc.add_heading("15.3 Observações do plano gratuito", 2)
    for t in [
        "A API é suspensa após cerca de 15 minutos sem acesso; o primeiro acesso seguinte pode levar até um minuto. O frontend aguarda até 90 segundos pela resposta.",
        "O disco do serviço é efêmero: a cada deploy ou reinício o banco SQLite é recriado com os dados de demonstração. Para persistir dados, basta criar um PostgreSQL no Render e informar a variável DATABASE_URL.",
    ]:
        item(doc, t)

    # ------------------------------------------------------------ escopo
    doc.add_heading("16 ESCOPO, SIMPLIFICAÇÕES E LIMITAÇÕES", 1)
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

    doc.add_heading("17 DOCUMENTOS RELACIONADOS", 1)
    tabela(doc, ["Documento", "Conteúdo"], [
        ("Proposta_v2 (.docx/.pdf)", "Proposta do sistema: objetivos, atores, arquitetura, requisitos, telas, regras, API e escopo"),
        ("Casos_de_Uso_v2 (.docx/.pdf)", "Especificação completa dos 22 casos de uso, com protótipos de tela"),
        ("DER_v2 (.docx/.pdf)", "Diagrama entidade–relacionamento, dicionário de dados, integridade e normalização"),
        ("README.md", "Resumo do projeto e instruções rápidas de execução"),
    ], larguras=[5, 11], tamanho=9)
    doc.add_paragraph()
    par(doc, "Todos estão na pasta docs/entrega do repositório (o README.md está na raiz):", recuo=False)
    link(doc.add_paragraph(), REPOSITORIO + "/tree/main/docs/entrega")

    # ------------------------------------------------------------ conclusão
    doc.add_heading("CONCLUSÃO", 1)
    par(doc, "O FinPlan integra gestão de finanças pessoais e consultoria financeira em uma única plataforma web, "
        "publicada no Render e com código aberto no GitHub. A versão final implementa as 16 telas e os 22 casos "
        "de uso propostos, com API REST em Django REST Framework consumida por um frontend React, atendendo aos "
        "requisitos da disciplina: dois perfis de usuário com autenticação e cadastro, relações 1:n e n:n, e a "
        "entidade multidimensional TRANSAÇÃO exibida com totalizações por categoria e mês.")
    par(doc, "Como trabalhos futuros destacam-se a integração com dados bancários via Open Finance, cotações "
        "automáticas de ativos, notificações em tempo real, pagamentos e um banco de dados persistente em produção.")

    caminho = ENTREGA / "Documentacao_do_Sistema.docx"
    doc.save(caminho)
    print("gerado", caminho)


if __name__ == "__main__":
    ENTREGA.mkdir(parents=True, exist_ok=True)
    documentacao()
