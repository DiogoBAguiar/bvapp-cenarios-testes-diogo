"""Apoio reaproveitado pelas telas de cadastro."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse

from ativos import exportacao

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


def _filtros_sem_token(request) -> str:
    parametros = request.GET.copy()
    parametros.pop("token", None)
    return parametros.urlencode()


def exportar_consulta(request, formato, encontrados, *, tabela, nome, titulo, url_lista, vazio):
    """Responde a exportação coletiva de qualquer cadastro.

    ``tabela`` converte a lista em (colunas, linhas); consulta vazia ou falha
    não geram arquivo e voltam para a lista com os mesmos filtros.
    """
    voltar = redirect(f"{reverse(url_lista)}?{_filtros_sem_token(request)}")
    if not encontrados:
        messages.info(request, vazio)
        return voltar
    colunas, linhas = tabela(encontrados)
    try:
        if formato == "csv":
            conteudo, arquivo = exportacao.gerar_csv(colunas, linhas), f"{nome}.csv"
        else:
            conteudo = exportacao.gerar_pdf(titulo, colunas, linhas,
                                            subtitulo=f"{len(linhas)} registros exportados")
            arquivo = f"{nome}.pdf"
    except exportacao.ExportacaoFalhou:
        messages.error(request, exportacao.MENSAGEM_FALHA)
        return voltar
    return exportacao.resposta_de_arquivo(conteudo, arquivo, token=request.GET.get("token"))


def exportar_ficha(request, obter_ficha, id_registro, *, excecao, nome_arquivo, url_lista,
                   url_detalhe, indisponivel):
    """Ficha individual em PDF de qualquer cadastro; registro ausente ou falha
    não geram arquivo."""
    try:
        titulo, campos, tabela = obter_ficha(id_registro)
    except excecao:
        messages.error(request, indisponivel)
        return redirect(url_lista)
    try:
        conteudo = exportacao.gerar_ficha_pdf(titulo, campos, tabela)
    except exportacao.ExportacaoFalhou:
        messages.error(request, exportacao.MENSAGEM_FALHA)
        return redirect(url_detalhe, id_registro)
    return exportacao.resposta_de_arquivo(conteudo, nome_arquivo, token=request.GET.get("token"))
