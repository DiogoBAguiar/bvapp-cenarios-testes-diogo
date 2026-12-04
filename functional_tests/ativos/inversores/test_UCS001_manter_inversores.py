'''
UCS001 - Manter inversores

Objetivo: Permitir que o administrador cadastre, consulte, altere e
exclua inversores.

Requisitos:
- #24233 - Inclusão de inversores
- #24249 - Consulta de inversores
- #24253 - Atualização de inversores
- #24254 - Exclusão de inversores

Ator:
- Administrador

Autor: Diogo Bruno Ferreira Martins de Aguiar
'''
from selenium.webdriver.common.by import By

from functional_tests.ativos.inversores.base import InversoresFunctionalTest

SERIE = "INV-ESTUDO-001"


class ManterInversoresTest(InversoresFunctionalTest):

    def setUp(self):
        super().setUp()
        # Todos os vínculos já estão cadastrados e ativos.
        self.marca = self.criar_marca("Marca Estudo A")

    # 🟠 [A1] - BUSCAR INVERSOR
    # ---------------------------------------------------------------

    # O administrador acessa a página de consulta de inversores.

    # O sistema exibe a lista de inversores cadastrados.

    # O administrador digita a série 'INV-ESTUDO-001' no campo de busca e
    # seleciona 'Pesquisar'.

    # O sistema exibe os inversores que correspondem ao termo digitado.
    # (Passos implementados em buscar_inversor(), functional_tests/ativos/inversores/base.py.)

    # 🟢 [FP] - FLUXO PRINCIPAL
    # ---------------------------------------------------------------
    def test_fp_cadastrar_e_consultar_inversor(self):
        # O administrador acessa a página de cadastro de inversores. Ele
        # observa que existem os campos:
        self.abrir("/inversores/novo/")
        self.esperar_texto("Cadastrar inversor")
        # - Número de série
        # - Marca
        # - Modelo (pertencente à marca selecionada)
        # - Fornecedor
        # - Usina
        # - Operadora
        # - Potência nominal
        # - Data de instalação
        # - Situação
        # - Garantia de instalação
        # - Opções
        # -- Botão "Salvar"
        for campo in ("numero_serie", "marca_id", "modelo", "fornecedor", "usina",
                      "operadora", "potencia_kw", "data_instalacao", "situacao",
                      "garantia_instalacao"):
            self.campo(campo)
        self.browser.find_element(By.XPATH, "//button[normalize-space()='Salvar']")

        # O administrador preenche os campos com os dados do inversor: série
        # 'INV-ESTUDO-001', marca 'Marca Estudo A', modelo 'Modelo Estudo A',
        # fornecedor 'Fornecedor Estudo A', usina 'Usina Estudo A', operadora
        # 'Operadora Estudo A', potência de 5 kW, instalação em 01/10/2026 e
        # situação 'Ativo'. Todos os vínculos já estão cadastrados e ativos.
        self.preencher_inversor(SERIE)

        # Ao concluir o cadastro, ele seleciona a opção "Salvar". [A4]
        self.clicar("Salvar")

        # O sistema verifica que os dados estão corretos [RN1] e exibe a
        # mensagem "Inversor cadastrado com sucesso e vinculado à Operadora e
        # Localização selecionadas".
        self.esperar_texto(
            "Inversor cadastrado com sucesso e vinculado à Operadora e Localização selecionadas"
        )

        # O administrador executa [A1].
        self.buscar_inversor(SERIE)

        # O administrador verifica que o inversor cadastrado está na lista e que
        # série, marca, modelo, potência, instalação e situação são iguais aos
        # dados informados. [A2][A3]
        linhas = self.linhas_da_tabela()
        self.assertEqual(len(linhas), 1)
        for valor in (SERIE, "Marca Estudo A", "Modelo Estudo A", "5 kW", "01/10/2026", "Ativo"):
            self.assertIn(valor, linhas[0])

    # 🟠 [A2] - EDITAR INVERSOR
    # ---------------------------------------------------------------
    def test_a2_editar_inversor(self):
        self.criar_inversor(SERIE, self.marca["id"])

        # O administrador executa [A1].
        # O administrador seleciona o inversor na lista e clica no botão para
        # editar.
        self.abrir_inversor(SERIE)
        self.clicar("Editar")

        # O sistema exibe a página de edição com os campos preenchidos com os
        # dados do inversor. O administrador verifica que o número de série não
        # pode ser alterado. [RN2]
        self.esperar_texto("Editar inversor")
        serie = self.campo("numero_serie")
        self.assertEqual(serie.get_attribute("value"), SERIE)
        self.assertIsNotNone(serie.get_attribute("readonly"))
        self.assertEqual(self.campo("potencia_kw").get_attribute("value"), "5")

        # O administrador altera a potência de 5 kW para 6 kW e seleciona
        # "Salvar".
        self.preencher("potencia_kw", "6")
        self.clicar("Salvar")

        # O sistema salva os dados e exibe a mensagem "Dados do inversor
        # atualizados com sucesso".
        self.esperar_texto("Dados do inversor atualizados com sucesso")

        # O administrador executa [A1] e verifica que o mesmo inversor exibe 6
        # kW e que os demais dados continuam iguais.
        self.buscar_inversor(SERIE)
        linhas = self.linhas_da_tabela()
        self.assertEqual(len(linhas), 1)
        for valor in (SERIE, "Marca Estudo A", "Modelo Estudo A", "6 kW", "01/10/2026", "Ativo"):
            self.assertIn(valor, linhas[0])

    # 🟠 [A3] - EXCLUIR INVERSOR
    # ---------------------------------------------------------------
    def test_a3_excluir_inversor_sem_paineis_nem_historico(self):
        # O administrador executa [A1]. O inversor não tem painéis vinculados
        # nem histórico de geração ou manutenção.
        inversor = self.criar_inversor(SERIE, self.marca["id"])
        self.abrir_inversor(SERIE)

        # O administrador seleciona o inversor e a opção 'Excluir'. [A5][A6]
        self.clicar("Excluir")

        # O sistema pede a confirmação da exclusão, exibindo série e marca.
        pagina = self.esperar_texto("Confirma a exclusão do inversor")
        self.assertIn(SERIE, pagina)
        self.assertIn("Marca Estudo A", pagina)

        # O administrador confirma a exclusão.
        self.clicar("Confirmar exclusão")

        # O sistema remove o inversor definitivamente [RN3] e exibe a mensagem
        # "Inversor removido/inativado com sucesso".
        self.esperar_texto("Inversor removido/inativado com sucesso")

        # O administrador executa [A1] e verifica que o inversor não está na
        # lista. A remoção definitiva é conferida pelo meio acordado com os
        # stakeholders; a ausência na lista, sozinha, não a comprova.
        self.abrir("/inversores/?serie=" + SERIE)
        self.esperar_texto("Nenhum inversor encontrado.")
        # Meio adotado neste projeto: o registro não existe mais no arquivo JSON.
        self.assertIsNone(self.inversor_no_arquivo(inversor["id"]))

    # 🟠 [A4] - SÉRIE REPETIDA
    # ---------------------------------------------------------------
    def test_a4_serie_repetida(self):
        self.criar_inversor(SERIE, self.marca["id"])

        # O administrador tenta cadastrar um segundo inversor com a série
        # 'INV-ESTUDO-001' e seleciona "Salvar".
        self.abrir("/inversores/novo/")
        self.preencher_inversor(SERIE, potencia="7")
        self.clicar("Salvar")

        # O sistema impede o cadastro, informa que a série já existe [RN1] e não
        # cria outro inversor.
        self.esperar_texto("Já existe um inversor com este número de série.")
        self.assertEqual(len(self.inversores_com_serie(SERIE)), 1)

    # 🟠 [A5] - EXCLUIR INVERSOR COM PAINEL VINCULADO
    # ---------------------------------------------------------------
    def test_a5_excluir_inversor_com_painel_vinculado(self):
        self.criar_inversor(SERIE, self.marca["id"], paineis=["PAINEL-ESTUDO-01"])

        # O administrador executa [A1] para um inversor que tem painel vinculado
        # e seleciona 'Excluir'.
        self.abrir_inversor(SERIE)
        self.clicar("Excluir")

        # O sistema recusa a exclusão, informa o impedimento [RN3] e o inversor
        # continua cadastrado.
        pagina = self.esperar_texto("Exclusão não permitida")
        self.assertIn("painéis vinculados", pagina)
        self.assertNotIn("Confirmar exclusão", pagina)
        inversor = self.inversores_com_serie(SERIE)[0]
        self.assertEqual(inversor["situacao"], "Ativo")

    # 🟠 [A6] - EXCLUIR INVERSOR COM HISTÓRICO
    # ---------------------------------------------------------------
    def test_a6_excluir_inversor_com_historico(self):
        historico = [{"data": "2026-10-15", "tipo": "Manutenção", "descricao": "Troca de ventoinha"}]
        self.criar_inversor(SERIE, self.marca["id"], historico=historico)

        # O administrador executa [A1] para um inversor sem painel vinculado,
        # mas com histórico de geração ou manutenção, seleciona 'Excluir' e
        # confirma.
        self.abrir_inversor(SERIE)
        self.clicar("Excluir")
        self.esperar_texto("Confirma a exclusão do inversor")
        self.clicar("Confirmar exclusão")

        # O sistema inativa o inversor em vez de removê-lo e preserva o
        # histórico. [RN3]
        self.esperar_texto("Inversor removido/inativado com sucesso")
        inversor = self.inversores_com_serie(SERIE)[0]
        self.assertEqual(inversor["situacao"], "Inativo")
        self.assertEqual(inversor["historico"], historico)


# 🟣 [RN1] VALIDAÇÃO DOS CAMPOS
# ---------------------------------------------------------------

# Os dados obrigatórios precisam ser informados e o número de série deve
# ser único entre os inversores (CA #24416). A unidade e a
# obrigatoriedade da garantia de instalação estão pendentes.

# 🟣 [RN2] SÉRIE NÃO EDITÁVEL
# ---------------------------------------------------------------

# Na edição, o número de série é somente leitura (CA-2.1.1.3.02).

# 🟣 [RN3] REGRAS DE EXCLUSÃO
# ---------------------------------------------------------------

# Somente Administrador ou Gerente pode excluir (CA #24473). Sem painéis
# e sem histórico, o inversor é removido definitivamente
# (CA-2.1.1.4.01). Com painel vinculado, a exclusão é recusada
# (CA-2.1.1.4.02, a validar). Com histórico, o inversor é inativado e o
# histórico é preservado (CA-2.1.1.4.03).


# Pendências de validação: docs/pendencias.md (UCS001).
# Especificação completa: docs/fluxos/UCS001_manter_inversores.md.
