"""Testes de integração da API REST (python manage.py test)."""
from django.core.management import call_command
from rest_framework.test import APITestCase

from consultoria.models import VinculoConsultoria
from financas.models import CategoriaTransacao


class FluxosApiTest(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", "--reset", verbosity=0)

    def login(self, email, senha="Senha123"):
        r = self.client.post("/api/v1/auth/login/", {"email": email, "senha": senha}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + r.data["token"])
        return r.data["usuario"]

    # ---------------------------------------------------------- autenticação
    def test_cadastro_login_e_validacoes(self):
        dados = {
            "perfil": "cliente", "nome_completo": "Teste da Silva", "email": "novo@teste.com",
            "cpf": "529.982.247-25", "senha": "abc12345", "confirmacao_senha": "abc12345",
        }
        r = self.client.post("/api/v1/auth/cadastro/", dados, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.data["perfil"], "cliente")
        # e-mail e CPF duplicados
        r = self.client.post("/api/v1/auth/cadastro/", dados, format="json")
        self.assertIn("email", r.data)
        self.assertIn("cpf", r.data)
        # CPF inválido e senha fraca
        r = self.client.post("/api/v1/auth/cadastro/", {**dados, "email": "x@y.com", "cpf": "11111111111",
                                                        "senha": "abc", "confirmacao_senha": "abc"}, format="json")
        self.assertIn("cpf", r.data)
        self.assertIn("senha", r.data)
        # consultor sem registro profissional
        r = self.client.post("/api/v1/auth/cadastro/", {**dados, "perfil": "consultor", "email": "c@y.com",
                                                        "cpf": "11144477735"}, format="json")
        self.assertIn("registro_profissional", r.data)
        u = self.login("novo@teste.com", "abc12345")
        self.assertEqual(u["nome_completo"], "Teste da Silva")

    def test_login_invalido_e_rota_protegida(self):
        r = self.client.post("/api/v1/auth/login/", {"email": "joao@demo.com", "senha": "errada"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.get("/api/v1/transacoes/").status_code, 401)

    def test_recuperar_senha(self):
        r = self.client.post("/api/v1/auth/recuperar-senha/", {"email": "joao@demo.com"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.login("joao@demo.com", r.data["senha_temporaria_demo"])
        r = self.client.post("/api/v1/auth/recuperar-senha/", {"email": "naoexiste@demo.com"}, format="json")
        self.assertEqual(r.status_code, 400)

    # ---------------------------------------------------------- cliente
    def test_cliente_transacoes_e_tabela(self):
        self.login("joao@demo.com")
        cat = CategoriaTransacao.objects.get(nome="Lazer")
        r = self.client.post("/api/v1/transacoes/", {"categoria": cat.id, "descricao": "Teatro",
                                                     "valor": "120.50", "data_transacao": "2026-11-20"},
                             format="json")
        self.assertEqual(r.status_code, 201, r.content)
        r = self.client.get("/api/v1/transacoes/?busca=teatro")
        self.assertEqual(r.data["totais"]["quantidade"], 1)
        self.assertEqual(r.data["totais"]["despesas"], 120.5)
        r = self.client.get("/api/v1/transacoes/tabela/?meses=12")
        self.assertEqual(len(r.data["meses"]), 12)
        soma_linhas = sum(l["total"] for l in r.data["linhas"] if l["tipo"] == "despesa")
        self.assertAlmostEqual(soma_linhas, r.data["total_geral"]["despesas"], places=1)
        r = self.client.post("/api/v1/transacoes/", {"categoria": cat.id, "descricao": "x", "valor": "-1",
                                                     "data_transacao": "2026-11-20"}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_cliente_dashboard_metas_investimentos(self):
        self.login("joao@demo.com")
        r = self.client.get("/api/v1/dashboard/cliente/")
        self.assertEqual(r.status_code, 200)
        self.assertIsNotNone(r.data["score"])
        self.assertIsNotNone(r.data["planejamento"])
        r = self.client.post("/api/v1/metas/", {"nome": "Carro", "valor_alvo": "1000", "data_limite": "2030-01-01"},
                             format="json")
        self.assertEqual(r.status_code, 201, r.content)
        r = self.client.post(f"/api/v1/metas/{r.data['id']}/aporte/", {"valor": "1000"}, format="json")
        self.assertEqual(r.data["status"], "concluida")
        r = self.client.get("/api/v1/investimentos/resumo/")
        self.assertGreater(r.data["total_atual"], 0)

    def test_cliente_nao_acessa_area_consultor(self):
        self.login("joao@demo.com")
        self.assertEqual(self.client.get("/api/v1/consultor/clientes/").status_code, 403)
        self.assertEqual(self.client.get("/api/v1/dashboard/consultor/").status_code, 403)

    # ---------------------------------------------------------- consultoria
    def test_fluxo_vinculo_mensagem_planejamento(self):
        self.login("carla@demo.com")
        consultores = self.client.get("/api/v1/consultores/").data
        beatriz = next(c for c in consultores if c["nome"] == "Beatriz Lima")
        r = self.client.post("/api/v1/vinculos/", {"consultor": beatriz["id"]}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        vid = r.data["id"]
        # segunda solicitação é bloqueada
        r = self.client.post("/api/v1/vinculos/", {"consultor": beatriz["id"]}, format="json")
        self.assertEqual(r.status_code, 400)
        # mensagem antes do aceite é bloqueada
        r = self.client.post(f"/api/v1/vinculos/{vid}/mensagens/", {"conteudo": "oi"}, format="json")
        self.assertEqual(r.status_code, 400)

        self.login("beatriz@demo.com")
        self.assertEqual(len(self.client.get("/api/v1/dashboard/consultor/").data["pedidos_pendentes"]), 1)
        r = self.client.post(f"/api/v1/vinculos/{vid}/aceitar/")
        self.assertEqual(r.data["status"], "ativo")
        r = self.client.post(f"/api/v1/vinculos/{vid}/mensagens/", {"conteudo": "Bem-vinda!"}, format="json")
        self.assertEqual(r.status_code, 201)
        cat = CategoriaTransacao.objects.get(nome="Alimentação")
        r = self.client.post(f"/api/v1/vinculos/{vid}/planejamentos/", {
            "observacoes": "Teste", "limites": [{"categoria": cat.id, "valor_limite_mensal": "800"}]}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.data["numero_versao"], 1)
        cliente_id = VinculoConsultoria.objects.get(pk=vid).cliente_id
        self.assertEqual(self.client.get(f"/api/v1/consultor/clientes/{cliente_id}/analise/").status_code, 200)
        r = self.client.get(f"/api/v1/consultor/clientes/{cliente_id}/relatorio/?inicio=2026-01-01&fim=2026-11-30")
        self.assertEqual(r.status_code, 200)

        self.login("carla@demo.com")
        r = self.client.get(f"/api/v1/vinculos/{vid}/mensagens/")
        self.assertEqual(r.data["mensagens"][0]["conteudo"], "Bem-vinda!")
        self.assertIsNotNone(self.client.get("/api/v1/dashboard/cliente/").data["planejamento"])

    def test_consultor_sem_vinculo_nao_ve_cliente(self):
        self.login("carlos@demo.com")
        joao_id = VinculoConsultoria.objects.get(cliente__usuario__email="joao@demo.com").cliente_id
        self.assertEqual(self.client.get(f"/api/v1/consultor/clientes/{joao_id}/analise/").status_code, 403)

    def test_painel_consultor(self):
        self.login("ana@demo.com")
        r = self.client.get("/api/v1/consultor/clientes/")
        self.assertEqual(len(r.data), 3)
        maria = next(c for c in r.data if c["nome"] == "Maria Souza")
        self.assertTrue(maria["gasto_elevado"])
        pedro = next(c for c in r.data if c["nome"] == "Pedro Alves")
        self.assertEqual(pedro["status_engajamento"], "Inativo")
        r = self.client.get("/api/v1/dashboard/consultor/")
        self.assertEqual(r.data["clientes_ativos"], 3)
        self.assertEqual(r.data["faturamento_mes"], 1050.0)
