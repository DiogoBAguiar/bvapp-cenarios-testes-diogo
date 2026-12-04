from django.shortcuts import render

from contas.permissoes import requer_login


@requer_login
def inicio(request):
    return render(request, "ativos/inicio.html")
