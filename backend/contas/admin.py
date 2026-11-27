from django.contrib import admin

from .models import Cliente, Consultor, Usuario


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ["id", "nome_completo", "email", "perfil", "status_cadastro", "criado_em"]
    search_fields = ["nome_completo", "email", "cpf"]
    list_filter = ["status_cadastro"]
    exclude = ["password", "groups", "user_permissions", "last_login"]


admin.site.register(Cliente)


@admin.register(Consultor)
class ConsultorAdmin(admin.ModelAdmin):
    list_display = ["usuario", "registro_profissional", "especialidade", "valor_mensal"]
