"""Testes unitários do gerador reaproveitável de CSV e PDF.

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
import csv
import io

from django.test import SimpleTestCase

from ativos.exportacao import gerar_csv, gerar_pdf

COLUNAS = ["Nome", "Situação"]
LINHAS = [["Alfa", "Ativo"], ["Beta; Ltda", "Inativo"]]


class GerarCsvTest(SimpleTestCase):

    def test_utf8_com_bom_e_separador_ponto_e_virgula(self):
        conteudo = gerar_csv(COLUNAS, LINHAS)
        self.assertTrue(conteudo.startswith(b"\xef\xbb\xbf"))
        leitor = csv.reader(io.StringIO(conteudo.decode("utf-8-sig")), delimiter=";")
        self.assertEqual(list(leitor), [COLUNAS, *LINHAS])

    def test_sem_linhas_tem_so_o_cabecalho(self):
        self.assertEqual(gerar_csv(COLUNAS, []).decode("utf-8-sig").strip(), "Nome;Situação")


class GerarPdfTest(SimpleTestCase):

    def test_pdf_com_titulo_e_linhas_em_ordem(self):
        conteudo = gerar_pdf("Relatório de estudo", COLUNAS, LINHAS)
        self.assertTrue(conteudo.startswith(b"%PDF"))
        self.assertIn(b"Relat", conteudo)
        self.assertLess(conteudo.find(b"Alfa"), conteudo.find(b"Beta"))

    def test_muitas_linhas_quebram_pagina_sem_perder_registros(self):
        linhas = [[f"REG-{n:03d}", "Ativo"] for n in range(120)]
        conteudo = gerar_pdf("Muitos", COLUNAS, linhas)
        self.assertGreater(conteudo.count(b"/Type /Page\n") + conteudo.count(b"/Type /Page "), 1)
        for linha in linhas:
            self.assertIn(linha[0].encode(), conteudo)


class GerarFichaPdfTest(SimpleTestCase):

    def test_ficha_com_campos_e_tabela_opcional(self):
        from ativos.exportacao import gerar_ficha_pdf

        conteudo = gerar_ficha_pdf(
            "Ficha de estudo",
            [("Nome", "Registro A"), ("Situacao", "Ativo")],
            tabela=("Itens vinculados", ["Codigo"], [["ITEM-1"], ["ITEM-2"]]),
        )
        self.assertTrue(conteudo.startswith(b"%PDF"))
        posicoes = [conteudo.find(t) for t in (b"Ficha de estudo", b"Registro A", b"Itens vinculados",
                                               b"ITEM-1", b"ITEM-2")]
        self.assertNotIn(-1, posicoes)
        self.assertEqual(posicoes, sorted(posicoes))

    def test_ficha_sem_tabela(self):
        from ativos.exportacao import gerar_ficha_pdf

        self.assertIn(b"Registro A", gerar_ficha_pdf("Ficha", [("Nome", "Registro A")]))


class FalhaSimuladaTest(SimpleTestCase):

    def test_com_falha_preparada_nenhum_arquivo_e_gerado(self):
        from django.test import override_settings

        from ativos.exportacao import ExportacaoFalhou, gerar_ficha_pdf

        with override_settings(BVAPP_SIMULAR_FALHA_EXPORTACAO=True):
            for gerar in (lambda: gerar_csv(COLUNAS, LINHAS),
                          lambda: gerar_pdf("T", COLUNAS, LINHAS),
                          lambda: gerar_ficha_pdf("T", [("a", "b")])):
                with self.assertRaises(ExportacaoFalhou):
                    gerar()

    def test_sem_falha_preparada_gera_normalmente(self):
        self.assertTrue(gerar_csv(COLUNAS, LINHAS))


class RespostaDeArquivoTest(SimpleTestCase):

    def test_anexo_com_nome_e_tipo(self):
        from ativos.exportacao import resposta_de_arquivo

        resposta = resposta_de_arquivo(b"%PDF-1.4", "x.pdf")
        self.assertEqual(resposta["Content-Type"], "application/pdf")
        self.assertEqual(resposta["Content-Disposition"], 'attachment; filename="x.pdf"')

    def test_token_de_andamento_vira_cookie(self):
        from ativos.exportacao import COOKIE_ANDAMENTO, resposta_de_arquivo

        resposta = resposta_de_arquivo(b"a;b", "x.csv", token="12345")
        self.assertEqual(resposta.cookies[COOKIE_ANDAMENTO].value, "12345")

    def test_token_invalido_e_ignorado(self):
        from ativos.exportacao import COOKIE_ANDAMENTO, resposta_de_arquivo

        resposta = resposta_de_arquivo(b"a;b", "x.csv", token="<script>")
        self.assertNotIn(COOKIE_ANDAMENTO, resposta.cookies)
