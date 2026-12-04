"""Telas do cadastro de marcas (fabricantes)."""
from django.contrib import messages
from django.shortcuts import redirect, render

from ativos import exportacao
from ativos.formularios import MarcaForm
from ativos.servicos import marcas
from ativos.views.comum import copiar_erros, exportar_consulta, obter_ou_404, paginar
from contas.permissoes import requer_permissao


def _marca_ou_404(id_marca):
    return obter_ou_404(marcas.obter_marca, id_marca, marcas.MarcaNaoEncontrada, "Marca não encontrada.")


def _consulta(request):
    termo = request.GET.get("q", "").strip()
    ordem = request.GET.get("ordem", marcas.ORDEM_PADRAO)
    return termo, ordem, marcas.buscar_marcas(termo, ordem)


@requer_permissao("marcas.listar")
def lista(request):
    termo, ordem, encontradas = _consulta(request)
    pagina, query = paginar(request, encontradas)
    return render(request, "ativos/marcas/lista.html", {
        "pagina": pagina, "query": query, "total": len(encontradas),
        "termo": termo, "ordem": ordem, "ordens": marcas.ORDENS,
    })


@requer_permissao("marcas.listar")
def exportar(request, formato):
    """Exportação coletiva: todos os registros filtrados, na ordem da consulta."""
    _, _, encontradas = _consulta(request)
    return exportar_consulta(
        request, formato, encontradas, tabela=marcas.tabela_de_exportacao,
        nome="marcas", titulo="Marcas (fabricantes)", url_lista="ativos:marcas",
        vazio="Nenhuma marca atende aos filtros; nenhum arquivo foi gerado.",
    )


@requer_permissao("marcas.criar")
def nova(request):
    form = MarcaForm(request.POST or None, initial={"situacao": "Ativo"})
    if request.method == "POST" and form.is_valid():
        try:
            marca = marcas.criar_marca(form.cleaned_data, request.usuario)
        except marcas.DadosInvalidos as erro:
            copiar_erros(form, erro.erros)
        else:
            messages.success(request, "Marca cadastrada com sucesso")
            return redirect("ativos:marca_detalhe", id_marca=marca["id"])
    return render(request, "ativos/marcas/formulario.html", {"form": form, "titulo": "Cadastrar marca"})


@requer_permissao("marcas.visualizar")
def detalhe(request, id_marca):
    marca = _marca_ou_404(id_marca)
    return render(request, "ativos/marcas/detalhe.html",
                  {"marca": marca, "equipamentos": marcas.equipamentos_vinculados(id_marca)})


@requer_permissao("marcas.visualizar")
def ficha(request, id_marca):
    """Ficha individual em PDF da marca selecionada (UCS009)."""
    try:
        campos, tabela = marcas.ficha(id_marca)
    except marcas.MarcaNaoEncontrada:
        messages.error(request, "A marca solicitada não está mais disponível; nenhuma ficha foi gerada.")
        return redirect("ativos:marcas")
    nome = dict(campos)["Nome"]
    conteudo = exportacao.gerar_ficha_pdf(f"Ficha do fabricante {nome}", campos, tabela)
    return exportacao.resposta_de_arquivo(conteudo, f"ficha-marca-{id_marca}.pdf")


@requer_permissao("marcas.editar")
def editar(request, id_marca):
    marca = _marca_ou_404(id_marca)
    form = MarcaForm(request.POST or None, initial=marca)
    if request.method == "POST" and form.is_valid():
        try:
            marcas.atualizar_marca(id_marca, form.cleaned_data, request.usuario)
        except marcas.DadosInvalidos as erro:
            copiar_erros(form, erro.erros)
        else:
            messages.success(request, "Marca atualizada com sucesso")
            return redirect("ativos:marca_detalhe", id_marca=id_marca)
    return render(request, "ativos/marcas/formulario.html",
                  {"form": form, "titulo": "Editar marca", "marca": marca})


@requer_permissao("marcas.excluir")
def excluir(request, id_marca):
    marca = _marca_ou_404(id_marca)
    if request.method == "POST":
        resultado = marcas.excluir_marca(id_marca, request.usuario)
        if resultado == "inativada":
            messages.success(request, "Marca inativada: possui vínculos e continua identificada nos cadastros que a utilizam.")
            return redirect("ativos:marca_detalhe", id_marca=id_marca)
        messages.success(request, "Marca excluída com sucesso")
        return redirect("ativos:marcas")
    return render(request, "ativos/marcas/confirmar_exclusao.html",
                  {"marca": marca, "vinculada": marcas.possui_vinculos(id_marca)})
