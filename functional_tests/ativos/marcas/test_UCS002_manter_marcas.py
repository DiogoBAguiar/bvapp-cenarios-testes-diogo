'''
UCS002 - Manter marcas

Objetivo: Permitir que o administrador cadastre, consulte, altere e
exclua marcas (fabricantes).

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


class ManterMarcasTest(FunctionalTest):

    def setUp(self):
        super().setUp()
        self.criar_usuario("admin", "Administrador Estudo", "administrador")
        self.entrar_como("admin")

    # 🟠 [A1] - BUSCAR MARCA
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
        self.esperar_texto("Detalhe da marca")

    # 🟢 [FP] - FLUXO PRINCIPAL
    # ---------------------------------------------------------------
    def test_fp_cadastrar_e_consultar_marca(self):
        # O administrador acessa a página de cadastro de marcas. Ele observa
        # que existem os campos:
        self.abrir("/marcas/nova/")
        self.esperar_texto("Cadastrar marca")
        for campo in ("nome", "tipo_identificacao", "id_internacional", "situacao",
                      "email_suporte", "site_oficial", "telefone_suporte"):
            self.campo(campo)
        # -- Botão "Salvar"
        self.browser.find_element(By.XPATH, "//button[normalize-space()='Salvar']")

        # O administrador preenche nome 'Marca Estudo A', o tipo e o ID
        # internacional 'ID-ESTUDO-A', situação 'Ativo' e e-mail
        # 'suporte@example.invalid'. Ele deixa site e telefone em branco, porque
        # são opcionais.
        self.preencher("nome", "Marca Estudo A")
        self.preencher("tipo_identificacao", "Código de estudo")
        self.preencher("id_internacional", "ID-ESTUDO-A")
        self.campo("situacao").send_keys("Ativo")
        self.preencher("email_suporte", "suporte@example.invalid")

        # Ao concluir o cadastro, ele seleciona a opção "Salvar". [A4]
        self.clicar("Salvar")

        # O sistema verifica que os dados estão corretos [RN1][RN2], exibe a
        # mensagem "Marca cadastrada com sucesso" e registra a inclusão na
        # auditoria. [RN5]
        self.esperar_texto("Marca cadastrada com sucesso")

        # O administrador executa [A1].
        self.buscar_marca("Marca Estudo A")

        # O administrador abre o detalhe da marca e confere nome e e-mail. Os
        # contatos não informados aparecem como "Não informado" (a validar).
        # [A2][A3]
        self.browser.find_element(By.LINK_TEXT, "Marca Estudo A").click()
        pagina = self.esperar_texto("Detalhe da marca")
        self.assertIn("Marca Estudo A", pagina)
        self.assertIn("suporte@example.invalid", pagina)
        self.assertIn("Site oficial: Não informado", pagina)
        self.assertIn("Telefone de suporte: Não informado", pagina)

        # [RN5] A inclusão aparece na auditoria.
        self.abrir("/auditoria/")
        pagina = self.esperar_texto("Auditoria")
        self.assertIn("Inclusão", pagina)
        self.assertIn("Marca Estudo A", pagina)

    # 🟠 [A2] - EDITAR MARCA
    # ---------------------------------------------------------------
    def test_a2_editar_marca(self):
        self.criar_marca("Marca Estudo A", email_suporte="suporte@example.invalid")

        # O administrador executa [A1].
        # O administrador seleciona a marca na lista e clica no botão para
        # editar.
        self.abrir_marca("Marca Estudo A")
        self.clicar("Editar")

        # O sistema exibe a página de edição com os campos preenchidos com os
        # dados da marca.
        self.esperar_texto("Editar marca")
        self.assertEqual(self.campo("nome").get_attribute("value"), "Marca Estudo A")
        self.assertEqual(self.campo("email_suporte").get_attribute("value"),
                         "suporte@example.invalid")

        # O administrador altera o nome para 'Marca Estudo A Revisada', mantém o
        # e-mail e seleciona "Salvar". [A5][A6]
        self.preencher("nome", "Marca Estudo A Revisada")
        self.clicar("Salvar")

        # O sistema salva os dados, exibe a mensagem "Marca atualizada com
        # sucesso" e registra os valores anterior e posterior na auditoria.
        # [RN5]
        self.esperar_texto("Marca atualizada com sucesso")
        self.abrir("/auditoria/")
        pagina = self.esperar_texto("Alteração")
        self.assertIn("Marca Estudo A Revisada", pagina)
        self.assertIn("nome: Marca Estudo A → Marca Estudo A Revisada", pagina)

        # O administrador executa [A1] e verifica que a mesma marca aparece com
        # o novo nome e que os demais dados continuam iguais.
        self.abrir_marca("Marca Estudo A Revisada")
        pagina = self.texto_da_pagina()
        self.assertIn("suporte@example.invalid", pagina)
        self.assertIn("ID-ESTUDO-A", pagina)

    # 🟠 [A3] - EXCLUIR MARCA COM VÍNCULO
    # ---------------------------------------------------------------
    def test_a3_excluir_marca_com_vinculo(self):
        # A marca tem um modelo ou equipamento vinculado. O administrador
        # executa [A1], seleciona a marca e a opção 'Excluir'.
        marca = self.criar_marca("Marca Estudo A")
        self.vincular_inversor(marca["id"], "INV-VINCULO-001")
        self.abrir_marca("Marca Estudo A")
        self.clicar("Excluir")

        # O sistema pede a confirmação, exibindo o nome da marca.
        self.esperar_texto("Confirma a exclusão da marca Marca Estudo A?")

        # O administrador cancela. O sistema mantém a marca sem alteração.
        self.clicar("Cancelar")
        pagina = self.esperar_texto("Detalhe da marca")
        self.assertIn("Situação: Ativo", pagina)

        # O administrador seleciona 'Excluir' de novo e confirma.
        self.clicar("Excluir")
        self.esperar_texto("Confirma a exclusão da marca Marca Estudo A?")
        self.clicar("Confirmar exclusão")

        # O sistema torna a marca 'Inativa' e mantém os vínculos [RN4]; a marca
        # continua identificável nos cadastros que a utilizam.
        self.esperar_texto("Marca inativada")
        self.assertEqual(self.inversor_por_serie("INV-VINCULO-001")["marca_id"], marca["id"])

        # O administrador executa [A1] e verifica que a marca aparece como
        # 'Inativa'.
        linha = self.buscar_marca("Marca Estudo A")
        self.assertIn("Inativo", linha)

    def test_rn4_excluir_marca_sem_vinculo_remove_definitivamente(self):
        # [RN4] Sem vínculos, a exclusão é física (US #24600): o registro
        # sai do arquivo de dados, não apenas da lista.
        marca = self.criar_marca("Marca Sem Vinculo")
        self.abrir_marca("Marca Sem Vinculo")
        self.clicar("Excluir")
        self.esperar_texto("Confirma a exclusão da marca Marca Sem Vinculo?")
        self.clicar("Confirmar exclusão")
        self.esperar_texto("Marca excluída com sucesso")
        self.assertIsNone(self.marca_no_arquivo(marca["id"]))

    # 🟠 [A4] - NOME JÁ USADO
    # ---------------------------------------------------------------
    def test_a4_nome_ja_usado(self):
        self.criar_marca("Marca Estudo A")

        # O administrador tenta cadastrar uma nova marca com um nome já
        # cadastrado e seleciona "Salvar".
        self.abrir("/marcas/nova/")
        self.preencher("nome", "Marca Estudo A")
        self.preencher("tipo_identificacao", "Código de estudo")
        self.preencher("id_internacional", "ID-ESTUDO-B")
        self.clicar("Salvar")

        # O sistema impede o cadastro duplicado. [RN2]
        self.esperar_texto("Já existe uma marca com este nome.")
        self.assertEqual(len(self.marcas_com_nome("Marca Estudo A")), 1)

    # 🟠 [A5] - E-MAIL INVÁLIDO
    # ---------------------------------------------------------------
    def test_a5_email_invalido(self):
        self.criar_marca("Marca Estudo A", email_suporte="suporte@example.invalid")

        # Na edição, o administrador informa um e-mail de suporte sem formato
        # válido e seleciona "Salvar".
        self.abrir_marca("Marca Estudo A")
        self.clicar("Editar")
        self.preencher("email_suporte", "sem-arroba")
        self.clicar("Salvar")

        # O sistema recusa a atualização. [RN3]
        self.esperar_texto("Informe um e-mail de suporte válido.")
        self.assertEqual(self.marcas_com_nome("Marca Estudo A")[0]["email_suporte"],
                         "suporte@example.invalid")

    # 🟠 [A6] - CANCELAR EDIÇÃO
    # ---------------------------------------------------------------
    def test_a6_cancelar_edicao(self):
        self.criar_marca("Marca Estudo A")

        # Na edição, o administrador altera o nome e seleciona 'Cancelar'.
        self.abrir_marca("Marca Estudo A")
        self.clicar("Editar")
        self.preencher("nome", "Nome Que Não Deve Ficar")
        self.clicar("Cancelar")

        # O sistema não salva a alteração digitada (CA-2.1.4.1.3.04).
        self.esperar_texto("Detalhe da marca")
        self.assertEqual(self.marcas_com_nome("Nome Que Não Deve Ficar"), [])
        self.assertEqual(len(self.marcas_com_nome("Marca Estudo A")), 1)


# 🟣 [RN1] VALIDAÇÃO DOS CAMPOS
# ---------------------------------------------------------------

# Nome, identificação internacional e situação são obrigatórios; site e
# telefone são opcionais. A situação aceita Ativo ou Inativo (CA
# #24553). O formato do ID internacional ainda não está definido.

# 🟣 [RN2] NOME ÚNICO
# ---------------------------------------------------------------

# Não pode haver duas marcas com o mesmo nome (CA #24556).

# 🟣 [RN3] E-MAIL DE SUPORTE
# ---------------------------------------------------------------

# O e-mail de suporte precisa ter formato válido (CA-2.1.4.1.3.05).

# 🟣 [RN4] REGRAS DE EXCLUSÃO
# ---------------------------------------------------------------

# Somente administradores podem excluir marcas (CA #24595). Com
# vínculos, a marca é inativada e os vínculos são preservados; sem
# vínculos, a exclusão é física (US #24600).

# 🟣 [RN5] AUDITORIA
# ---------------------------------------------------------------

# Inclusão, alteração e exclusão são registradas na auditoria.


# Pendências de validação: docs/pendencias.md (UCS002).
# Especificação completa: docs/fluxos/UCS002_manter_marcas.md.
