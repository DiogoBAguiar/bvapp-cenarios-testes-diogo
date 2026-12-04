"""Passos reaproveitados pelos cenários de marcas (UCS002, UCS004, UCS008-010)."""
from selenium.webdriver.common.by import By

from functional_tests.base import FunctionalTest


class MarcasFunctionalTest(FunctionalTest):

    def setUp(self):
        super().setUp()
        self.criar_usuario("admin", "Administrador Estudo", "administrador")
        self.entrar_como("admin")

    # 🟠 [A1] - BUSCAR MARCA / FABRICANTE
    # ---------------------------------------------------------------
    def buscar_marca(self, termo):
        # O administrador acessa a página de consulta de marcas.
        self.abrir("/marcas/")
        # O sistema exibe a lista de marcas cadastradas.
        self.esperar_texto("Marcas cadastradas")
        # O administrador digita o termo no campo de busca e seleciona
        # 'Pesquisar'.
        self.preencher("q", termo)
        self.clicar("Pesquisar")
        # O sistema exibe as marcas que correspondem ao termo digitado.
        return self.esperar_texto(termo)

    def abrir_marca(self, nome):
        self.buscar_marca(nome)
        self.browser.find_element(By.LINK_TEXT, nome).click()
        return self.esperar_texto("Detalhe da marca")

    def preencher_marca(self, nome, id_internacional, email=""):
        self.preencher("nome", nome)
        self.preencher("tipo_identificacao", "Código de estudo")
        self.preencher("id_internacional", id_internacional)
        self.campo("situacao").send_keys("Ativo")
        self.preencher("email_suporte", email)
