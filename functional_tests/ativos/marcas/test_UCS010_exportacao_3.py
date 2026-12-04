'''
UCS010 - Tratar autorização e falha de exportação de fabricantes

Objetivo: Garantir que a exportação de fabricantes seja recusada para
quem não tem a autorização correspondente, mostre o andamento e informe
falhas sem entregar conteúdo de erro como relatório.

Requisitos:
- #35912 - Exportação de fabricantes
- #24273 - Consulta de marcas (CA-2.1.4.1.2.01)
- US #25954

Ator:
- Administrador (prepara, exporta e confere os resultados)
- Usuário do Perfil B: não pode consultar a listagem
- Usuário do Perfil C: pode consultar a listagem, mas não visualizar
  o registro

Autor: Diogo Bruno Ferreira Martins de Aguiar
'''
from django.test import override_settings
from selenium.webdriver.common.by import By

from functional_tests.base import FunctionalTest

ALVO = "ESTUDO-MARCAS-01"
LISTA = "/marcas/"
FILTRO = "?q=ESTUDO-MARCAS"
FALHA = "Não foi possível gerar o arquivo de exportação. Nenhum arquivo foi entregue; tente novamente."


class AutorizacaoEFalhaDaExportacaoDeFabricantesTest(FunctionalTest):

    def setUp(self):
        super().setUp()
        # Existe o fabricante fictício 'ESTUDO-MARCAS-01'. Os perfis B e C são
        # sintéticos para este teste, não papéis novos do produto.
        self.criar_usuario("admin", "Administrador Estudo", "administrador")
        self.criar_usuario("perfil_b", "Usuário Perfil B", "perfil_b")
        self.criar_usuario("perfil_c", "Usuário Perfil C", "perfil_c")
        self.alvo = self.criar_marca(ALVO)
        self.detalhe = f"{LISTA}{self.alvo['id']}/"

    def anotar_enderecos(self):
        """O administrador exporta pela tela e anota os endereços usados."""
        self.entrar_como("admin")
        self.abrir(LISTA + FILTRO)
        coletiva = self.browser.find_element(By.LINK_TEXT, "Exportar CSV").get_attribute("href")
        self.abrir(self.detalhe)
        ficha = self.browser.find_element(By.LINK_TEXT, "Exportar ficha (PDF)").get_attribute("href")
        self.sair()
        return coletiva, ficha

    def assert_recusado_sem_arquivo(self, endereco):
        # [RN2] Recusa sem arquivo.
        self.browser.get(endereco)
        self.esperar_texto("Acesso negado")
        self.assertEqual(list(self.pasta_downloads.iterdir()), [])

    # 🟢 [FP] - FLUXO PRINCIPAL
    # ---------------------------------------------------------------
    def test_fp_exportacao_mostra_andamento_e_entrega_os_arquivos(self):
        # O administrador acessa a consulta de marcas, aplica um filtro e
        # seleciona a exportação coletiva. [A1][A3]
        self.entrar_como("admin")
        self.abrir(LISTA + FILTRO)
        exportar = self.browser.find_element(By.LINK_TEXT, "Exportar PDF")
        exportar.click()

        # Enquanto o arquivo é preparado, o sistema indica que a exportação está
        # em andamento e impede um novo acionamento da mesma ação. [RN3]
        self.assertEqual(exportar.get_attribute("aria-disabled"), "true")
        self.assertEqual(exportar.text, "Exportação em andamento…")

        # O sistema entrega o arquivo. O administrador anota o endereço e a
        # solicitação usados.
        self.esperar_download(".pdf")
        self.esperar_texto("Arquivo obtido com sucesso.")
        self.assertEqual(len(list(self.pasta_downloads.iterdir())), 1)

        # O administrador seleciona 'ESTUDO-MARCAS-01' e a exportação da ficha
        # individual. [A2][A4]
        self.limpar_downloads()
        self.abrir(self.detalhe)
        self.clicar("Exportar ficha (PDF)")

        # O sistema entrega a ficha. O administrador anota o endereço e a
        # solicitação usados. [A5]
        self.esperar_download(".pdf")

    # 🟠 [A1] - EXPORTAÇÃO COLETIVA SEM AUTORIZAÇÃO DE CONSULTA
    # ---------------------------------------------------------------
    def test_a1_coletiva_sem_autorizacao_de_consulta(self):
        coletiva, _ = self.anotar_enderecos()
        # O usuário do Perfil B abre diretamente o endereço anotado para a
        # exportação coletiva, sem usar os controles da tela.
        self.entrar_como("perfil_b")

        # O sistema recusa a exportação e não entrega nenhum relatório.
        # [RN1][RN2]
        self.assert_recusado_sem_arquivo(coletiva)

    # 🟠 [A2] - FICHA SEM AUTORIZAÇÃO DE VISUALIZAÇÃO
    # ---------------------------------------------------------------
    def test_a2_ficha_sem_autorizacao_de_visualizacao(self):
        coletiva, ficha = self.anotar_enderecos()
        # O usuário do Perfil C abre diretamente o endereço anotado para a ficha
        # de 'ESTUDO-MARCAS-01'.
        self.entrar_como("perfil_c")

        # O sistema recusa a exportação e não entrega nenhuma ficha. [RN1][RN2]
        self.assert_recusado_sem_arquivo(ficha)
        # Consultar a listagem autoriza a exportação coletiva, não a ficha. [RN1]
        self.browser.get(coletiva)
        self.esperar_download(".csv")

    # 🟠 [A3] - FALHA NA EXPORTAÇÃO COLETIVA
    # ---------------------------------------------------------------
    @override_settings(BVAPP_SIMULAR_FALHA_EXPORTACAO=True)
    def test_a3_falha_na_exportacao_coletiva(self):
        # Com uma falha de obtenção preparada, o administrador solicita a
        # exportação coletiva.
        self.entrar_como("admin")
        self.abrir(LISTA + FILTRO)
        self.clicar("Exportar PDF")

        # O sistema informa a falha e não entrega o conteúdo do erro como
        # relatório. [RN4]
        self.esperar_texto(FALHA)
        self.assertEqual(list(self.pasta_downloads.iterdir()), [])

    # 🟠 [A4] - FALHA NA FICHA INDIVIDUAL
    # ---------------------------------------------------------------
    @override_settings(BVAPP_SIMULAR_FALHA_EXPORTACAO=True)
    def test_a4_falha_na_ficha_individual(self):
        # Com a mesma falha preparada e o fabricante existente, o administrador
        # solicita a ficha individual.
        self.entrar_como("admin")
        self.abrir(self.detalhe)
        self.clicar("Exportar ficha (PDF)")

        # O sistema informa a falha e não apresenta o erro como ficha. [RN4]
        self.esperar_texto(FALHA)
        self.assertIn("Detalhe", self.texto_da_pagina())
        self.assertEqual(list(self.pasta_downloads.iterdir()), [])

    # 🟠 [A5] - OPÇÕES NA INTERFACE
    # ---------------------------------------------------------------
    def test_a5_opcoes_na_interface(self):
        # Os usuários dos Perfis B e C abrem a consulta, e o administrador
        # registra se as opções de exportação aparecem. Esconder a opção não
        # substitui a recusa verificada em [A1] e [A2].
        self.entrar_como("perfil_b")
        self.abrir(LISTA)
        self.esperar_texto("Acesso negado")
        self.assertNotIn("Exportar", self.texto_da_pagina())
        self.sair()

        self.entrar_como("perfil_c")
        self.abrir(LISTA + FILTRO)
        pagina = self.esperar_texto(ALVO)
        self.assertIn("Exportar PDF", pagina)
        # Sem autorização de visualizar, o registro não vira link para o detalhe.
        self.assertEqual(self.browser.find_elements(By.LINK_TEXT, ALVO), [])


# 🟣 [RN1] AUTORIZAÇÃO POR MODALIDADE
# ---------------------------------------------------------------

# A exportação coletiva exige autorização para consultar a listagem; a
# ficha individual exige autorização para visualizar o registro
# (CA-2.1.4.1.2.01). Consultar a listagem não autoriza a ficha.

# 🟣 [RN2] RECUSA SEM ARQUIVO
# ---------------------------------------------------------------

# Uma solicitação sem a autorização correspondente é recusada e nenhum
# arquivo é entregue. Qualquer arquivo entregue em [A1] ou [A2] é
# defeito de controle de acesso.

# 🟣 [RN3] EXPORTAÇÃO EM ANDAMENTO
# ---------------------------------------------------------------

# Durante a preparação, o sistema indica o andamento e não aceita um
# novo acionamento (CA03 da Feature #35912, a validar).

# 🟣 [RN4] FALHA NA OBTENÇÃO
# ---------------------------------------------------------------

# Em caso de falha, o sistema informa o problema e não entrega o erro
# como relatório (CA01 da Feature #35912, a validar). Nova tentativa e
# retomada ainda não estão definidas.


# Pendências de validação: docs/pendencias.md (UCS010).
# Especificação completa: docs/fluxos/UCS010_exportacao_3.md.
