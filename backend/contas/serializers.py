from decimal import Decimal
import re

from django.contrib.auth import authenticate
from django.db import transaction
from rest_framework import serializers

from .models import Cliente, Consultor, Usuario


def somente_digitos(valor):
    return re.sub(r"\D", "", valor or "")


def cpf_valido(cpf):
    cpf = somente_digitos(cpf)
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    for i in (9, 10):
        soma = sum(int(cpf[j]) * (i + 1 - j) for j in range(i))
        dig = (soma * 10) % 11 % 10
        if dig != int(cpf[i]):
            return False
    return True


def validar_senha_forte(senha):
    if len(senha) < 8 or not re.search(r"[A-Za-z]", senha) or not re.search(r"\d", senha):
        raise serializers.ValidationError(
            "A senha deve ter no mínimo 8 caracteres, com ao menos uma letra e um número."
        )
    return senha


class ConsultorPerfilSerializer(serializers.ModelSerializer):
    class Meta:
        model = Consultor
        fields = ["registro_profissional", "cnpj", "especialidade", "biografia", "valor_mensal"]
        # unicidade validada em UsuarioSerializer.validate (excluindo o próprio registro)
        extra_kwargs = {
            "registro_profissional": {"validators": []},
            "cnpj": {"validators": [], "allow_null": True, "allow_blank": True, "required": False},
        }


class UsuarioSerializer(serializers.ModelSerializer):
    """Dados do usuário logado (tela Perfil e Preferências)."""

    perfil = serializers.CharField(read_only=True)
    consultor = ConsultorPerfilSerializer(required=False)

    class Meta:
        model = Usuario
        fields = [
            "id", "nome_completo", "email", "cpf", "telefone", "foto_perfil_url",
            "status_cadastro", "criado_em", "perfil", "consultor",
        ]
        read_only_fields = ["id", "cpf", "status_cadastro", "criado_em", "perfil"]

    def validate_email(self, valor):
        valor = valor.lower()
        qs = Usuario.objects.filter(email__iexact=valor)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Este e-mail já está em uso.")
        return valor

    def validate_telefone(self, valor):
        dig = somente_digitos(valor)
        if dig and len(dig) not in (10, 11):
            raise serializers.ValidationError("Informe o telefone com DDD (10 ou 11 dígitos).")
        return dig

    def validate(self, dados):
        c = dados.get("consultor")
        if c and self.instance and hasattr(self.instance, "consultor"):
            outros = Consultor.objects.exclude(pk=self.instance.pk)
            reg = (c.get("registro_profissional") or "").strip()
            if "registro_profissional" in c and not reg:
                raise serializers.ValidationError({"consultor": "O registro profissional é obrigatório."})
            if reg and outros.filter(registro_profissional__iexact=reg).exists():
                raise serializers.ValidationError({"consultor": "Registro profissional já cadastrado."})
            cnpj = somente_digitos(c.get("cnpj"))
            if cnpj and len(cnpj) != 14:
                raise serializers.ValidationError({"consultor": "O CNPJ deve ter 14 dígitos."})
            if cnpj and outros.filter(cnpj=cnpj).exists():
                raise serializers.ValidationError({"consultor": "CNPJ já cadastrado."})
        return dados

    def update(self, instance, validated_data):
        dados_consultor = validated_data.pop("consultor", None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        instance.save()
        if dados_consultor and hasattr(instance, "consultor"):
            c = instance.consultor
            for k, v in dados_consultor.items():
                if k == "cnpj":
                    v = somente_digitos(v) or None
                setattr(c, k, v)
            c.save()
        return instance


class CadastroSerializer(serializers.Serializer):
    """Caso de uso CAD001 - Realizar Cadastro de Usuário."""

    perfil = serializers.ChoiceField(choices=["cliente", "consultor"])
    nome_completo = serializers.CharField(max_length=150)
    email = serializers.EmailField(max_length=255)
    cpf = serializers.CharField()
    senha = serializers.CharField(write_only=True)
    confirmacao_senha = serializers.CharField(write_only=True)
    telefone = serializers.CharField(required=False, allow_blank=True, default="")
    registro_profissional = serializers.CharField(required=False, allow_blank=True, max_length=30)
    cnpj = serializers.CharField(required=False, allow_blank=True)
    especialidade = serializers.CharField(required=False, allow_blank=True, max_length=120)
    valor_mensal = serializers.DecimalField(required=False, max_digits=10, decimal_places=2, min_value=Decimal("0"))

    def validate_email(self, valor):
        valor = valor.lower()
        if Usuario.objects.filter(email__iexact=valor).exists():
            raise serializers.ValidationError("Este e-mail já está em uso.")
        return valor

    def validate_cpf(self, valor):
        cpf = somente_digitos(valor)
        if not cpf_valido(cpf):
            raise serializers.ValidationError("CPF inválido.")
        if Usuario.objects.filter(cpf=cpf).exists():
            raise serializers.ValidationError("Este CPF já está cadastrado.")
        return cpf

    def validate_telefone(self, valor):
        dig = somente_digitos(valor)
        if dig and len(dig) not in (10, 11):
            raise serializers.ValidationError("Informe o telefone com DDD (10 ou 11 dígitos).")
        return dig

    def validate_senha(self, valor):
        return validar_senha_forte(valor)

    def validate_cnpj(self, valor):
        dig = somente_digitos(valor)
        if dig and len(dig) != 14:
            raise serializers.ValidationError("O CNPJ deve ter 14 dígitos.")
        if dig and Consultor.objects.filter(cnpj=dig).exists():
            raise serializers.ValidationError("Este CNPJ já está cadastrado.")
        return dig or None

    def validate(self, dados):
        if dados["senha"] != dados["confirmacao_senha"]:
            raise serializers.ValidationError({"confirmacao_senha": "As senhas não conferem."})
        if dados["perfil"] == "consultor":
            reg = (dados.get("registro_profissional") or "").strip()
            if not reg:
                raise serializers.ValidationError(
                    {"registro_profissional": "Obrigatório para Consultor Financeiro."}
                )
            if Consultor.objects.filter(registro_profissional__iexact=reg).exists():
                raise serializers.ValidationError(
                    {"registro_profissional": "Este registro profissional já está cadastrado."}
                )
            dados["registro_profissional"] = reg
        return dados

    @transaction.atomic
    def create(self, dados):
        usuario = Usuario.objects.create_user(
            email=dados["email"],
            password=dados["senha"],
            nome_completo=dados["nome_completo"],
            cpf=dados["cpf"],
            telefone=dados.get("telefone", ""),
        )
        if dados["perfil"] == "cliente":
            Cliente.objects.create(usuario=usuario)
        else:
            Consultor.objects.create(
                usuario=usuario,
                registro_profissional=dados["registro_profissional"],
                cnpj=dados.get("cnpj"),
                especialidade=dados.get("especialidade", ""),
                valor_mensal=dados.get("valor_mensal") or 0,
            )
        return usuario


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    senha = serializers.CharField()

    def validate(self, dados):
        usuario = authenticate(
            request=self.context.get("request"), username=dados["email"].lower(), password=dados["senha"]
        )
        if not usuario:
            raise serializers.ValidationError("E-mail ou senha incorretos.")
        dados["usuario"] = usuario
        return dados


class AlterarSenhaSerializer(serializers.Serializer):
    senha_atual = serializers.CharField()
    nova_senha = serializers.CharField()
    confirmacao_senha = serializers.CharField()

    def validate_nova_senha(self, valor):
        return validar_senha_forte(valor)

    def validate(self, dados):
        if not self.context["request"].user.check_password(dados["senha_atual"]):
            raise serializers.ValidationError({"senha_atual": "Senha atual incorreta."})
        if dados["nova_senha"] != dados["confirmacao_senha"]:
            raise serializers.ValidationError({"confirmacao_senha": "As senhas não conferem."})
        return dados
