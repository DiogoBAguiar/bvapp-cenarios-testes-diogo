from django.urls import path

from ativos.views import auditoria, marcas

app_name = "ativos"

urlpatterns = [
    path("marcas/", marcas.lista, name="marcas"),
    path("marcas/nova/", marcas.nova, name="marca_nova"),
    path("marcas/<int:id_marca>/", marcas.detalhe, name="marca_detalhe"),
    path("marcas/<int:id_marca>/editar/", marcas.editar, name="marca_editar"),
    path("marcas/<int:id_marca>/excluir/", marcas.excluir, name="marca_excluir"),
    path("auditoria/", auditoria.lista, name="auditoria"),
]
