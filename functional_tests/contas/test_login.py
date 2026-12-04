'''
Pré-requisito de todos os cenários - Entrar e sair do sistema

Objetivo: Garantir que somente usuários cadastrados acessem o módulo de
Ativos e que cada usuário seja identificado pelo seu perfil.

Autor: Diogo Bruno Ferreira Martins de Aguiar

Ator:
- Administrador
'''
from functional_tests.base import FunctionalTest


class LoginTest(FunctionalTest):

    def setUp(self):
        super().setUp()
        self.criar_usuario("admin", "Administrador Estudo", "administrador")

    def test_administrador_entra_e_sai(self):
        # O administrador abre o sistema sem ter entrado. O sistema leva
        # para a página de entrada.
        self.abrir("/")
        self.esperar_texto("Entrar no BVapp")

        # Ele informa uma senha errada. O sistema recusa a entrada.
        self.preencher("login", "admin")
        self.preencher("senha", "errada")
        self.clicar("Entrar")
        self.esperar_texto("Usuário ou senha inválidos.")

        # Ele informa a senha certa. O sistema mostra o nome, o perfil e
        # o menu do módulo de Ativos.
        self.preencher("login", "admin")
        self.preencher("senha", self.SENHA_TESTE)
        self.clicar("Entrar")
        pagina = self.esperar_texto("Administrador Estudo")
        self.assertIn("Administrador", pagina)
        self.assertIn("Marcas", pagina)
        self.assertIn("Inversores", pagina)

        # Ele sai. O sistema volta para a página de entrada e não abre
        # mais o módulo sem nova entrada.
        self.clicar("Sair")
        self.esperar_texto("Entrar no BVapp")
        self.abrir("/")
        self.esperar_texto("Entrar no BVapp")
