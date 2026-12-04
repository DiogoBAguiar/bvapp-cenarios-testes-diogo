'''
UCS004 - Manter fabricante com validação de contato e cancelamento

Objetivo: Garantir que o ciclo de cadastro, consulta, alteração e
exclusão de um fabricante não grave e-mail inválido nem alterações
canceladas, e preserve a identificação usada pelos equipamentos após a
inativação.

Requisitos:
- #24272 - Inclusão de marcas
- #24273 - Consulta de marcas
- #24275 - Atualização de marcas
- #24278 - Exclusão de marcas

Ator:
- Administrador

Autor: Diogo Bruno Ferreira Martins de Aguiar
'''
from selenium.webdriver.common.by import By

from functional_tests.base import FunctionalTest

NOME = "Marca Estudo Cancelamento"


class ManterFabricanteComCancelamentoTest(FunctionalTest):

    def setUp(self):
        super().setUp()
        self.criar_usuario("admin", "Administrador Estudo", "administrador")
        self.entrar_como("admin")

    # 🟠 [A1] - BUSCAR FABRICANTE
    # ---------------------------------------------------------------
    def buscar_fabricante(self):
        # O administrador acessa a página de consulta de marcas.
        self.abrir("/marcas/")
        # O sistema exibe a lista de marcas cadastradas.
        self.esperar_texto("Marcas cadastradas")
        # O administrador digita 'Marca Estudo Cancelamento' no campo de busca e
        # seleciona 'Pesquisar'.
        self.preencher("q", NOME)
        self.clicar("Pesquisar")
        # O sistema exibe as marcas que correspondem ao termo digitado.
        return self.esperar_texto(NOME)

    def email_gravado(self):
        return self.marcas_com_nome(NOME)[0]["email_suporte"]

    # 🟢 [FP] - FLUXO PRINCIPAL
    # ---------------------------------------------------------------
    def test_fp_ciclo_com_email_invalido_cancelamentos_e_inativacao(self):
        # O administrador acessa a página de cadastro de marcas e preenche nome
        # 'Marca Estudo Cancelamento', identificação internacional, situação
        # 'Ativo' e e-mail de suporte 'suporte@example.invalid'.
        self.abrir("/marcas/nova/")
        self.preencher("nome", NOME)
        self.preencher("tipo_identificacao", "Código de estudo")
        self.preencher("id_internacional", "ID-ESTUDO-CANC")
        self.campo("situacao").send_keys("Ativo")
        self.preencher("email_suporte", "suporte@example.invalid")

        # Ele seleciona a opção "Salvar". [A2]
        self.clicar("Salvar")

        # O sistema verifica os dados [RN1] e confirma a inclusão do fabricante.
        self.esperar_texto("Marca cadastrada com sucesso")

        # O administrador executa [A1], abre o detalhe e confere identificação e
        # contato.
        self.buscar_fabricante()
        self.browser.find_element(By.LINK_TEXT, NOME).click()
        pagina = self.esperar_texto("Detalhe da marca")
        self.assertIn("ID-ESTUDO-CANC", pagina)
        self.assertIn("suporte@example.invalid", pagina)

        # O administrador seleciona o fabricante e clica no botão para editar.
        self.clicar("Editar")

        # O sistema exibe a página de edição com os campos preenchidos.
        self.esperar_texto("Editar marca")
        self.assertEqual(self.campo("nome").get_attribute("value"), NOME)

        # O administrador troca o e-mail para 'sem-arroba' e seleciona "Salvar".
        self.preencher("email_suporte", "sem-arroba")
        self.clicar("Salvar")

        # O sistema recusa a atualização e não grava o contato inválido. [RN2]
        self.esperar_texto("Informe um e-mail de suporte válido.")
        self.assertEqual(self.email_gravado(), "suporte@example.invalid")

        # O administrador corrige o e-mail para 'novo@example.invalid' e
        # seleciona 'Cancelar'.
        self.preencher("email_suporte", "novo@example.invalid")
        self.clicar("Cancelar")

        # O sistema não grava a alteração. [RN3]
        self.esperar_texto("Detalhe da marca")
        self.assertEqual(self.email_gravado(), "suporte@example.invalid")

        # O administrador abre a edição de novo, informa 'novo@example.invalid'
        # e seleciona "Salvar".
        self.clicar("Editar")
        self.preencher("email_suporte", "novo@example.invalid")
        self.clicar("Salvar")

        # O sistema salva o novo contato no mesmo fabricante, exibe mensagem de
        # sucesso e registra a alteração na auditoria. [RN5]
        self.esperar_texto("Marca atualizada com sucesso")
        self.assertEqual(self.email_gravado(), "novo@example.invalid")
        self.assertEqual(len(self.marcas_com_nome(NOME)), 1)
        self.abrir("/auditoria/")
        self.esperar_texto("email_suporte: suporte@example.invalid → novo@example.invalid")

        # O fabricante tem um modelo ou equipamento vinculado. O administrador
        # executa [A1], seleciona o fabricante e a opção 'Excluir'.
        marca = self.marcas_com_nome(NOME)[0]
        self.vincular_inversor(marca["id"], "INV-ESTUDO-CANC-001")
        self.buscar_fabricante()
        self.browser.find_element(By.LINK_TEXT, NOME).click()
        self.esperar_texto("Detalhe da marca")
        self.clicar("Excluir")

        # O sistema pede a confirmação. O administrador cancela e o fabricante
        # continua disponível. [RN3]
        self.esperar_texto(f"Confirma a exclusão da marca {NOME}?")
        self.clicar("Cancelar")
        self.assertIn("Situação: Ativo", self.esperar_texto("Detalhe da marca"))

        # O administrador seleciona 'Excluir' de novo, confere o nome e
        # confirma.
        self.clicar("Excluir")
        self.esperar_texto(f"Confirma a exclusão da marca {NOME}?")
        self.clicar("Confirmar exclusão")

        # O sistema inativa o fabricante e preserva as referências. [RN4]
        self.esperar_texto("Marca inativada")
        self.assertIsNotNone(self.marca_no_arquivo(marca["id"]))

        # O administrador executa [A1] e verifica que o fabricante aparece como
        # 'Inativo' e continua identificado nos cadastros vinculados.
        self.assertIn("Inativo", self.buscar_fabricante())
        self.browser.find_element(By.LINK_TEXT, NOME).click()
        pagina = self.esperar_texto("Equipamentos vinculados")
        self.assertIn("INV-ESTUDO-CANC-001", pagina)

    # 🟠 [A2] - NOME JÁ USADO
    # ---------------------------------------------------------------
    def test_a2_nome_ja_usado(self):
        self.criar_marca(NOME)

        # O administrador tenta cadastrar outra marca com um nome já cadastrado
        # e seleciona "Salvar".
        self.abrir("/marcas/nova/")
        self.preencher("nome", NOME.upper())
        self.preencher("tipo_identificacao", "Código de estudo")
        self.preencher("id_internacional", "ID-OUTRO")
        self.clicar("Salvar")

        # O sistema impede o cadastro duplicado (CA #24556).
        self.esperar_texto("Já existe uma marca com este nome.")
        self.assertEqual(self.marcas_com_nome(NOME.upper()), [])


# 🟣 [RN1] VALIDAÇÃO DOS CAMPOS
# ---------------------------------------------------------------

# Nome, identificação internacional e situação são obrigatórios; site e
# telefone são opcionais. A situação aceita Ativo ou Inativo (CA
# #24553).

# 🟣 [RN2] E-MAIL DE SUPORTE
# ---------------------------------------------------------------

# O e-mail de suporte precisa ter formato válido (CA-2.1.4.1.3.05).

# 🟣 [RN3] CANCELAMENTO
# ---------------------------------------------------------------

# Cancelar a edição não grava a alteração digitada (CA-2.1.4.1.3.04).
# Cancelar a confirmação de exclusão mantém o fabricante disponível.

# 🟣 [RN4] EXCLUSÃO COM VÍNCULO
# ---------------------------------------------------------------

# Somente administradores podem excluir marcas (CA #24595). Com
# vínculos, o fabricante é inativado e as referências são preservadas; a
# exclusão não é definitiva (US #24600).

# 🟣 [RN5] AUDITORIA
# ---------------------------------------------------------------

# A alteração confirmada é registrada na auditoria (CA-2.1.4.1.3.11).


# Pendências de validação: docs/pendencias.md (UCS004).
# Especificação completa: docs/fluxos/UCS004_crud_variacao.md.
