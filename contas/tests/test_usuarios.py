"""Testes unitários do cadastro e da autenticação de usuários em JSON.

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
import shutil
import tempfile
from pathlib import Path

from django.test import SimpleTestCase, override_settings

from contas.usuarios import (
    UsuarioInvalido,
    autenticar,
    buscar_usuario,
    criar_usuario,
)


class UsuariosTest(SimpleTestCase):

    def setUp(self):
        pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, pasta, ignore_errors=True)
        configuracao = override_settings(
            BVAPP_DADOS_DIR=pasta,
            PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
        )
        configuracao.enable()
        self.addCleanup(configuracao.disable)
        self.pasta = pasta

    def test_criar_nao_grava_a_senha_em_texto(self):
        criar_usuario("admin", "Admin", "administrador", "segredo-1")
        conteudo = (self.pasta / "usuarios.json").read_text("utf-8")
        self.assertIn("admin", conteudo)
        self.assertNotIn("segredo-1", conteudo)

    def test_autenticar_com_senha_certa(self):
        criar_usuario("admin", "Admin", "administrador", "segredo-1")
        usuario = autenticar("admin", "segredo-1")
        self.assertEqual(usuario.login, "admin")
        self.assertEqual(usuario.perfil, "administrador")
        self.assertEqual(usuario.nome_perfil, "Administrador")

    def test_autenticar_recusa_senha_errada_e_login_inexistente(self):
        criar_usuario("admin", "Admin", "administrador", "segredo-1")
        self.assertIsNone(autenticar("admin", "outra"))
        self.assertIsNone(autenticar("ninguem", "segredo-1"))

    def test_login_repetido_e_recusado(self):
        criar_usuario("admin", "Admin", "administrador", "segredo-1")
        with self.assertRaises(UsuarioInvalido):
            criar_usuario("admin", "Outro", "gerente", "x")

    def test_perfil_desconhecido_e_recusado(self):
        with self.assertRaises(UsuarioInvalido):
            criar_usuario("x", "X", "superusuario", "x")

    def test_usuario_sabe_o_que_pode(self):
        criar_usuario("leitor", "Leitor", "perfil_l", "x")
        usuario = buscar_usuario("leitor")
        self.assertTrue(usuario.pode("marcas.visualizar"))
        self.assertFalse(usuario.pode("marcas.editar"))

    def test_buscar_inexistente(self):
        self.assertIsNone(buscar_usuario("ninguem"))
