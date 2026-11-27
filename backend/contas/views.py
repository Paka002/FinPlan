import secrets
import string

from django.conf import settings
from django.core.mail import send_mail
from rest_framework import generics, status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Usuario
from .serializers import (
    AlterarSenhaSerializer,
    CadastroSerializer,
    LoginSerializer,
    UsuarioSerializer,
)


class CadastroView(generics.CreateAPIView):
    """POST /api/v1/auth/cadastro/ - CAD001"""

    serializer_class = CadastroSerializer
    permission_classes = [AllowAny]
    authentication_classes = []

    def create(self, request, *args, **kwargs):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        usuario = ser.save()
        send_mail(
            "Bem-vindo(a) à Plataforma Finanças",
            f"Olá, {usuario.nome_completo}! Seu cadastro como {usuario.perfil} foi realizado com sucesso.",
            None,
            [usuario.email],
            fail_silently=True,
        )
        return Response(UsuarioSerializer(usuario).data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """POST /api/v1/auth/login/ - LOG001. Devolve o token de acesso."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        ser = LoginSerializer(data=request.data, context={"request": request})
        ser.is_valid(raise_exception=True)
        usuario = ser.validated_data["usuario"]
        token, _ = Token.objects.get_or_create(user=usuario)
        return Response({"token": token.key, "usuario": UsuarioSerializer(usuario).data})


class LogoutView(APIView):
    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /api/v1/auth/me/ - PRF001"""

    serializer_class = UsuarioSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class AlterarSenhaView(APIView):
    def post(self, request):
        ser = AlterarSenhaSerializer(data=request.data, context={"request": request})
        ser.is_valid(raise_exception=True)
        request.user.set_password(ser.validated_data["nova_senha"])
        request.user.save()
        return Response({"detail": "Senha alterada com sucesso."})


class RecuperarSenhaView(APIView):
    """POST /api/v1/auth/recuperar-senha/ - REC001. Gera uma senha
    temporária e a "envia" por e-mail (impresso no console do servidor)."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        email = (request.data.get("email") or "").strip().lower()
        try:
            usuario = Usuario.objects.get(email__iexact=email)
        except Usuario.DoesNotExist:
            return Response(
                {"email": ["E-mail não cadastrado na plataforma."]}, status=status.HTTP_400_BAD_REQUEST
            )
        alfabeto = string.ascii_letters + string.digits
        temporaria = "".join(secrets.choice(alfabeto) for _ in range(8)) + "1a"
        usuario.set_password(temporaria)
        usuario.save()
        Token.objects.filter(user=usuario).delete()
        send_mail(
            "Recuperação de senha - Plataforma Finanças",
            f"Olá, {usuario.nome_completo}.\nSua senha temporária é: {temporaria}\n"
            "Acesse a plataforma e altere-a em Perfil e Preferências.",
            None,
            [usuario.email],
            fail_silently=True,
        )
        resposta = {"detail": "Uma senha temporária foi enviada para o e-mail informado."}
        if settings.DEMO_EXIBIR_SENHA_TEMPORARIA:
            # Projeto educativo: sem servidor de e-mail real, a senha também
            # é devolvida para que o fluxo possa ser demonstrado.
            resposta["senha_temporaria_demo"] = temporaria
        return Response(resposta)
