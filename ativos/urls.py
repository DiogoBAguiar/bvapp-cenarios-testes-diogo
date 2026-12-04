from django.urls import path, register_converter


class FormatoConverter:
    regex = "pdf|csv"

    def to_python(self, valor):
        return valor

    def to_url(self, valor):
        return valor


register_converter(FormatoConverter, "formato")

from ativos.views import auditoria, inversores, marcas

app_name = "ativos"

urlpatterns = [
    path("marcas/", marcas.lista, name="marcas"),
    path("marcas/nova/", marcas.nova, name="marca_nova"),
    path("marcas/exportar/<formato:formato>/", marcas.exportar, name="marcas_exportar"),
    path("marcas/<int:id_marca>/", marcas.detalhe, name="marca_detalhe"),
    path("marcas/<int:id_marca>/ficha.pdf", marcas.ficha, name="marca_ficha"),
    path("marcas/<int:id_marca>/editar/", marcas.editar, name="marca_editar"),
    path("marcas/<int:id_marca>/excluir/", marcas.excluir, name="marca_excluir"),
    path("inversores/", inversores.lista, name="inversores"),
    path("inversores/novo/", inversores.novo, name="inversor_novo"),
    path("inversores/exportar/<formato:formato>/", inversores.exportar, name="inversores_exportar"),
    path("inversores/<int:id_inversor>/", inversores.detalhe, name="inversor_detalhe"),
    path("inversores/<int:id_inversor>/ficha.pdf", inversores.ficha, name="inversor_ficha"),
    path("inversores/<int:id_inversor>/editar/", inversores.editar, name="inversor_editar"),
    path("inversores/<int:id_inversor>/excluir/", inversores.excluir, name="inversor_excluir"),
    path("inversores/<int:id_inversor>/historico/", inversores.registrar_historico,
         name="inversor_historico"),
    path("auditoria/", auditoria.lista, name="auditoria"),
]
