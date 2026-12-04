"""Testes unitários do formulário de marca ([RN1] e [RN3] do UCS002).

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from django.test import SimpleTestCase

from ativos.formularios import MarcaForm
from ativos.tests.base import dados_marca


class MarcaFormTest(SimpleTestCase):

    def test_dados_completos_sao_validos(self):
        self.assertTrue(MarcaForm(data=dados_marca()).is_valid())

    def test_site_e_telefone_sao_opcionais(self):
        form = MarcaForm(data=dados_marca(site_oficial="", telefone_suporte=""))
        self.assertTrue(form.is_valid(), form.errors)

    def test_campos_obrigatorios(self):
        for campo in ("nome", "tipo_identificacao", "id_internacional", "situacao"):
            form = MarcaForm(data=dados_marca(**{campo: ""}))
            self.assertFalse(form.is_valid(), campo)
            self.assertIn(campo, form.errors)

    def test_situacao_aceita_somente_ativo_ou_inativo(self):
        self.assertTrue(MarcaForm(data=dados_marca(situacao="Inativo")).is_valid())
        self.assertFalse(MarcaForm(data=dados_marca(situacao="Suspenso")).is_valid())

    def test_email_de_suporte_invalido(self):
        form = MarcaForm(data=dados_marca(email_suporte="sem-arroba"))
        self.assertFalse(form.is_valid())
        self.assertEqual(form.errors["email_suporte"], ["Informe um e-mail de suporte válido."])

    def test_espacos_nas_pontas_sao_removidos(self):
        form = MarcaForm(data=dados_marca(nome="  Marca Estudo A  "))
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["nome"], "Marca Estudo A")
