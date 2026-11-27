"""Rotas da API REST (versão 1)."""
from django.urls import path

from consultoria import views as cv
from contas import views as av
from financas import views as fv

urlpatterns = [
    # autenticação e perfil (CAD001, LOG001, REC001, PRF001)
    path("auth/cadastro/", av.CadastroView.as_view()),
    path("auth/login/", av.LoginView.as_view()),
    path("auth/logout/", av.LogoutView.as_view()),
    path("auth/me/", av.MeView.as_view()),
    path("auth/alterar-senha/", av.AlterarSenhaView.as_view()),
    path("auth/recuperar-senha/", av.RecuperarSenhaView.as_view()),
    # domínios
    path("categorias/", fv.CategoriaListView.as_view()),
    path("tipos-investimento/", fv.TipoInvestimentoListView.as_view()),
    # cliente: transações (EXT001, TRN001), metas (MET001), investimentos (INV001)
    path("transacoes/", fv.TransacaoListCreateView.as_view()),
    path("transacoes/tabela/", fv.TabelaCategoriaMesView.as_view()),
    path("transacoes/<int:pk>/", fv.TransacaoDetailView.as_view()),
    path("metas/", fv.MetaListCreateView.as_view()),
    path("metas/<int:pk>/", fv.MetaDetailView.as_view()),
    path("metas/<int:pk>/aporte/", fv.MetaAporteView.as_view()),
    path("investimentos/", fv.InvestimentoListCreateView.as_view()),
    path("investimentos/resumo/", fv.CarteiraResumoView.as_view()),
    path("investimentos/<int:pk>/", fv.InvestimentoDetailView.as_view()),
    path("investimentos/<int:pk>/historico/", fv.HistoricoCreateView.as_view()),
    path("dashboard/cliente/", fv.DashboardClienteView.as_view()),
    # consultoria (VIN001, CHT001, PLN001, PLN002)
    path("consultores/", cv.ConsultorListView.as_view()),
    path("vinculos/", cv.VinculoListCreateView.as_view()),
    path("vinculos/<int:pk>/mensagens/", cv.MensagemListCreateView.as_view()),
    path("vinculos/<int:pk>/planejamentos/", cv.PlanejamentoListCreateView.as_view()),
    path("vinculos/<int:pk>/<str:acao>/", cv.VinculoAcaoView.as_view()),
    path("planejamentos/<int:pk>/visualizar/", cv.PlanejamentoVisualizarView.as_view()),
    # área do consultor (DCO001, PCL001, ANL001, REL001)
    path("dashboard/consultor/", cv.DashboardConsultorView.as_view()),
    path("consultor/clientes/", cv.PainelClientesView.as_view()),
    path("consultor/clientes/<int:cliente_id>/analise/", cv.AnalisePerfilView.as_view()),
    path("consultor/clientes/<int:cliente_id>/relatorio/", cv.RelatorioClienteView.as_view()),
]
