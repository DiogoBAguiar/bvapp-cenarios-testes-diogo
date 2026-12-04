"""Testes unitários do decorador de autorização e do filtro ``pode``.

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from django.http import HttpResponse
from django.template import Context, Template
from django.test import RequestFactory, SimpleTestCase

from contas.permissoes import requer_permissao
from contas.usuarios import Usuario

LEITOR = Usuario("leitor", "Leitor", "perfil_l")
ADMIN = Usuario("admin", "Admin", "administrador")


class RequerPermissaoTest(SimpleTestCase):

    def setUp(self):
        self.executou = False

        @requer_permissao("marcas.editar")
        def view(request):
            self.executou = True
            return HttpResponse("ok")

        self.view = view

    def requisicao(self, usuario, metodo="post"):
        request = getattr(RequestFactory(), metodo)("/marcas/1/editar/")
        request.usuario = usuario
        return request

    def test_sem_sessao_redireciona_para_entrada_sem_executar(self):
        resposta = self.view(self.requisicao(None))
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/entrar/?proximo=", resposta["Location"])
        self.assertFalse(self.executou)

    def test_sem_permissao_responde_403_sem_executar(self):
        resposta = self.view(self.requisicao(LEITOR))
        self.assertEqual(resposta.status_code, 403)
        self.assertFalse(self.executou)

    def test_com_permissao_executa(self):
        self.assertEqual(self.view(self.requisicao(ADMIN)).status_code, 200)
        self.assertTrue(self.executou)


class FiltroPodeTest(SimpleTestCase):

    def renderizar(self, usuario):
        modelo = Template('{% load permissoes %}{% if usuario|pode:"marcas.editar" %}sim{% else %}nao{% endif %}')
        return modelo.render(Context({"usuario": usuario}))

    def test_usuario_com_e_sem_permissao(self):
        self.assertEqual(self.renderizar(ADMIN), "sim")
        self.assertEqual(self.renderizar(LEITOR), "nao")

    def test_sem_usuario(self):
        self.assertEqual(self.renderizar(None), "nao")
