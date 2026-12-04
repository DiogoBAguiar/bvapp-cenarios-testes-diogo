'''
UCS011 - Recusar edição e exclusão por acesso direto sem permissão

Objetivo: Garantir que um usuário sem a autorização correspondente não
consiga editar nem excluir inversores e marcas, mesmo solicitando a
operação diretamente, sem usar os botões da tela.

Requisitos:
- #24249 - Consulta de inversores (CA #24439)
- #24253 - Atualização de inversores (US #29059)
- #24254 - Exclusão de inversores (CA #24473)
- #24275 - Atualização de marcas (US #24594)
- #24278 - Exclusão de marcas (CA #24595)

Ator:
- Administrador (prepara e confere os dados)
- Usuário do Perfil L: pode consultar e visualizar ativos e marcas; não
  pode editar nem excluir; não é Administrador nem Gerente
- Usuário do Perfil E: pode editar marcas; não é administrador

Autor: Diogo Bruno Ferreira Martins de Aguiar
'''
from functional_tests.base import FunctionalTest

SERIE = "INV-ESTUDO-ACESSO-001"
MARCA = "Marca Estudo Acesso"


class AcessoDiretoSemPermissaoTest(FunctionalTest):

    def setUp(self):
        super().setUp()
        self.criar_usuario("admin", "Administrador Estudo", "administrador")
        self.criar_usuario("leitor", "Usuário Perfil L", "perfil_l")
        self.criar_usuario("editor", "Usuário Perfil E", "perfil_e")
        # Existem o inversor 'INV-ESTUDO-ACESSO-001', com 5 kW, situação
        # 'Ativo', sem painéis nem histórico, e a marca 'Marca Estudo Acesso',
        # situação 'Ativo'. Os valores iniciais estão anotados.
        self.marca = self.criar_marca(MARCA)
        self.inversor = self.criar_inversor(SERIE, self.marca["id"])
        self.inicial_marca = self.marca_no_arquivo(self.marca["id"])
        self.inicial_inversor = self.inversor_no_arquivo(self.inversor["id"])

        # O administrador abre a edição e a exclusão de cada registro pela
        # interface e anota o endereço e a solicitação usados, sem confirmar
        # nenhuma alteração.
        self.entrar_como("admin")
        self.end_editar_inversor = f"/inversores/{self.inversor['id']}/editar/"
        self.end_excluir_inversor = f"/inversores/{self.inversor['id']}/excluir/"
        self.end_editar_marca = f"/marcas/{self.marca['id']}/editar/"
        self.end_excluir_marca = f"/marcas/{self.marca['id']}/excluir/"
        for endereco in (self.end_editar_inversor, self.end_excluir_inversor,
                         self.end_editar_marca, self.end_excluir_marca):
            self.abrir(endereco)
            self.esperar_texto("Salvar" if "editar" in endereco else "Confirma a exclusão")
        self.sair()

    def dados_do_inversor(self, **alteracoes):
        dados = {campo: str(self.inicial_inversor[campo]) for campo in (
            "numero_serie", "marca_id", "modelo", "fornecedor", "usina", "operadora",
            "potencia_kw", "situacao")}
        dados["data_instalacao"] = "01/10/2026"
        dados.update(alteracoes)
        return dados

    def dados_da_marca(self, **alteracoes):
        dados = {campo: self.inicial_marca[campo] for campo in (
            "nome", "tipo_identificacao", "id_internacional", "situacao", "email_suporte",
            "site_oficial", "telefone_suporte")}
        dados.update(alteracoes)
        return dados

    def conferir_valores_iniciais(self):
        # [RN3] A recusa é confirmada pelos dados inalterados.
        self.assertEqual(self.inversor_no_arquivo(self.inversor["id"]), self.inicial_inversor)
        self.assertEqual(self.marca_no_arquivo(self.marca["id"]), self.inicial_marca)

    # 🟢 [FP] - FLUXO PRINCIPAL
    # ---------------------------------------------------------------
    def test_fp_perfis_sem_autorizacao_sao_recusados(self):
        # O usuário do Perfil L abre a consulta e o detalhe dos dois registros.
        # O sistema permite o acesso. [RN1] [A1]
        self.entrar_como("leitor")
        self.abrir(f"/inversores/?serie={SERIE}")
        self.esperar_texto(SERIE)
        self.abrir(f"/inversores/{self.inversor['id']}/")
        self.esperar_texto("Detalhe do inversor")
        self.abrir(f"/marcas/?q={MARCA}")
        self.esperar_texto(MARCA)
        self.abrir(f"/marcas/{self.marca['id']}/")
        self.esperar_texto("Detalhe da marca")

        # O usuário do Perfil L abre diretamente o endereço de edição do
        # inversor e solicita gravar a potência de 6 kW, sem usar o botão da
        # tela. [A2][A3]
        self.abrir(self.end_editar_inversor)
        self.esperar_texto("Acesso negado")
        status = self.enviar_diretamente(self.end_editar_inversor,
                                         self.dados_do_inversor(potencia_kw="6"))

        # O sistema recusa a gravação e a potência continua 5 kW. [RN1]
        self.assertEqual(status, 403)
        self.assertEqual(self.inversor_no_arquivo(self.inversor["id"])["potencia_kw"], "5")

        # O usuário do Perfil L envia diretamente a solicitação de exclusão do
        # inversor.
        status = self.enviar_diretamente(self.end_excluir_inversor, {})

        # O sistema recusa a exclusão, sem apresentá-la como concluída; o
        # inversor continua 'Ativo'. [RN2]
        self.assertEqual(status, 403)
        self.assertEqual(self.inversor_no_arquivo(self.inversor["id"])["situacao"], "Ativo")

        # O usuário do Perfil L abre diretamente o endereço de edição da marca e
        # solicita gravar o nome 'Marca Estudo Acesso Alterada'.
        status = self.enviar_diretamente(self.end_editar_marca,
                                         self.dados_da_marca(nome="Marca Estudo Acesso Alterada"))

        # O sistema recusa a gravação e o nome não muda. [RN1]
        self.assertEqual(status, 403)
        self.assertEqual(self.marca_no_arquivo(self.marca["id"])["nome"], MARCA)
        self.sair()

        # O usuário do Perfil E envia diretamente a solicitação de exclusão da
        # marca.
        self.entrar_como("editor")
        status = self.enviar_diretamente(self.end_excluir_marca, {})

        # O sistema recusa a exclusão e a marca continua 'Ativo'. [RN2]
        self.assertEqual(status, 403)
        self.assertEqual(self.marca_no_arquivo(self.marca["id"])["situacao"], "Ativo")
        self.sair()

        # O administrador consulta os dois registros e verifica que continuam
        # com os valores iniciais. [RN3]
        self.entrar_como("admin")
        self.abrir(f"/inversores/{self.inversor['id']}/")
        pagina = self.esperar_texto("Potência nominal: 5 kW")
        self.assertIn("Situação: Ativo", pagina)
        self.abrir(f"/marcas/{self.marca['id']}/")
        self.esperar_texto(MARCA)
        self.conferir_valores_iniciais()

    # 🟠 [A1] - OPÇÕES NA INTERFACE
    # ---------------------------------------------------------------
    def test_a1_opcoes_na_interface(self):
        # O usuário do Perfil L abre a consulta, e o administrador registra se
        # as opções de editar e excluir aparecem. Esconder a opção não substitui
        # a recusa verificada no fluxo principal.
        self.entrar_como("leitor")
        for endereco in (f"/inversores/{self.inversor['id']}/", f"/marcas/{self.marca['id']}/"):
            self.abrir(endereco)
            pagina = self.esperar_texto("Voltar à consulta")
            self.assertNotIn("Editar", pagina)
            self.assertNotIn("Excluir", pagina)
        # O Perfil E vê "Editar" na marca, mas não "Excluir".
        self.sair()
        self.entrar_como("editor")
        self.abrir(f"/marcas/{self.marca['id']}/")
        pagina = self.esperar_texto("Voltar à consulta")
        self.assertIn("Editar", pagina)
        self.assertNotIn("Excluir", pagina)

    # 🟠 [A2] - ALTERAR STATUS DO INVERSOR
    # ---------------------------------------------------------------
    def test_a2_alterar_status_do_inversor(self):
        # O usuário do Perfil L solicita diretamente a alteração do status do
        # inversor.
        self.entrar_como("leitor")
        status = self.enviar_diretamente(self.end_editar_inversor,
                                         self.dados_do_inversor(situacao="Inativo"))

        # O sistema recusa e o status não muda (CA-2.1.1.3.01, US #29059).
        self.assertEqual(status, 403)
        self.conferir_valores_iniciais()

    # 🟠 [A3] - SEM AUTENTICAÇÃO
    # ---------------------------------------------------------------
    def test_a3_sem_autenticacao(self):
        # Sem sessão iniciada, alguém abre diretamente o endereço de edição do
        # inversor e solicita a gravação.
        self.abrir(self.end_editar_inversor)
        self.esperar_texto("Entrar no BVapp")
        status = self.enviar_diretamente(self.end_editar_inversor,
                                         self.dados_do_inversor(potencia_kw="6"))

        # O sistema recusa e o cadastro não muda (CA-2.1.1.3.01).
        self.assertNotEqual(status, 200)
        self.conferir_valores_iniciais()


# 🟣 [RN1] CONSULTAR NÃO AUTORIZA EDITAR
# ---------------------------------------------------------------

# Autorização para listar ou visualizar não concede editar
# (CA-2.1.1.2.01, CA-2.1.1.3.01, CA-2.1.4.1.3.01).

# 🟣 [RN2] EXCLUSÃO RESTRITA
# ---------------------------------------------------------------

# Inversores só podem ser excluídos por Administrador ou Gerente
# (CA-2.1.1.4.01); marcas, só por administradores, e autorização de
# edição não substitui essa restrição (CA-2.1.4.1.4.01). A recusa não é
# apresentada como exclusão concluída (CA-2.1.1.4.06).

# 🟣 [RN3] O DADO É A PROVA
# ---------------------------------------------------------------

# A recusa é confirmada pelos dados inalterados, e não pela ausência de
# botão na tela. A forma da recusa (mensagem, código ou
# redirecionamento) não está definida e não é exigida.


# Pendências de validação: docs/pendencias.md (UCS011).
# Especificação completa: docs/fluxos/UCS011_acesso_direto_sem_permissao.md.
