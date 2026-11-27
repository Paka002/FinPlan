"""Identidade: USUARIO e sua especialização total e exclusiva em
CLIENTE ou CONSULTOR (ver DER)."""
from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def _criar(self, email, password, **extra):
        if not email:
            raise ValueError("O e-mail é obrigatório")
        email = self.normalize_email(email).lower()
        usuario = self.model(email=email, **extra)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._criar(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("nome_completo", "Administrador")
        return self._criar(email, password, **extra)


class Usuario(AbstractBaseUser, PermissionsMixin):
    """Tabela USUARIO. O campo `password` do Django corresponde ao
    `senha_hash` do DER (armazena apenas o hash PBKDF2 da senha)."""

    class StatusCadastro(models.TextChoices):
        ATIVO = "ativo", "Ativo"
        INATIVO = "inativo", "Inativo"

    nome_completo = models.CharField(max_length=150)
    email = models.EmailField(max_length=255, unique=True)
    cpf = models.CharField(max_length=11, unique=True, null=True, blank=True)
    telefone = models.CharField(max_length=20, blank=True, default="")
    foto_perfil_url = models.URLField(max_length=500, blank=True, default="")
    status_cadastro = models.CharField(
        max_length=20, choices=StatusCadastro.choices, default=StatusCadastro.ATIVO
    )
    criado_em = models.DateTimeField(default=timezone.now)

    # campos técnicos exigidos pelo Django (admin)
    is_staff = models.BooleanField(default=False)

    objects = UsuarioManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nome_completo"]

    class Meta:
        db_table = "usuario"
        verbose_name = "usuário"

    @property
    def is_active(self):
        return self.status_cadastro == self.StatusCadastro.ATIVO

    @property
    def perfil(self):
        if hasattr(self, "cliente"):
            return "cliente"
        if hasattr(self, "consultor"):
            return "consultor"
        return "admin" if self.is_staff else None

    def __str__(self):
        return f"{self.nome_completo} <{self.email}>"


class Cliente(models.Model):
    usuario = models.OneToOneField(
        Usuario, on_delete=models.CASCADE, primary_key=True, related_name="cliente"
    )

    class Meta:
        db_table = "cliente"

    def __str__(self):
        return self.usuario.nome_completo


class Consultor(models.Model):
    usuario = models.OneToOneField(
        Usuario, on_delete=models.CASCADE, primary_key=True, related_name="consultor"
    )
    registro_profissional = models.CharField(max_length=30, unique=True)
    cnpj = models.CharField(max_length=14, unique=True, null=True, blank=True)
    especialidade = models.CharField(max_length=120, blank=True, default="")
    biografia = models.CharField(max_length=500, blank=True, default="")
    valor_mensal = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        validators=[MinValueValidator(0)],
        help_text="Preço mensal da consultoria oferecido pelo consultor.",
    )

    class Meta:
        db_table = "consultor"
        verbose_name_plural = "consultores"

    def __str__(self):
        return self.usuario.nome_completo
