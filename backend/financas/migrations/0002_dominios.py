"""Carga dos domínios controlados pelo sistema (categorias e tipos)."""
from django.db import migrations

CATEGORIAS = [
    ("Salário", "receita"), ("Renda Extra", "receita"), ("Outras Receitas", "receita"),
    ("Alimentação", "despesa"), ("Moradia", "despesa"), ("Transporte", "despesa"),
    ("Saúde", "despesa"), ("Educação", "despesa"), ("Lazer", "despesa"),
    ("Outras Despesas", "despesa"),
]
TIPOS = ["Ação", "Fundo de Investimento", "Renda Fixa", "Poupança"]


def carregar(apps, schema_editor):
    Cat = apps.get_model("financas", "CategoriaTransacao")
    Tipo = apps.get_model("financas", "TipoInvestimento")
    for nome, tipo in CATEGORIAS:
        Cat.objects.get_or_create(nome=nome, defaults={"tipo": tipo})
    for nome in TIPOS:
        Tipo.objects.get_or_create(nome=nome)


class Migration(migrations.Migration):
    dependencies = [("financas", "0001_initial")]
    operations = [migrations.RunPython(carregar, migrations.RunPython.noop)]
