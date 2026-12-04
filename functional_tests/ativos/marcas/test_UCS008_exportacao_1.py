'''
UCS008 - Exportar consulta filtrada de fabricantes em todos os formatos

Objetivo: Permitir que o administrador exporte o resultado completo de
uma consulta filtrada de fabricantes, em PDF e CSV, na mesma ordem da
consulta.

Requisitos:
- #35912 - Exportação de fabricantes
- #24273 - Consulta de marcas
- US #25954

Ator:
- Administrador

Autor: Diogo Bruno Ferreira Martins de Aguiar
'''
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from functional_tests.ativos.marcas.base import MarcasFunctionalTest

ESTUDO = [f"ESTUDO-MARCAS-{n:02d}" for n in range(1, 24)]
CONTROLES = [f"CONTROLE-{n:02d}" for n in range(1, 4)]


class ExportarConsultaDeFabricantesTest(MarcasFunctionalTest):

    def setUp(self):
        super().setUp()
        # Existem 23 fabricantes fictícios 'ESTUDO-MARCAS-01' a '23' que atendem
        # ao filtro e três 'CONTROLE-01' a '03' que não atendem. A página da
        # consulta mostra dez registros.
        for numero, nome in enumerate(ESTUDO, start=1):
            self.criar_marca(nome, email_suporte=f"suporte{numero:02d}@example.invalid",
                             site_oficial=f"https://marca{numero:02d}.example.invalid",
                             telefone_suporte=f"(83) 3000-00{numero:02d}")
        for nome in CONTROLES:
            self.criar_marca(nome)

    def filtrar_estudo_em_ordem_decrescente(self):
        self.abrir("/marcas/")
        self.esperar_texto("Marcas cadastradas")
        self.preencher("q", "ESTUDO-MARCAS")
        Select(self.campo("ordem")).select_by_visible_text("Nome (Z→A)")
        self.clicar("Pesquisar")
        return self.esperar_texto("Total: 23 marcas")

    # 🟢 [FP] - FLUXO PRINCIPAL
    # ---------------------------------------------------------------
    def test_fp_exportar_pdf_e_csv_com_todos_os_registros_filtrados(self):
        # O administrador acessa a página de consulta de marcas. Ele observa que
        # existe a busca por fabricante.
        self.abrir("/marcas/")
        self.campo("q")

        # O administrador aplica um filtro que seleciona os 23 fabricantes de
        # estudo e confere que o total exibido é 23.
        # O administrador escolhe uma ordenação e seleciona a exportação em PDF.
        # [A1]
        self.filtrar_estudo_em_ordem_decrescente()
        self.assertEqual(len(self.browser.find_elements(By.CSS_SELECTOR, "tbody tr")), 10)
        self.clicar("Exportar PDF")

        # O sistema inicia o download e informa o resultado da obtenção do
        # arquivo.
        pdf = self.esperar_download(".pdf")

        # O administrador abre o arquivo e verifica que os 23 fabricantes de
        # estudo estão nele, que nenhum dos três controles aparece [RN2] e que a
        # ordem é a mesma da consulta. [RN3]
        self.assert_pdf_lista_em_ordem(pdf, list(reversed(ESTUDO)), ausentes=CONTROLES)

        # O administrador repete a exportação em CSV [RN1] e confere as colunas
        # e os valores de cada fabricante exportado. [RN4]
        self.clicar("Exportar CSV")
        colunas, linhas = self.ler_csv(self.esperar_download(".csv"))
        self.assertEqual(colunas, ["Nome", "Site Oficial", "E-mail de Suporte", "Telefone de Suporte"])
        self.assertEqual([linha["Nome"] for linha in linhas], list(reversed(ESTUDO)))
        self.assertEqual(linhas[-1], {
            "Nome": "ESTUDO-MARCAS-01", "Site Oficial": "https://marca01.example.invalid",
            "E-mail de Suporte": "suporte01@example.invalid", "Telefone de Suporte": "(83) 3000-0001",
        })

        # O administrador vai para outra página da consulta e repete a
        # exportação. O arquivo continua com os 23 fabricantes. [RN2] [A2]
        self.limpar_downloads()
        self.clicar("Próxima")
        self.esperar_texto("Página 2 de 3")
        self.clicar("Exportar CSV")
        _, linhas = self.ler_csv(self.esperar_download(".csv"))
        self.assertEqual(len(linhas), 23)

    # 🟠 [A1] - FORMATO AUSENTE
    # ---------------------------------------------------------------
    def test_a1_pdf_e_csv_sao_oferecidos(self):
        # O administrador verifica que o sistema não oferece PDF ou CSV. Ele
        # registra o requisito como não atendido, porque os dois formatos são
        # obrigatórios. [RN1]
        self.filtrar_estudo_em_ordem_decrescente()
        opcoes = [link.text for link in self.browser.find_elements(By.CSS_SELECTOR, "a.exportar")]
        self.assertEqual(opcoes, ["Exportar PDF", "Exportar CSV"])

    # 🟠 [A2] - CONSULTA VAZIA
    # ---------------------------------------------------------------
    def test_a2_consulta_vazia(self):
        # O administrador aplica um filtro que não retorna nenhum fabricante e
        # solicita a exportação. O comportamento esperado ainda não está
        # definido; o administrador registra o que observar, sem presumir
        # arquivo vazio.
        # Comportamento adotado neste projeto (pendente de validação): avisar e
        # não entregar arquivo.
        self.abrir("/marcas/?q=MARCA-QUE-NAO-EXISTE")
        self.esperar_texto("Nenhuma marca encontrada.")
        self.clicar("Exportar PDF")
        self.esperar_texto("Nenhuma marca atende aos filtros; nenhum arquivo foi gerado.")
        self.assert_nenhum_download()


# 🟣 [RN1] FORMATOS OBRIGATÓRIOS
# ---------------------------------------------------------------

# A exportação coletiva oferece PDF e CSV. Cada arquivo entregue deve
# estar no formato solicitado. A ficha de um registro individual é em
# PDF.

# 🟣 [RN2] RESULTADO COMPLETO DA CONSULTA
# ---------------------------------------------------------------

# A exportação contém todos os registros que atendem aos filtros, e não
# apenas os da página exibida. Registros fora do filtro não entram.

# 🟣 [RN3] ORDENAÇÃO
# ---------------------------------------------------------------

# O arquivo segue a ordenação escolhida na consulta.

# 🟣 [RN4] COLUNAS DO CSV
# ---------------------------------------------------------------

# O CSV apresenta: Nome, Site Oficial, E-mail de Suporte e Telefone de
# Suporte. Essas colunas vêm do levantamento e ainda não constam dos CAs
# da Feature #35912; o conteúdo do PDF também não está definido.


# Pendências de validação: docs/pendencias.md (UCS008).
# Especificação completa: docs/fluxos/UCS008_exportacao_1.md.
