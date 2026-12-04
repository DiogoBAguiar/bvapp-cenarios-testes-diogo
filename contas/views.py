from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from contas.middleware import CHAVE_SESSAO
from contas.usuarios import autenticar


def _destino_seguro(request) -> str:
    """Página para onde voltar após entrar; ignora endereços de outro site."""
    proximo = request.GET.get("proximo") or request.POST.get("proximo") or "/"
    if url_has_allowed_host_and_scheme(proximo, allowed_hosts={request.get_host()}):
        return proximo
    return "/"


def entrar(request):
    erro = None
    proximo = _destino_seguro(request)
    if request.method == "POST":
        usuario = autenticar(request.POST.get("login", ""), request.POST.get("senha", ""))
        if usuario:
            request.session.cycle_key()
            request.session[CHAVE_SESSAO] = usuario.login
            return redirect(proximo)
        erro = "Usuário ou senha inválidos."
    return render(request, "contas/entrar.html", {"erro": erro, "proximo": proximo})


@require_POST
def sair(request):
    request.session.flush()
    return redirect("contas:entrar")
