"""
Decorador de autorização reaproveitável pelas views.

Autor: Diogo Bruno Ferreira Martins de Aguiar

Sem sessão: redireciona para a entrada. Sem a permissão: responde 403 e
não executa a view (a recusa vale também para acesso direto pelo endereço).
"""
from functools import wraps

from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import urlencode


def _redirecionar_para_entrada(request):
    destino = urlencode({"proximo": request.get_full_path()})
    return redirect(f"{reverse('contas:entrar')}?{destino}")


def requer_permissao(permissao: str | None = None):
    def decorador(view):
        @wraps(view)
        def protegida(request, *args, **kwargs):
            if request.usuario is None:
                return _redirecionar_para_entrada(request)
            if permissao and not request.usuario.pode(permissao):
                return render(request, "contas/acesso_negado.html", status=403)
            return view(request, *args, **kwargs)

        return protegida

    return decorador


def requer_login(view):
    """Exige apenas sessão iniciada, sem permissão específica."""
    return requer_permissao()(view)
