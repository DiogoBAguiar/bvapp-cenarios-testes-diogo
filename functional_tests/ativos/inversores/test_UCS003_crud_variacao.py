'''
UCS003 - Manter inversor com validação de unicidade e histórico

Objetivo: Garantir que o ciclo de cadastro, consulta, alteração e
exclusão de um inversor proteja a série única e preserve o histórico,
inativando o inversor em vez de removê-lo.

Requisitos:
- #24233 - Inclusão de inversores
- #24249 - Consulta de inversores
- #24253 - Atualização de inversores
- #24254 - Exclusão de inversores

Ator:
- Administrador

Autor: Diogo Bruno Ferreira Martins de Aguiar
'''
from selenium.webdriver.support.ui import Select

from functional_tests.ativos.inversores.base import InversoresFunctionalTest

SERIE = "INV-ESTUDO-HIST-001"


class ManterInversorComHistoricoTest(InversoresFunctionalTest):

    def setUp(self):
        super().setUp()
        self.marca = self.criar_marca("Marca Estudo A")

    # 🟠 [A1] - BUSCAR INVERSOR
    # ---------------------------------------------------------------

    # O administrador acessa a página de consulta de inversores.

    # O sistema exibe a lista de inversores cadastrados.

    # O administrador digita a série 'INV-ESTUDO-HIST-001' no campo de busca
    # e seleciona 'Pesquisar'.

    # O sistema exibe os inversores que correspondem ao termo digitado.
    # (Passos implementados em buscar_inversor(), functional_tests/ativos/inversores/base.py.)

    # 🟢 [FP] - FLUXO PRINCIPAL
    # ---------------------------------------------------------------
    def test_fp_serie_unica_edicao_historico_e_inativacao(self):
        # O administrador acessa a página de cadastro de inversores e preenche
        # os dados obrigatórios do inversor 'INV-ESTUDO-HIST-001': marca 'Marca
        # Estudo A', modelo 'Modelo Estudo A', fornecedor, usina e operadora de
        # estudo, potência de 5 kW, instalação em 01/10/2026 e situação 'Ativo'.
        self.abrir("/inversores/novo/")
        self.preencher_inversor(SERIE)

        # Ele seleciona a opção "Salvar".
        self.clicar("Salvar")

        # O sistema verifica os dados [RN1] e cria o inversor.
        self.esperar_texto("Inversor cadastrado com sucesso")

        # O administrador volta à página de cadastro, informa de novo a série
        # 'INV-ESTUDO-HIST-001' e seleciona "Salvar".
        self.abrir("/inversores/novo/")
        self.preencher_inversor(SERIE, potencia="9")
        self.clicar("Salvar")

        # O sistema recusa o cadastro e informa que a série já existe. [RN1]
        self.esperar_texto("Já existe um inversor com este número de série.")

        # O administrador executa [A1] e verifica que existe apenas um inversor
        # com essa série, com marca, modelo e potência informados.
        self.buscar_inversor(SERIE)
        linhas = self.linhas_da_tabela()
        self.assertEqual(len(linhas), 1)
        for valor in ("Marca Estudo A", "Modelo Estudo A", "5 kW"):
            self.assertIn(valor, linhas[0])

        # O administrador seleciona o inversor e clica no botão para editar.
        self.abrir_inversor(SERIE)
        self.clicar("Editar")

        # O sistema exibe a página de edição. O administrador verifica que a
        # série não pode ser alterada [RN2], muda a potência para 6 kW e
        # seleciona "Salvar".
        self.assertIsNotNone(self.campo("numero_serie").get_attribute("readonly"))
        self.preencher("potencia_kw", "6")
        self.clicar("Salvar")

        # O sistema salva os dados. O administrador executa [A1] e verifica que
        # a mesma série exibe 6 kW.
        self.esperar_texto("Dados do inversor atualizados com sucesso")
        self.buscar_inversor(SERIE)
        self.assertIn("6 kW", self.linhas_da_tabela()[0])

        # O administrador prepara um histórico de geração ou manutenção para o
        # mesmo inversor, pelo meio acordado para a massa de estudo, e confere
        # que esse histórico aparece na consulta. O inversor continua sem
        # painéis vinculados. [A3]
        # Meio adotado neste projeto: o formulário "Registrar histórico" do detalhe.
        self.abrir_inversor(SERIE)
        self.preencher("historico_data", "15/10/2026")
        Select(self.campo("historico_tipo")).select_by_visible_text("Manutenção")
        self.preencher("historico_descricao", "Troca de ventoinha")
        self.clicar("Registrar histórico")
        pagina = self.esperar_texto("Histórico registrado com sucesso")
        self.assertIn("15/10/2026 — Manutenção: Troca de ventoinha", pagina)
        self.assertIn("Nenhum painel vinculado.", pagina)

        # O administrador executa [A1], seleciona o inversor e a opção
        # 'Excluir'. [A2]
        self.abrir_inversor(SERIE)
        self.clicar("Excluir")

        # O sistema pede a confirmação. O administrador confere os dados e
        # confirma.
        pagina = self.esperar_texto("Confirma a exclusão do inversor")
        self.assertIn(SERIE, pagina)
        self.clicar("Confirmar exclusão")

        # O sistema inativa o inversor e preserva o cadastro e o histórico.
        # [RN3]
        self.esperar_texto("Inversor removido/inativado com sucesso")

        # O administrador localiza o inversor inativo e verifica que a
        # identificação e o histórico continuam disponíveis.
        self.assertIn("Inativo", self.buscar_inversor(SERIE))
        pagina = self.abrir_inversor(SERIE)
        self.assertIn("Situação: Inativo", pagina)
        self.assertIn("15/10/2026 — Manutenção: Troca de ventoinha", pagina)

    # 🟠 [A2] - EXCLUIR INVERSOR COM PAINEL VINCULADO
    # ---------------------------------------------------------------
    def test_a2_excluir_inversor_com_painel_vinculado(self):
        # O inversor tem painel vinculado. O administrador seleciona 'Excluir'.
        self.criar_inversor(SERIE, self.marca["id"], paineis=["PAINEL-ESTUDO-01"],
                            historico=[{"data": "2026-10-15", "tipo": "Geração", "descricao": "x"}])
        self.abrir_inversor(SERIE)
        self.clicar("Excluir")

        # O sistema recusa a exclusão, informa o impedimento e o inversor
        # continua cadastrado. [RN4]
        self.esperar_texto("Exclusão não permitida: o inversor possui painéis vinculados.")
        self.assertEqual(self.inversores_com_serie(SERIE)[0]["situacao"], "Ativo")

    # 🟠 [A3] - HISTÓRICO NÃO PREPARADO
    # ---------------------------------------------------------------
    def test_a3_historico_invalido_nao_e_registrado(self):
        # Se não houver meio definido para preparar ou consultar o histórico, o
        # administrador marca a exclusão como BLOQUEADA e não segue o fluxo.
        # Neste projeto o meio existe; o teste garante que um histórico sem
        # descrição não é preparado por engano.
        self.criar_inversor(SERIE, self.marca["id"])
        self.abrir_inversor(SERIE)
        self.preencher("historico_data", "15/10/2026")
        self.clicar("Registrar histórico")
        self.esperar_texto("Informe data, tipo e descrição do histórico.")
        self.assertEqual(self.inversores_com_serie(SERIE)[0]["historico"], [])


# 🟣 [RN1] SÉRIE ÚNICA
# ---------------------------------------------------------------

# O número de série deve ser único entre os inversores (CA #24416,
# CA-2.1.1.1.04). Uma segunda inclusão com a mesma série é recusada.

# 🟣 [RN2] SÉRIE NÃO EDITÁVEL
# ---------------------------------------------------------------

# Na edição, o número de série é somente leitura (CA-2.1.1.3.02).

# 🟣 [RN3] EXCLUSÃO COM HISTÓRICO
# ---------------------------------------------------------------

# Inversor com histórico de geração ou manutenção é inativado, e não
# removido; o histórico é preservado (CA #24475, CA-2.1.1.4.03).

# 🟣 [RN4] EXCLUSÃO COM PAINEL VINCULADO
# ---------------------------------------------------------------

# Inversor com painel vinculado não pode ser excluído (CA-2.1.1.4.02, a
# validar, inclusive a precedência quando também há histórico).


# Pendências de validação: docs/pendencias.md (UCS003).
# Especificação completa: docs/fluxos/UCS003_crud_variacao.md.
