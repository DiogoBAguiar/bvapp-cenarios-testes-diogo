"""
Geração reaproveitável de arquivos de exportação (CSV e PDF).

Autor: Diogo Bruno Ferreira Martins de Aguiar

As funções recebem colunas e linhas já prontas; não conhecem inversores
nem marcas, por isso servem a qualquer cadastro.
"""
import csv
import io
import re

from django.conf import settings
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

COOKIE_ANDAMENTO = "bvapp_exportacao"
MENSAGEM_FALHA = "Não foi possível gerar o arquivo de exportação. Nenhum arquivo foi entregue; tente novamente."


class ExportacaoFalhou(RuntimeError):
    """A obtenção do arquivo falhou; nada deve ser entregue como relatório."""


def _verificar_falha_preparada():
    if getattr(settings, "BVAPP_SIMULAR_FALHA_EXPORTACAO", False):
        raise ExportacaoFalhou("falha de obtenção preparada para o teste")


ESTILO_TABELA = TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f5f8b")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 7),
    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f5")]),
])


def gerar_csv(colunas: list[str], linhas: list[list[str]]) -> bytes:
    """CSV em UTF-8 com BOM e ';' (abre corretamente no Excel em português)."""
    _verificar_falha_preparada()
    saida = io.StringIO()
    escritor = csv.writer(saida, delimiter=";", lineterminator="\r\n")
    escritor.writerow(colunas)
    escritor.writerows(linhas)
    return ("\ufeff" + saida.getvalue()).encode("utf-8")


def _documento(buffer, titulo):
    return SimpleDocTemplate(
        buffer, pagesize=landscape(A4), title=titulo, author="BVapp — Ativos",
        leftMargin=1.2 * cm, rightMargin=1.2 * cm, topMargin=1.2 * cm, bottomMargin=1.2 * cm,
        pageCompression=0,  # texto legível no arquivo: permite conferir o conteúdo nos testes
    )


def gerar_pdf(titulo: str, colunas: list[str], linhas: list[list[str]], subtitulo: str = "") -> bytes:
    """Relatório tabular; o cabeçalho da tabela se repete a cada página."""
    _verificar_falha_preparada()
    buffer = io.BytesIO()
    estilos = getSampleStyleSheet()
    elementos = [Paragraph(titulo, estilos["Title"])]
    if subtitulo:
        elementos.append(Paragraph(subtitulo, estilos["Normal"]))
    elementos.append(Spacer(1, 0.4 * cm))
    tabela = Table([colunas, *linhas], repeatRows=1)
    tabela.setStyle(ESTILO_TABELA)
    elementos.append(tabela)
    _documento(buffer, titulo).build(elementos)
    return buffer.getvalue()


def gerar_ficha_pdf(titulo: str, campos: list[tuple[str, str]], tabela=None) -> bytes:
    """Ficha de um registro: pares rótulo/valor e, opcionalmente, uma tabela
    ``(titulo, colunas, linhas)`` de itens vinculados."""
    _verificar_falha_preparada()
    buffer = io.BytesIO()
    estilos = getSampleStyleSheet()
    elementos = [Paragraph(titulo, estilos["Title"])]
    quadro = Table([[rotulo, valor] for rotulo, valor in campos], colWidths=[6 * cm, 16 * cm])
    quadro.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
    ]))
    elementos.append(quadro)
    if tabela:
        subtitulo, colunas, linhas = tabela
        elementos += [Spacer(1, 0.5 * cm), Paragraph(subtitulo, estilos["Heading2"])]
        itens = Table([colunas, *linhas], repeatRows=1) if linhas else Paragraph("Nenhum.", estilos["Normal"])
        if linhas:
            itens.setStyle(ESTILO_TABELA)
        elementos.append(itens)
    _documento(buffer, titulo).build(elementos)
    return buffer.getvalue()


def resposta_de_arquivo(conteudo: bytes, nome_arquivo: str, token: str | None = None) -> HttpResponse:
    """Arquivo para download. O ``token`` volta em cookie para a tela saber
    que a exportação terminou ([RN3] do UCS007)."""
    tipo = "application/pdf" if nome_arquivo.endswith(".pdf") else "text/csv; charset=utf-8"
    resposta = HttpResponse(conteudo, content_type=tipo)
    resposta["Content-Disposition"] = f'attachment; filename="{nome_arquivo}"'
    if token and re.fullmatch(r"\d{1,20}", token):
        resposta.set_cookie(COOKIE_ANDAMENTO, token, max_age=60, samesite="Lax")
    return resposta
