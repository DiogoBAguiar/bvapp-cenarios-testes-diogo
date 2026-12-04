from django.urls import include, path

from ativos.views.inicio import inicio

urlpatterns = [
    path("", inicio, name="inicio"),
    path("", include("contas.urls")),
    path("", include("ativos.urls")),
]
