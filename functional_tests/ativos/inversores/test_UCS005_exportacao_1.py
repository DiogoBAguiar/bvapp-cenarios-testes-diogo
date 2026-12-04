'''
UCS005 - Exportar consulta filtrada de inversores em todos os formatos

Objetivo: Permitir que o administrador exporte o resultado completo de
uma consulta filtrada de inversores, em cada formato obrigatório, na
mesma ordem da consulta.

Requisitos:
- #35875 - Exportação de inversores
- #24249 - Consulta de inversores
- US #24457

Ator:
- Administrador

Autor: Diogo Bruno Ferreira Martins de Aguiar
'''
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from functional_tests.ativos.inversores.base import InversoresFunctionalTest

ESTUDO = [f"ESTUDO-INVERSORES-{n:02d}" for n in range(1, 24)]
CONTROLES = [f"CONTROLE-{n:02d}" for n in range(1, 4)]
COLUNAS_CSV = ["Número de Série", "Potência", "Modelo", "Fabricante", "Fornecedor", "Usina",
               "Posse", "Situação", "Garantia de Compra", "Garantia de Instalação"]


class ExportarConsultaDeInversoresTest(InversoresFunctionalTest):

    def setUp(self):
        super().setUp()
        # Existem 23 inversores fictícios 'ESTUDO-INVERSORES-01' a '23' que
        # atendem ao filtro e três 'CONTROLE-01' a '03' que não atendem. A
        # página da consulta mostra dez registros.
        marca = self.criar_marca("Marca Estudo A")
        for numero, serie in enumerate(ESTUDO, start=1):
            self.criar_inversor(serie, marca["id"], potencia_kw=str(numero),
                                garantia_compra="Garantia compra estudo")
        for serie in CONTROLES:
            self.criar_inversor(serie, marca["id"])

    def filtrar_estudo_em_ordem_decrescente(self):
        self.abrir("/inversores/")
        self.esperar_texto("Inversores cadastrados")
        self.preencher("serie", "ESTUDO-INVERSORES")
        Select(self.campo("ordem")).select_by_visible_text("Série (Z→A)")
        self.clicar("Pesquisar")
        return self.esperar_texto("Total: 23 inversores")

    # 🟢 [FP] - FLUXO PRINCIPAL
    # ---------------------------------------------------------------
    def test_fp_exportar_pdf_e_csv_com_todos_os_registros_filtrados(self):
        # O administrador acessa a página de consulta de inversores. Ele observa
        # que existem filtros por série, modelo, fabricante, fornecedor, usina,
        # operadora e situação.
        self.abrir("/inversores/")
        self.esperar_texto("Inversores cadastrados")
        for filtro in ("serie", "modelo", "marca_id", "fornecedor", "usina", "operadora", "situacao"):
            self.campo(filtro)

        # O administrador aplica um filtro que seleciona os 23 inversores de
        # estudo e confere que o total exibido é 23.
        # O administrador escolhe uma ordenação e seleciona a exportação em PDF.
        # [A1]
        self.filtrar_estudo_em_ordem_decrescente()
        self.assertEqual(len(self.linhas_da_tabela()), 10)
        self.clicar("Exportar PDF")

        # O sistema inicia o download e informa o resultado da obtenção do
        # arquivo.
        pdf = self.esperar_download(".pdf")

        # O administrador abre o arquivo e verifica que os 23 inversores de
        # estudo estão nele, que nenhum dos três controles aparece [RN2] e que a
        # ordem é a mesma da consulta. [RN3]
        self.assert_pdf_lista_em_ordem(pdf, list(reversed(ESTUDO)), ausentes=CONTROLES)

        # O administrador repete a exportação nos demais formatos obrigatórios.
        # [RN1]
        self.clicar("Exportar CSV")
        csv = self.esperar_download(".csv")

        # No arquivo CSV, o administrador confere as colunas e os valores de
        # cada inversor exportado. [RN4]
        colunas, linhas = self.ler_csv(csv)
        self.assertEqual(colunas, COLUNAS_CSV)
        self.assertEqual([linha["Número de Série"] for linha in linhas], list(reversed(ESTUDO)))
        setimo = next(linha for linha in linhas if linha["Número de Série"] == "ESTUDO-INVERSORES-07")
        self.assertEqual(setimo, {
            "Número de Série": "ESTUDO-INVERSORES-07", "Potência": "7 kW",
            "Modelo": "Modelo Estudo A", "Fabricante": "Marca Estudo A",
            "Fornecedor": "Fornecedor Estudo A", "Usina": "Usina Estudo A",
            "Posse": "Operadora Estudo A", "Situação": "Ativo",
            "Garantia de Compra": "Garantia compra estudo", "Garantia de Instalação": "",
        })

        # O administrador vai para outra página da consulta e repete a
        # exportação. O arquivo continua com os 23 inversores. [RN2] [A2]
        self.limpar_downloads()
        self.clicar("Próxima")
        self.esperar_texto("Página 2 de 3")
        self.clicar("Exportar CSV")
        _, linhas = self.ler_csv(self.esperar_download(".csv"))
        self.assertEqual(len(linhas), 23)

    # 🟠 [A1] - FORMATOS DIVERGENTES ENTRE AS FONTES
    # ---------------------------------------------------------------
    def test_a1_formatos_oferecidos(self):
        # O administrador verifica que o sistema oferece formatos diferentes dos
        # exigidos por uma das fontes. Ele registra o conflito e marca a
        # avaliação dos formatos como BLOQUEADA até a decisão dos stakeholders.
        # CSV não substitui Excel. [RN1]
        # Registro: o sistema oferece PDF e CSV (CA01 da Feature #35875); Excel
        # (CA #24449) segue pendente de decisão em docs/pendencias.md.
        self.filtrar_estudo_em_ordem_decrescente()
        opcoes = [link.text for link in self.browser.find_elements(By.CSS_SELECTOR, "a.exportar")]
        self.assertEqual(opcoes, ["Exportar PDF", "Exportar CSV"])

    # 🟠 [A2] - CONSULTA VAZIA
    # ---------------------------------------------------------------
    def test_a2_consulta_vazia(self):
        # O administrador aplica um filtro que não retorna nenhum inversor e
        # solicita a exportação. O comportamento esperado ainda não está
        # definido; o administrador registra o que observar, sem presumir
        # arquivo vazio.
        # Comportamento adotado neste projeto (pendente de validação): avisar e
        # não entregar arquivo.
        self.abrir("/inversores/")
        self.preencher("serie", "SERIE-QUE-NAO-EXISTE")
        self.clicar("Pesquisar")
        self.esperar_texto("Nenhum inversor encontrado.")
        self.clicar("Exportar CSV")
        self.esperar_texto("Nenhum inversor atende aos filtros; nenhum arquivo foi gerado.")
        self.assert_nenhum_download()


# 🟣 [RN1] FORMATOS OBRIGATÓRIOS
# ---------------------------------------------------------------

# CONFLITO PENDENTE: o CA #24449 exige PDF e Excel; o CA01 da Feature
# #35875 descreve PDF e CSV. Cada arquivo entregue deve estar no formato
# solicitado. A ficha de um registro individual é em PDF.

# 🟣 [RN2] RESULTADO COMPLETO DA CONSULTA
# ---------------------------------------------------------------

# A exportação contém todos os registros que atendem aos filtros, e não
# apenas os da página exibida. Registros fora do filtro não entram.

# 🟣 [RN3] ORDENAÇÃO
# ---------------------------------------------------------------

# O arquivo segue a ordenação escolhida na consulta.

# 🟣 [RN4] COLUNAS DO CSV
# ---------------------------------------------------------------

# O CSV apresenta: Número de Série, Potência, Modelo, Fabricante,
# Fornecedor, Usina, Posse, Situação, Garantia de Compra e Garantia de
# Instalação. As colunas de PDF e Excel ainda não estão definidas.


# Pendências de validação: docs/pendencias.md (UCS005).
# Especificação completa: docs/fluxos/UCS005_exportacao_1.md.
