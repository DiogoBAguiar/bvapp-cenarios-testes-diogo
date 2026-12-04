"""Passos reaproveitados pelos cenários de inversores (UCS001, UCS003, UCS005-007)."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from functional_tests.base import FunctionalTest


class InversoresFunctionalTest(FunctionalTest):

    def setUp(self):
        super().setUp()
        self.criar_usuario("admin", "Administrador Estudo", "administrador")
        self.entrar_como("admin")

    # 🟠 [A1] - BUSCAR INVERSOR
    # ---------------------------------------------------------------
    def buscar_inversor(self, serie):
        # O administrador acessa a página de consulta de inversores.
        self.abrir("/inversores/")
        # O sistema exibe a lista de inversores cadastrados.
        self.esperar_texto("Inversores cadastrados")
        # O administrador digita a série no campo de busca e seleciona
        # 'Pesquisar'.
        self.preencher("serie", serie)
        self.clicar("Pesquisar")
        # O sistema exibe os inversores que correspondem ao termo digitado.
        return self.esperar_texto(serie)

    def abrir_inversor(self, serie):
        self.buscar_inversor(serie)
        self.browser.find_element(By.LINK_TEXT, serie).click()
        return self.esperar_texto("Detalhe do inversor")

    def preencher_inversor(self, serie, potencia="5", marca="Marca Estudo A"):
        self.preencher("numero_serie", serie)
        Select(self.campo("marca_id")).select_by_visible_text(marca)
        self.preencher("modelo", "Modelo Estudo A")
        self.preencher("fornecedor", "Fornecedor Estudo A")
        self.preencher("usina", "Usina Estudo A")
        self.preencher("operadora", "Operadora Estudo A")
        self.preencher("potencia_kw", potencia)
        self.preencher("data_instalacao", "01/10/2026")
        Select(self.campo("situacao")).select_by_visible_text("Ativo")

    def linhas_da_tabela(self):
        return [linha.text for linha in self.browser.find_elements(By.CSS_SELECTOR, "tbody tr")]
