"""Popula o banco com dados de demonstração.

    python manage.py seed            # cria os dados se ainda não existirem
    python manage.py seed --reset    # apaga os usuários e recria tudo

Todas as contas de demonstração usam a senha  Senha123
(administrador: admin@demo.com / Admin123)
"""
import random
from datetime import datetime, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from consultoria.models import LimiteOrcamentario, Mensagem, Planejamento, VinculoConsultoria
from contas.models import Cliente, Consultor, Usuario
from financas.analise import fim_mes, somar_meses, ultimos_meses
from financas.models import (CategoriaTransacao, HistoricoInvestimento, Investimento,
                             MetaFinanceira, TipoInvestimento, Transacao)

SENHA = "Senha123"


def gerar_cpf(rng):
    base = [rng.randint(0, 9) for _ in range(9)]
    for i in (9, 10):
        soma = sum(base[j] * (i + 1 - j) for j in range(i))
        base.append((soma * 10) % 11 % 10)
    return "".join(map(str, base))


# perfis de gasto mensal médio por categoria (R$)
PERFIS = {
    "equilibrado": {"salario": 9500, "extra": 800, "Alimentação": 1400, "Moradia": 2600, "Transporte": 650,
                    "Saúde": 450, "Educação": 600, "Lazer": 700, "Outras Despesas": 300},
    "gastador": {"salario": 6200, "extra": 300, "Alimentação": 1700, "Moradia": 2100, "Transporte": 700,
                 "Saúde": 300, "Educação": 250, "Lazer": 1350, "Outras Despesas": 450},
    "poupador": {"salario": 12000, "extra": 1500, "Alimentação": 1100, "Moradia": 2200, "Transporte": 400,
                 "Saúde": 500, "Educação": 900, "Lazer": 450, "Outras Despesas": 200},
    "iniciante": {"salario": 3800, "extra": 0, "Alimentação": 950, "Moradia": 1300, "Transporte": 380,
                  "Saúde": 150, "Educação": 300, "Lazer": 420, "Outras Despesas": 180},
}

DESCRICOES = {
    "Alimentação": ["Supermercado", "Restaurante", "Padaria", "Delivery", "Feira"],
    "Moradia": ["Aluguel", "Condomínio", "Conta de luz", "Internet", "Conta de água"],
    "Transporte": ["Combustível", "Aplicativo de transporte", "Bilhete único", "Estacionamento"],
    "Saúde": ["Farmácia", "Plano de saúde", "Consulta médica"],
    "Educação": ["Curso online", "Livros", "Mensalidade do curso de inglês"],
    "Lazer": ["Cinema", "Streaming", "Bar com amigos", "Show", "Viagem de fim de semana"],
    "Outras Despesas": ["Presente", "Assinatura", "Roupas", "Manutenção"],
}


class Command(BaseCommand):
    help = "Popula o banco com dados de demonstração"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Apaga os dados existentes antes")

    @transaction.atomic
    def handle(self, *args, **opts):
        if opts["reset"]:
            Usuario.objects.all().delete()
        elif Usuario.objects.filter(email="joao@demo.com").exists():
            self.stdout.write("Dados de demonstração já existem (use --reset para recriar).")
            return

        self.rng = random.Random(42)
        self.hoje = timezone.localdate()
        self.cat = {c.nome: c for c in CategoriaTransacao.objects.all()}
        self.tipo = {t.nome: t for t in TipoInvestimento.objects.all()}

        Usuario.objects.create_superuser(email="admin@demo.com", password="Admin123",
                                         nome_completo="Administrador", cpf=gerar_cpf(self.rng))

        ana = self.consultor("Ana Ribeiro", "ana@demo.com", "CFP-48213",
                             "Planejamento financeiro e aposentadoria", 350,
                             "Planejadora CFP com 10 anos de experiência em finanças pessoais.")
        carlos = self.consultor("Carlos Mendes", "carlos@demo.com", "CEA-77120",
                                "Investimentos e renda variável", 480,
                                "Especialista CEA em carteiras de investimento.")
        self.consultor("Beatriz Lima", "beatriz@demo.com", "CFP-90514",
                       "Controle de dívidas e orçamento familiar", 250,
                       "Ajudo famílias a sair das dívidas e organizar o orçamento.")

        joao = self.cliente("João Pereira", "joao@demo.com", "equilibrado", 12)
        maria = self.cliente("Maria Souza", "maria@demo.com", "gastador", 12, estouro=True)
        pedro = self.cliente("Pedro Alves", "pedro@demo.com", "poupador", 12, parar_ha_dias=45)
        lucia = self.cliente("Lúcia Fernandes", "lucia@demo.com", "poupador", 10)
        bruno = self.cliente("Bruno Costa", "bruno@demo.com", "iniciante", 4)
        self.cliente("Carla Dias", "carla@demo.com", "iniciante", 3)

        self.investimentos(joao, [("Tesouro Selic 2029", "Renda Fixa", 15000, 11, 0.0085),
                                  ("CDB Banco X 110% CDI", "Renda Fixa", 8000, 7, 0.0092),
                                  ("ITSA4", "Ação", 4000, 9, 0.012)])
        self.investimentos(maria, [("Poupança", "Poupança", 1500, 10, 0.006)])
        self.investimentos(pedro, [("Tesouro IPCA+ 2035", "Renda Fixa", 40000, 12, 0.009),
                                   ("Fundo Multimercado Y", "Fundo de Investimento", 20000, 10, 0.008),
                                   ("BOVA11", "Ação", 15000, 8, 0.011),
                                   ("PETR4", "Ação", 6000, 5, -0.01)])
        self.investimentos(lucia, [("LCI Banco Z", "Renda Fixa", 25000, 9, 0.0088),
                                   ("Fundo Imobiliário HGLG11", "Fundo de Investimento", 12000, 6, 0.007)])
        self.investimentos(bruno, [("Poupança", "Poupança", 800, 3, 0.006)])

        self.metas(joao, [("Viagem para o Chile", 12000, 5400, 8), ("Reserva de emergência", 30000, 21000, 14)])
        self.metas(maria, [("Quitar cartão de crédito", 5000, 1200, 6)])
        self.metas(pedro, [("Entrada do apartamento", 120000, 78000, 30), ("Carro novo", 60000, 60000, 3)])
        self.metas(lucia, [("Pós-graduação", 25000, 9000, 18)])
        self.metas(bruno, [("Comprar notebook", 5000, 900, 10)])

        v_joao = self.vinculo(joao, ana, meses_atras=8)
        v_maria = self.vinculo(maria, ana, meses_atras=2)
        v_pedro = self.vinculo(pedro, ana, meses_atras=10)
        self.vinculo(lucia, carlos, meses_atras=6)
        self.vinculo(bruno, ana, meses_atras=0, status="pendente")

        self.planejamento(v_joao, 1, "Primeira versão: foco em reduzir gastos com alimentação fora de casa.",
                          {"Alimentação": 1300, "Lazer": 600, "Transporte": 700, "Outras Despesas": 300},
                          dias_atras=150, status="substituido")
        self.planejamento(v_joao, 2, "Ajuste após 4 meses: você está indo bem! Mantenha a meta da viagem.",
                          {"Alimentação": 1850, "Moradia": 3100, "Lazer": 1000, "Transporte": 900,
                           "Saúde": 650, "Educação": 850, "Outras Despesas": 450},
                          dias_atras=20, status="visualizado")
        self.planejamento(v_maria, 1, "Maria, precisamos conter o lazer e o delivery para quitar o cartão.",
                          {"Alimentação": 1300, "Lazer": 600, "Outras Despesas": 250, "Transporte": 650},
                          dias_atras=3, status="enviado")

        self.conversa(v_joao, [
            (ana, "Olá João! Analisei seu extrato do último mês. Parabéns pela disciplina.", 30),
            (joao, "Obrigado, Ana! Queria saber se vale a pena aumentar o aporte no CDB.", 29),
            (ana, "Vale sim. Para a reserva de emergência, o CDB com liquidez diária é uma boa opção.", 29),
            (ana, "Enviei uma nova versão do seu planejamento com limites ajustados.", 20),
            (joao, "Vi aqui, ficou ótimo. Vou seguir!", 2),
        ])
        self.conversa(v_maria, [
            (ana, "Oi Maria, notei que suas despesas estão quase iguais às receitas.", 6),
            (maria, "Pois é, esse mês saiu do controle com os gastos de lazer...", 5),
            (ana, "Montei um planejamento com limites por categoria. Dá uma olhada no seu dashboard!", 3),
            (maria, "Pode deixar, vou olhar hoje.", 1),
        ], ultima_nao_lida=True)
        self.conversa(v_pedro, [
            (pedro, "Ana, consegui juntar o valor do carro!", 50),
            (ana, "Excelente, Pedro! Agora vamos focar na entrada do apartamento.", 49),
        ])
        self.stdout.write(self.style.SUCCESS(
            "Dados de demonstração criados. Senha das contas: Senha123 (admin@demo.com: Admin123)"
        ))

    # ------------------------------------------------------------ helpers
    def usuario(self, nome, email):
        return Usuario.objects.create_user(
            email=email, password=SENHA, nome_completo=nome, cpf=gerar_cpf(self.rng),
            telefone=f"119{self.rng.randint(10000000, 99999999)}",
            criado_em=timezone.now() - timedelta(days=400),
        )

    def consultor(self, nome, email, registro, especialidade, valor, bio):
        u = self.usuario(nome, email)
        return Consultor.objects.create(usuario=u, registro_profissional=registro, especialidade=especialidade,
                                        valor_mensal=Decimal(valor), biografia=bio)

    def cliente(self, nome, email, perfil, meses, estouro=False, parar_ha_dias=0):
        c = Cliente.objects.create(usuario=self.usuario(nome, email))
        p = PERFIS[perfil]
        rng = self.rng
        limite = self.hoje - timedelta(days=parar_ha_dias)
        mes_atual = ultimos_meses(1)[0]
        trans = []

        for i, mes in enumerate(ultimos_meses(meses)):
            if mes > limite:
                break
            ultimo_dia = min(fim_mes(mes), limite)

            def add(cat, desc, valor, dia, mes=mes, ultimo_dia=ultimo_dia):
                d = mes.replace(day=min(dia, fim_mes(mes).day))
                if d <= ultimo_dia:
                    trans.append(Transacao(
                        cliente=c, categoria=self.cat[cat], descricao=desc,
                        valor=Decimal(str(round(valor, 2))), data_transacao=d,
                        criado_em=timezone.make_aware(datetime(d.year, d.month, d.day, 12)),
                    ))

            add("Salário", "Salário mensal", p["salario"], 5)
            if p["extra"] and rng.random() < 0.6:
                add("Renda Extra", rng.choice(["Freelance", "Venda de itens usados", "Aulas particulares"]),
                    p["extra"] * rng.uniform(0.5, 1.5), rng.randint(6, 20))
            if mes.month == 12:
                add("Outras Receitas", "13º salário", p["salario"] * 0.9, 20)
            fator_mes = 1.0 + 0.12 * ((i % 4) - 1.5) / 1.5
            for cat, descs in DESCRICOES.items():
                total = p[cat] * fator_mes * rng.uniform(0.85, 1.15)
                if estouro and cat in ("Lazer", "Alimentação") and mes == mes_atual:
                    total *= 1.5
                if cat == "Moradia":
                    add(cat, "Aluguel", total * 0.75, 10)
                    add(cat, rng.choice(["Conta de luz", "Internet", "Condomínio"]), total * 0.25, 15)
                    continue
                n = rng.randint(2, 5)
                for _ in range(n):
                    dia = rng.randint(1, 28)
                    if mes == mes_atual:  # concentra no período já decorrido do mês
                        dia = rng.randint(1, max(self.hoje.day, 1))
                    add(cat, rng.choice(descs), total / n * rng.uniform(0.7, 1.3), dia)
        Transacao.objects.bulk_create(trans)
        return c

    def investimentos(self, cliente, itens):
        for nome, tipo, valor, meses_atras, taxa in itens:
            inicio = somar_meses(self.hoje.replace(day=1), -meses_atras).replace(day=8)
            inv = Investimento.objects.create(cliente=cliente, tipo=self.tipo[tipo], nome_ativo=nome,
                                              valor_aplicado=Decimal(valor), data_aplicacao=inicio)
            atual = float(valor)
            hist = []
            for k in range(1, meses_atras + 1):
                ref = min(fim_mes(somar_meses(inicio.replace(day=1), k - 1)), self.hoje)
                ruido = self.rng.uniform(-0.03, 0.03) if tipo in ("Ação", "Fundo de Investimento") else 0
                atual *= 1 + taxa + ruido
                hist.append(HistoricoInvestimento(investimento=inv, data_referencia=ref,
                                                  valor_mercado=Decimal(str(round(atual, 2)))))
            HistoricoInvestimento.objects.bulk_create(hist)

    def metas(self, cliente, itens):
        for nome, alvo, acumulado, meses in itens:
            MetaFinanceira.objects.create(
                cliente=cliente, nome=nome, valor_alvo=Decimal(alvo), valor_acumulado=Decimal(acumulado),
                data_limite=somar_meses(self.hoje.replace(day=1), meses).replace(day=15),
                status="concluida" if acumulado >= alvo else "ativa",
            )

    def vinculo(self, cliente, consultor, meses_atras, status="ativo"):
        quando = timezone.now() - timedelta(days=30 * meses_atras + 3)
        return VinculoConsultoria.objects.create(
            cliente=cliente, consultor=consultor, status=status, valor_mensal=consultor.valor_mensal,
            solicitado_em=quando - timedelta(days=1) if status == "ativo" else timezone.now() - timedelta(days=1),
            iniciado_em=quando if status == "ativo" else None,
        )

    def planejamento(self, vinculo, versao, obs, limites, dias_atras, status):
        p = Planejamento.objects.create(vinculo=vinculo, numero_versao=versao, observacoes=obs, status=status,
                                        criado_em=timezone.now() - timedelta(days=dias_atras))
        for cat, valor in limites.items():
            LimiteOrcamentario.objects.create(planejamento=p, categoria=self.cat[cat],
                                              valor_limite_mensal=Decimal(valor))

    def conversa(self, vinculo, msgs, ultima_nao_lida=False):
        for idx, (autor, texto, dias) in enumerate(msgs):
            quando = timezone.now() - timedelta(days=dias, hours=self.rng.randint(0, 5))
            nao_lida = ultima_nao_lida and idx == len(msgs) - 1
            Mensagem.objects.create(vinculo=vinculo, remetente=autor.usuario, conteudo=texto,
                                    enviada_em=quando, lida_em=None if nao_lida else quando + timedelta(hours=1))
