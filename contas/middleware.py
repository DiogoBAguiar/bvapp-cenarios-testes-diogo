"""Coloca o usuário da sessão em ``request.usuario`` (ou ``None``)."""
from contas.usuarios import buscar_usuario

CHAVE_SESSAO = "usuario_login"


class UsuarioMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.usuario = buscar_usuario(request.session.get(CHAVE_SESSAO))
        return self.get_response(request)
