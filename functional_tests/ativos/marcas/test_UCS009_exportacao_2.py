'''
UCS009 - Exportar ficha individual de fabricantes

Objetivo: Permitir que o administrador exporte em PDF a ficha de um
fabricante específico, com seus equipamentos associados, e receba aviso
quando o fabricante não estiver disponível.

Requisitos:
- #35912 - Exportação de fabricantes
- #24273 - Consulta de marcas
- US #25954

Ator:
- Administrador

Autor: Diogo Bruno Ferreira Martins de Aguiar
'''
from functional_tests.ativos.marcas.base import MarcasFunctionalTest

ALVO = "ESTUDO-MARCAS-01"
CONTROLE = "CONTROLE-01"


class ExportarFichaDeFabricanteTest(MarcasFunctionalTest):

    def setUp(self):
        super().setUp()
        # Existem os fabricantes fictícios 'ESTUDO-MARCAS-01' e 'CONTROLE-01'.
        # 'ESTUDO-MARCAS-01' tem dois equipamentos ativos vinculados e um
        # equipamento excluído; há ainda um equipamento de outra marca.
        self.alvo = self.criar_marca(ALVO)
        controle = self.criar_marca(CONTROLE)
        self.vincular_inversor(self.alvo["id"], "EQ-ATIVO-01")
        self.vincular_inversor(self.alvo["id"], "EQ-ATIVO-02")
        self.vincular_inversor(self.alvo["id"], "EQ-EXCLUIDO-03", situacao="Inativo")
        self.vincular_inversor(controle["id"], "EQ-OUTRA-MARCA-04")

    # 🟢 [FP] - FLUXO PRINCIPAL
    # ---------------------------------------------------------------
    def test_fp_exportar_ficha_do_fabricante_selecionado(self):
        # O administrador acessa a página de consulta de marcas e seleciona
        # 'ESTUDO-MARCAS-01'.
        self.abrir_marca(ALVO)

        # O administrador seleciona a opção de exportar a ficha em PDF. [A1]
        self.clicar("Exportar ficha (PDF)")

        # O sistema inicia o download e informa o resultado da obtenção do
        # arquivo.
        ficha = self.esperar_download(".pdf")

        # O administrador abre o PDF e verifica que ele identifica
        # 'ESTUDO-MARCAS-01', e não 'CONTROLE-01'. [RN1] [A2]
        # O administrador confere que a ficha lista os dois equipamentos ativos
        # vinculados, com série, tipo e situação, e que o equipamento excluído e
        # o de outra marca não aparecem. [RN2]
        self.assert_pdf_lista_em_ordem(
            ficha,
            ["Ficha do fabricante", ALVO, "Equipamentos ativos vinculados", "EQ-ATIVO-01",
             "EQ-ATIVO-02"],
            ausentes=[CONTROLE, "EQ-EXCLUIDO-03", "EQ-OUTRA-MARCA-04"],
        )
        tabela = ficha.read_bytes().split(b"Equipamentos ativos vinculados")[-1]
        self.assertEqual(tabela.count(b"(Inversor)"), 2)
        self.assertEqual(tabela.count(b"(Ativo)"), 2)

        # O administrador registra como pendente a conferência dos demais campos
        # da ficha. [RN3]

    # 🟠 [A1] - FABRICANTE INDISPONÍVEL
    # ---------------------------------------------------------------
    def test_a1_fabricante_indisponivel(self):
        # O fabricante selecionado deixou de estar disponível antes da
        # solicitação. O administrador seleciona a exportação da ficha.
        self.abrir_marca(ALVO)
        self.remover_marca_por_fora(self.alvo["id"])
        self.clicar("Exportar ficha (PDF)")

        # O sistema informa que o fabricante está indisponível e não entrega a
        # ficha de outro registro.
        self.esperar_texto("A marca solicitada não está mais disponível; nenhuma ficha foi gerada.")
        self.assertEqual(list(self.pasta_downloads.iterdir()), [])

    # 🟠 [A2] - FABRICANTE DIFERENTE NO PDF
    # ---------------------------------------------------------------
    # O administrador verifica que o PDF entregue identifica outro
    # fabricante. Ele registra o resultado como divergente, mesmo que o
    # arquivo exista. (Verificado no fluxo principal pela ausência de
    # 'CONTROLE-01'.)


# 🟣 [RN1] FICHA DO REGISTRO SELECIONADO
# ---------------------------------------------------------------

# A ficha individual é um PDF do fabricante selecionado. Um PDF coletivo
# não substitui a ficha.

# 🟣 [RN2] EQUIPAMENTOS ASSOCIADOS
# ---------------------------------------------------------------

# A ficha lista os equipamentos não excluídos vinculados ao fabricante
# (CAs da Feature #35912, a validar).

# 🟣 [RN3] CAMPOS DA FICHA
# ---------------------------------------------------------------

# Os campos completos da ficha ainda não estão definidos. Até a
# definição, a avaliação desses campos fica BLOQUEADA, mesmo com a
# identidade correta.


# Pendências de validação: docs/pendencias.md (UCS009).
# Especificação completa: docs/fluxos/UCS009_exportacao_2.md.
