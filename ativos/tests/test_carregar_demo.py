"""Testes unitários do comando que prepara a demonstração.

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from io import StringIO

from django.core.management import call_command
from django.test import override_settings

from ativos import repositorios
from ativos.tests.base import TesteComDadosTemporarios
from contas.usuarios import autenticar
from nucleo.repositorio_json import RepositorioJSON


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class CarregarDemoTest(TesteComDadosTemporarios):

    def carregar(self):
        call_command("carregar_demo", stdout=StringIO())

    def test_cria_um_usuario_por_perfil_com_a_senha_de_demonstracao(self):
        self.carregar()
        for login, perfil in (("admin", "administrador"), ("gerente", "gerente"),
                              ("perfil_b", "perfil_b"), ("perfil_c", "perfil_c"),
                              ("perfil_l", "perfil_l"), ("perfil_e", "perfil_e")):
            usuario = autenticar(login, "bvapp-demo")
            self.assertIsNotNone(usuario, login)
            self.assertEqual(usuario.perfil, perfil)

    def test_cria_a_massa_dos_cenarios(self):
        self.carregar()
        series = {i["numero_serie"] for i in repositorios.inversores().listar()}
        self.assertIn("ESTUDO-INVERSORES-01", series)
        self.assertIn("ESTUDO-INVERSORES-23", series)
        self.assertIn("CONTROLE-01", series)
        nomes = {m["nome"] for m in repositorios.marcas().listar()}
        self.assertIn("Marca Estudo A", nomes)
        self.assertIn("ESTUDO-MARCAS-23", nomes)

    def test_rodar_de_novo_nao_duplica(self):
        self.carregar()
        self.carregar()
        logins = [u["login"] for u in RepositorioJSON("usuarios.json").listar()]
        self.assertEqual(logins.count("admin"), 1)
        series = [i["numero_serie"] for i in repositorios.inversores().listar()]
        self.assertEqual(len(series), len(set(series)))
