'''
UCS006 - Exportar ficha individual de inversores

Objetivo: Permitir que o administrador exporte em PDF a ficha de um
inversor específico e receba aviso quando o inversor não estiver
disponível.

Requisitos:
- #35875 - Exportação de inversores
- #24249 - Consulta de inversores
- US #24457

Ator:
- Administrador

Autor: Diogo Bruno Ferreira Martins de Aguiar
'''
from functional_tests.ativos.inversores.base import InversoresFunctionalTest

ALVO = "ESTUDO-INVERSORES-01"
CONTROLE = "CONTROLE-01"


class ExportarFichaDeInversorTest(InversoresFunctionalTest):

    def setUp(self):
        super().setUp()
        # Existem os inversores fictícios 'ESTUDO-INVERSORES-01' e
        # 'CONTROLE-01'.
        marca = self.criar_marca("Marca Estudo A")
        self.alvo = self.criar_inversor(ALVO, marca["id"], potencia_kw="8")
        self.criar_inversor(CONTROLE, marca["id"])

    # 🟢 [FP] - FLUXO PRINCIPAL
    # ---------------------------------------------------------------
    def test_fp_exportar_ficha_do_inversor_selecionado(self):
        # O administrador acessa a página de consulta de inversores e seleciona
        # 'ESTUDO-INVERSORES-01'.
        self.abrir_inversor(ALVO)

        # O administrador seleciona a opção de exportar a ficha em PDF. [A1]
        self.clicar("Exportar ficha (PDF)")

        # O sistema inicia o download e informa o resultado da obtenção do
        # arquivo.
        ficha = self.esperar_download(".pdf")

        # O administrador abre o PDF e verifica que ele identifica
        # 'ESTUDO-INVERSORES-01', e não 'CONTROLE-01'. [RN1] [A2]
        self.assert_pdf_lista_em_ordem(ficha, ["Ficha do inversor", ALVO, "Marca Estudo A", "8 kW"],
                                       ausentes=[CONTROLE])

        # O administrador registra como pendente a conferência dos demais campos
        # da ficha. [RN2]

    # 🟠 [A1] - INVERSOR INDISPONÍVEL
    # ---------------------------------------------------------------
    def test_a1_inversor_indisponivel(self):
        # O inversor selecionado deixou de estar disponível antes da
        # solicitação. O administrador seleciona a exportação da ficha.
        self.abrir_inversor(ALVO)
        self.remover_inversor_por_fora(self.alvo["id"])
        self.clicar("Exportar ficha (PDF)")

        # O sistema informa que o inversor está indisponível e não entrega a
        # ficha de outro registro.
        self.esperar_texto("O inversor solicitado não está mais disponível; nenhuma ficha foi gerada.")
        self.assert_nenhum_download()

    # 🟠 [A2] - INVERSOR DIFERENTE NO PDF
    # ---------------------------------------------------------------
    # O administrador verifica que o PDF entregue identifica outro inversor.
    # Ele registra o resultado como divergente, mesmo que o arquivo exista.
    # (Verificado no fluxo principal pela ausência de 'CONTROLE-01'.)


# 🟣 [RN1] FICHA DO REGISTRO SELECIONADO
# ---------------------------------------------------------------

# A ficha individual é um PDF do inversor selecionado. Um PDF coletivo
# não substitui a ficha.

# 🟣 [RN2] CAMPOS DA FICHA
# ---------------------------------------------------------------

# Os campos completos da ficha ainda não estão definidos e não são
# derivados das colunas do CSV. Até a definição, a avaliação desses
# campos fica BLOQUEADA, mesmo com a identidade correta.


# Pendências de validação: docs/pendencias.md (UCS006).
# Especificação completa: docs/fluxos/UCS006_exportacao_2.md.
