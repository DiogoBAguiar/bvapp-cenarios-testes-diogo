from django.shortcuts import render

from contas.permissoes import requer_permissao


@requer_permissao()
def inicio(request):
    return render(request, "ativos/inicio.html")
