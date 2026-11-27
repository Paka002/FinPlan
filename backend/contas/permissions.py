from rest_framework.permissions import BasePermission


class IsCliente(BasePermission):
    message = "Funcionalidade exclusiva para usuários com perfil Cliente."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and hasattr(request.user, "cliente"))


class IsConsultor(BasePermission):
    message = "Funcionalidade exclusiva para usuários com perfil Consultor Financeiro."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and hasattr(request.user, "consultor"))
