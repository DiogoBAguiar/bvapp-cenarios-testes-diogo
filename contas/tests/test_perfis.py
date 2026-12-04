"""Testes unitários da matriz de perfis e permissões.

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from django.test import SimpleTestCase

from contas.perfis import PERFIS, nome_do_perfil, tem_permissao

TODAS = [
    f"{grupo}.{acao}"
    for grupo in ("inversores", "marcas")
    for acao in ("listar", "visualizar", "criar", "editar", "excluir")
]


class PerfisTest(SimpleTestCase):

    def test_administrador_tem_todas_as_permissoes(self):
        for permissao in TODAS:
            self.assertTrue(tem_permissao("administrador", permissao), permissao)

    def test_gerente_exclui_inversor_mas_nao_marca(self):
        # CA #24473: inversor só por Administrador ou Gerente.
        # CA #24595: marca só por administradores.
        self.assertTrue(tem_permissao("gerente", "inversores.excluir"))
        self.assertFalse(tem_permissao("gerente", "marcas.excluir"))

    def test_perfil_b_nao_consulta_a_listagem(self):
        self.assertFalse(tem_permissao("perfil_b", "inversores.listar"))
        self.assertFalse(tem_permissao("perfil_b", "marcas.listar"))

    def test_perfil_c_lista_mas_nao_visualiza(self):
        self.assertTrue(tem_permissao("perfil_c", "inversores.listar"))
        self.assertFalse(tem_permissao("perfil_c", "inversores.visualizar"))
        self.assertTrue(tem_permissao("perfil_c", "marcas.listar"))
        self.assertFalse(tem_permissao("perfil_c", "marcas.visualizar"))

    def test_perfil_l_consulta_mas_nao_altera(self):
        for grupo in ("inversores", "marcas"):
            self.assertTrue(tem_permissao("perfil_l", f"{grupo}.listar"))
            self.assertTrue(tem_permissao("perfil_l", f"{grupo}.visualizar"))
            self.assertFalse(tem_permissao("perfil_l", f"{grupo}.editar"))
            self.assertFalse(tem_permissao("perfil_l", f"{grupo}.excluir"))

    def test_perfil_e_edita_marca_mas_nao_exclui(self):
        self.assertTrue(tem_permissao("perfil_e", "marcas.editar"))
        self.assertFalse(tem_permissao("perfil_e", "marcas.excluir"))

    def test_perfil_desconhecido_nao_tem_permissao(self):
        self.assertFalse(tem_permissao("inexistente", "marcas.listar"))
        self.assertFalse(tem_permissao(None, "marcas.listar"))

    def test_nome_do_perfil(self):
        self.assertEqual(nome_do_perfil("administrador"), "Administrador")
        self.assertEqual(nome_do_perfil("perfil_l"), "Perfil L")

    def test_todos_os_perfis_tem_nome(self):
        for codigo, perfil in PERFIS.items():
            self.assertTrue(perfil["nome"], codigo)
