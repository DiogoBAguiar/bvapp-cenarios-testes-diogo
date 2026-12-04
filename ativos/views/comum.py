"""Apoio reaproveitado pelas telas de cadastro."""
from django.core.paginator import Paginator
from django.http import Http404

ITENS_POR_PAGINA = 10


def copiar_erros(form, erros: dict[str, list[str]]) -> None:
    """Mostra no formulário os erros vindos das regras de negócio."""
    for campo, mensagens in erros.items():
        for mensagem in mensagens:
            form.add_error(campo, mensagem)


def obter_ou_404(obter, id_registro, excecao, mensagem):
    """Chama o serviço ``obter`` e traduz a ausência do registro em 404."""
    try:
        return obter(id_registro)
    except excecao:
        raise Http404(mensagem)


def paginar(request, lista):
    """Página atual da consulta (10 registros) e a query sem o número da página."""
    pagina = Paginator(lista, ITENS_POR_PAGINA).get_page(request.GET.get("pagina"))
    parametros = request.GET.copy()
    parametros.pop("pagina", None)
    return pagina, parametros.urlencode()
