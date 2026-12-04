from django.urls import include, path

from ativos.views_inicio import inicio

urlpatterns = [
    path("", inicio, name="inicio"),
    path("", include("contas.urls")),
]
