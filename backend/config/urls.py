from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def raiz(request):
    return JsonResponse({
        "api": "Plataforma Integrada de Finanças Pessoais e Consultoria de Investimentos",
        "versao": "v1",
        "endpoints": "/api/v1/",
        "admin": "/admin/",
    })


urlpatterns = [
    path("", raiz),
    path("admin/", admin.site.urls),
    path("api/v1/", include("config.api_urls")),
]
