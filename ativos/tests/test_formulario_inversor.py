"""Testes unitários do formulário de inversor ([RN1] e [RN2] do UCS001).

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from datetime import date
from decimal import Decimal

from ativos.formularios import InversorForm
from ativos.servicos import marcas
from ativos.tests.base import TesteComDadosTemporarios, dados_marca


class InversorFormTest(TesteComDadosTemporarios):

    def setUp(self):
        super().setUp()
        self.marca = marcas.criar_marca(dados_marca(), None)

    def dados(self, **campos):
        dados = {
            "numero_serie": "INV-ESTUDO-001",
            "marca_id": str(self.marca["id"]),
            "modelo": "Modelo Estudo A",
            "fornecedor": "Fornecedor Estudo A",
            "usina": "Usina Estudo A",
            "operadora": "Operadora Estudo A",
            "potencia_kw": "5",
            "data_instalacao": "01/10/2026",
            "situacao": "Ativo",
        }
        dados.update(campos)
        return dados

    def test_dados_validos_e_conversoes(self):
        form = InversorForm(data=self.dados())
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["marca_id"], self.marca["id"])
        self.assertEqual(form.cleaned_data["potencia_kw"], Decimal("5"))
        self.assertEqual(form.cleaned_data["data_instalacao"], date(2026, 10, 1))

    def test_obrigatorios(self):
        for campo in ("numero_serie", "marca_id", "modelo", "fornecedor", "usina",
                      "operadora", "potencia_kw", "data_instalacao", "situacao"):
            form = InversorForm(data=self.dados(**{campo: ""}))
            self.assertFalse(form.is_valid(), campo)

    def test_garantias_sao_opcionais_enquanto_pendentes(self):
        self.assertTrue(InversorForm(data=self.dados()).is_valid())

    def test_potencia_deve_ser_positiva(self):
        self.assertFalse(InversorForm(data=self.dados(potencia_kw="0")).is_valid())
        self.assertFalse(InversorForm(data=self.dados(potencia_kw="abc")).is_valid())

    def test_marca_inativa_nao_aparece_no_cadastro(self):
        inativa = marcas.criar_marca(dados_marca(nome="Inativa", situacao="Inativo"), None)
        opcoes = [valor for valor, _ in InversorForm().fields["marca_id"].choices]
        self.assertIn(self.marca["id"], opcoes)
        self.assertNotIn(inativa["id"], opcoes)

    def test_na_edicao_a_serie_e_somente_leitura_e_ignorada(self):
        form = InversorForm(data=self.dados(numero_serie="OUTRA"), edicao=True,
                            initial={"numero_serie": "INV-ESTUDO-001"})
        self.assertTrue(form.fields["numero_serie"].disabled)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["numero_serie"], "INV-ESTUDO-001")


class HistoricoFormTest(TesteComDadosTemporarios):

    def test_valido(self):
        from ativos.formularios import HistoricoForm

        form = HistoricoForm(data={"historico_data": "15/10/2026", "historico_tipo": "Manutenção",
                                   "historico_descricao": "Troca de ventoinha"})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.como_registro(),
                         {"data": "2026-10-15", "tipo": "Manutenção", "descricao": "Troca de ventoinha"})

    def test_tipo_somente_geracao_ou_manutencao(self):
        from ativos.formularios import HistoricoForm

        form = HistoricoForm(data={"historico_data": "15/10/2026", "historico_tipo": "Outro",
                                   "historico_descricao": "x"})
        self.assertFalse(form.is_valid())

    def test_campos_obrigatorios(self):
        from ativos.formularios import HistoricoForm

        self.assertFalse(HistoricoForm(data={"historico_data": "15/10/2026"}).is_valid())
