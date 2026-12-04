"""Telas do cadastro de inversores."""
from datetime import date

from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from ativos import exportacao, repositorios
from ativos.formularios import SITUACOES, HistoricoForm, InversorForm
from ativos.servicos import inversores
from ativos.views.comum import copiar_erros, exportar_consulta, obter_ou_404, paginar
from contas.permissoes import requer_permissao

MENSAGEM_EXCLUSAO = "Inversor removido/inativado com sucesso"


def _inversor_ou_404(id_inversor):
    return obter_ou_404(inversores.obter_inversor, id_inversor,
                        inversores.InversorNaoEncontrado, "Inversor não encontrado.")


CAMPOS_FILTRO = ("serie", "modelo", "marca_id", "fornecedor", "usina", "operadora", "situacao")


def _consulta(request):
    filtros = {campo: request.GET.get(campo, "").strip() for campo in CAMPOS_FILTRO}
    ordem = request.GET.get("ordem", inversores.ORDEM_PADRAO)
    return filtros, ordem, inversores.buscar_inversores(filtros, ordem)


@requer_permissao("inversores.listar")
def lista(request):
    filtros, ordem, encontrados = _consulta(request)
    pagina, query = paginar(request, encontrados)
    return render(request, "ativos/inversores/lista.html", {
        "pagina": pagina, "query": query, "total": len(encontrados), "filtros": filtros,
        "ordem": ordem, "ordens": inversores.ORDENS, "situacoes": SITUACOES,
        "marcas": sorted(repositorios.marcas().listar(), key=lambda m: m["nome"].casefold()),
    })


@requer_permissao("inversores.listar")
def exportar(request, formato):
    """Exportação coletiva: todos os registros filtrados, na ordem da consulta."""
    _, _, encontrados = _consulta(request)
    return exportar_consulta(
        request, formato, encontrados, tabela=inversores.tabela_de_exportacao,
        nome="inversores", titulo="Inversores", url_lista="ativos:inversores",
        vazio="Nenhum inversor atende aos filtros; nenhum arquivo foi gerado.",
    )


@requer_permissao("inversores.criar")
def novo(request):
    form = InversorForm(request.POST or None, initial={"situacao": "Ativo"})
    if request.method == "POST" and form.is_valid():
        try:
            inversor = inversores.criar_inversor(form.cleaned_data, request.usuario)
        except inversores.DadosInvalidos as erro:
            copiar_erros(form, erro.erros)
        else:
            messages.success(
                request,
                "Inversor cadastrado com sucesso e vinculado à Operadora e Localização selecionadas",
            )
            return redirect("ativos:inversor_detalhe", id_inversor=inversor["id"])
    return render(request, "ativos/inversores/formulario.html",
                  {"form": form, "titulo": "Cadastrar inversor"})


@requer_permissao("inversores.visualizar")
def detalhe(request, id_inversor):
    return render(request, "ativos/inversores/detalhe.html",
                  {"inversor": _inversor_ou_404(id_inversor), "form_historico": HistoricoForm()})


@requer_permissao("inversores.visualizar")
def ficha(request, id_inversor):
    """Ficha individual em PDF do inversor selecionado (UCS006)."""
    try:
        inversor = inversores.obter_inversor(id_inversor)
    except inversores.InversorNaoEncontrado:
        messages.error(request, "O inversor solicitado não está mais disponível; nenhuma ficha foi gerada.")
        return redirect("ativos:inversores")
    conteudo = exportacao.gerar_ficha_pdf(f"Ficha do inversor {inversor['numero_serie']}",
                                          inversores.campos_da_ficha(inversor))
    return exportacao.resposta_de_arquivo(conteudo, f"ficha-inversor-{inversor['numero_serie']}.pdf")


@require_POST
@requer_permissao("inversores.editar")
def registrar_historico(request, id_inversor):
    _inversor_ou_404(id_inversor)
    form = HistoricoForm(request.POST)
    if form.is_valid():
        inversores.registrar_historico(id_inversor, form.como_registro(), request.usuario)
        messages.success(request, "Histórico registrado com sucesso")
    else:
        messages.error(request, "Informe data, tipo e descrição do histórico.")
    return redirect("ativos:inversor_detalhe", id_inversor=id_inversor)


@requer_permissao("inversores.editar")
def editar(request, id_inversor):
    inversor = _inversor_ou_404(id_inversor)
    inicial = {**inversor, "data_instalacao": date.fromisoformat(inversor["data_instalacao"])}
    form = InversorForm(request.POST or None, initial=inicial, edicao=True)
    if request.method == "POST" and form.is_valid():
        inversores.atualizar_inversor(id_inversor, form.cleaned_data, request.usuario)
        messages.success(request, "Dados do inversor atualizados com sucesso")
        return redirect("ativos:inversor_detalhe", id_inversor=id_inversor)
    return render(request, "ativos/inversores/formulario.html",
                  {"form": form, "titulo": "Editar inversor", "inversor": inversor})


@requer_permissao("inversores.excluir")
def excluir(request, id_inversor):
    inversor = _inversor_ou_404(id_inversor)
    if request.method == "POST":
        try:
            inversores.excluir_inversor(id_inversor, request.usuario)
        except inversores.ExclusaoNaoPermitida as erro:
            messages.error(request, str(erro))
            return redirect("ativos:inversor_detalhe", id_inversor=id_inversor)
        messages.success(request, MENSAGEM_EXCLUSAO)
        return redirect("ativos:inversores")
    return render(request, "ativos/inversores/confirmar_exclusao.html",
                  {"inversor": inversor, "impedimento": inversores.impedimento_de_exclusao(inversor)})
