from django.shortcuts import render

from ativos import auditoria
from contas.permissoes import requer_permissao


@requer_permissao("auditoria.listar")
def lista(request):
    return render(request, "ativos/auditoria.html", {"registros": auditoria.listar_recentes()})
