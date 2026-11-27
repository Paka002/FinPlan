# FinPlan — Plataforma Integrada de Finanças Pessoais e Consultoria de Investimentos

Trabalho final de **PMR3304 – Sistemas de Informação** (Escola Politécnica da USP, 2026).

Bernardo Granado Teixeira · Gustavo Dias da Silva · Paulo Fernando Meirinho Boamar Filho · Paulo Vinícius Tavares Mondini

A plataforma conecta **clientes**, que controlam receitas, despesas, metas e investimentos, a **consultores financeiros**, que acompanham os clientes, conversam por chat, enviam planejamentos de gastos e geram relatórios.

| Camada | Tecnologia |
|---|---|
| API REST | Django 5.2 + Django REST Framework (autenticação por token) |
| Banco | SQLite (ou PostgreSQL via `DATABASE_URL`) |
| Frontend | React 18 + Vite, React Router, Bootstrap 5, Chart.js |
| Deploy | Render (`render.yaml`) |

## Estrutura

```
backend/            API Django (apps: contas, financas, consultoria)
  config/           settings, urls e rotas da API (api_urls.py)
  financas/analise.py   cálculos: tabela categoria × mês, score, alertas...
  financas/management/commands/seed.py   dados de demonstração
frontend/           SPA React (src/pages/{comum,cliente,consultor})
docs/
  entrega/          documentos finais (.docx e .pdf) – Proposta, Casos de Uso, DER
  der/              DER: modelo_fisico.sql, der_dbdesigner4.xml, der.png, gerador
  casos_de_uso/     diagrama UML (PlantUML) dos casos de uso
  telas/            capturas de tela do sistema (usadas como protótipos)
  fontes/           scripts que geram os .docx da pasta entrega
INSTRUCOES_GRUPO.md     pendências, deploy e roteiro da apresentação
```

## Como executar localmente

Pré-requisitos: Python 3.12+ e Node.js 20+.

**Backend** (terminal 1):

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate     Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed          # dados de demonstração (use --reset para recriar)
python manage.py runserver     # http://127.0.0.1:8000
```

**Frontend** (terminal 2):

```bash
cd frontend
npm install
npm run dev                    # http://localhost:5173
```

Se a API estiver em outro endereço, crie `frontend/.env` com `VITE_API_URL=<url>/api/v1` (veja `.env.example`).

### Contas de demonstração (senha `Senha123`)

| Perfil | E-mail | Situação |
|---|---|---|
| Cliente | joao@demo.com | finanças equilibradas, consultoria ativa com a Ana, planejamento v2 |
| Cliente | maria@demo.com | gastos elevados, limites excedidos, planejamento novo não lido |
| Cliente | pedro@demo.com | poupador, sem atividade há 45 dias (engajamento inativo) |
| Cliente | lucia@demo.com | atendida pelo consultor Carlos |
| Cliente | bruno@demo.com | solicitação pendente para a Ana |
| Cliente | carla@demo.com | sem consultor (demonstra a contratação) |
| Consultor | ana@demo.com | 3 clientes ativos + 1 pedido pendente |
| Consultor | carlos@demo.com / beatriz@demo.com | outros consultores |
| Admin Django | admin@demo.com (senha `Admin123`) | http://127.0.0.1:8000/admin/ |

### Testes

```bash
cd backend
python manage.py test
```

## API REST

Base: `/api/v1/`. Exceto cadastro, login e recuperação de senha, todas as rotas exigem o cabeçalho
`Authorization: Token <token>` (obtido em `POST /api/v1/auth/login/` com `{"email", "senha"}`).
A lista completa de rotas está em [`backend/config/api_urls.py`](backend/config/api_urls.py) e na Proposta (seção 7).
A interface navegável do DRF pode ser usada após fazer login no `/admin/`.

## Requisitos da disciplina

- **Dois perfis com autenticação e cadastro:** Cliente e Consultor Financeiro.
- **1:n:** Cliente → Transações/Metas/Investimentos; Investimento → Histórico; Vínculo → Mensagens/Planejamentos.
- **n:n:** Cliente × Consultor (`vinculo_consultoria`); Planejamento × Categoria (`limite_orcamentario`).
- **Entidade multidimensional + totalizações:** `transacao` (cliente × categoria × mês), exibida na tabela
  categoria × mês (Extrato → "Resumo por categoria × mês", Análise de Perfil e Relatórios).
- **API + framework JS:** Django REST Framework consumido pelo React.

## Deploy no Render

O arquivo `render.yaml` cria os dois serviços (API e site estático). Passo a passo em
[INSTRUCOES_GRUPO.md](INSTRUCOES_GRUPO.md#deploy-no-render).
