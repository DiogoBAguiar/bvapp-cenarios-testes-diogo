"""Testes unitários das regras de negócio de marcas (UCS002 e UCS004).

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from ativos import repositorios
from ativos.servicos import marcas
from ativos.tests.base import TesteComDadosTemporarios, dados_marca
from contas.usuarios import Usuario

ADMIN = Usuario("admin", "Administrador Estudo", "administrador")


class CriarMarcaTest(TesteComDadosTemporarios):

    def test_cria_e_grava_no_arquivo(self):
        criada = marcas.criar_marca(dados_marca(), ADMIN)
        self.assertEqual(repositorios.marcas().obter(criada["id"])["nome"], "Marca Estudo A")

    def test_nome_repetido_e_recusado_sem_diferenciar_maiusculas(self):
        marcas.criar_marca(dados_marca(), ADMIN)
        with self.assertRaises(marcas.DadosInvalidos) as erro:
            marcas.criar_marca(dados_marca(nome="marca estudo a"), ADMIN)
        self.assertEqual(erro.exception.erros, {"nome": ["Já existe uma marca com este nome."]})
        self.assertEqual(len(repositorios.marcas().listar()), 1)

    def test_inclusao_vai_para_a_auditoria(self):
        criada = marcas.criar_marca(dados_marca(), ADMIN)
        registro = repositorios.auditoria().listar()[-1]
        self.assertEqual(registro["acao"], "Inclusão")
        self.assertEqual(registro["entidade"], "Marca")
        self.assertEqual(registro["id_registro"], criada["id"])
        self.assertEqual(registro["usuario"], "admin")


class BuscarMarcasTest(TesteComDadosTemporarios):

    def test_busca_por_parte_do_nome_em_ordem_alfabetica(self):
        for nome in ("Zeta Solar", "Alfa Solar", "Beta Energia"):
            marcas.criar_marca(dados_marca(nome=nome), ADMIN)
        self.assertEqual([m["nome"] for m in marcas.buscar_marcas("solar")],
                         ["Alfa Solar", "Zeta Solar"])

    def test_busca_vazia_traz_todas(self):
        marcas.criar_marca(dados_marca(nome="A"), ADMIN)
        marcas.criar_marca(dados_marca(nome="B"), ADMIN)
        self.assertEqual(len(marcas.buscar_marcas("")), 2)


class AtualizarMarcaTest(TesteComDadosTemporarios):

    def test_atualiza_e_audita_antes_e_depois(self):
        criada = marcas.criar_marca(dados_marca(), ADMIN)
        marcas.atualizar_marca(criada["id"], dados_marca(nome="Marca Estudo A Revisada"), ADMIN)
        self.assertEqual(marcas.obter_marca(criada["id"])["nome"], "Marca Estudo A Revisada")
        registro = repositorios.auditoria().listar()[-1]
        self.assertEqual(registro["acao"], "Alteração")
        self.assertEqual(registro["alteracoes"],
                         {"nome": ["Marca Estudo A", "Marca Estudo A Revisada"]})

    def test_manter_o_proprio_nome_nao_e_duplicidade(self):
        criada = marcas.criar_marca(dados_marca(), ADMIN)
        marcas.atualizar_marca(criada["id"], dados_marca(email_suporte="novo@example.invalid"), ADMIN)
        self.assertEqual(marcas.obter_marca(criada["id"])["email_suporte"], "novo@example.invalid")

    def test_renomear_para_nome_de_outra_marca_e_recusado(self):
        marcas.criar_marca(dados_marca(nome="Outra"), ADMIN)
        criada = marcas.criar_marca(dados_marca(), ADMIN)
        with self.assertRaises(marcas.DadosInvalidos):
            marcas.atualizar_marca(criada["id"], dados_marca(nome="Outra"), ADMIN)

    def test_marca_inexistente(self):
        with self.assertRaises(marcas.MarcaNaoEncontrada):
            marcas.obter_marca(999)


class ExcluirMarcaTest(TesteComDadosTemporarios):

    def test_sem_vinculo_remove_do_arquivo(self):
        criada = marcas.criar_marca(dados_marca(), ADMIN)
        self.assertEqual(marcas.excluir_marca(criada["id"], ADMIN), "removida")
        self.assertIsNone(repositorios.marcas().obter(criada["id"]))

    def test_com_vinculo_inativa_e_preserva_a_referencia(self):
        criada = marcas.criar_marca(dados_marca(), ADMIN)
        repositorios.inversores().adicionar({"numero_serie": "X", "marca_id": criada["id"]})
        self.assertTrue(marcas.possui_vinculos(criada["id"]))
        self.assertEqual(marcas.excluir_marca(criada["id"], ADMIN), "inativada")
        self.assertEqual(marcas.obter_marca(criada["id"])["situacao"], "Inativo")
        self.assertEqual(repositorios.inversores().listar()[0]["marca_id"], criada["id"])

    def test_exclusao_vai_para_a_auditoria(self):
        criada = marcas.criar_marca(dados_marca(), ADMIN)
        marcas.excluir_marca(criada["id"], ADMIN)
        self.assertEqual(repositorios.auditoria().listar()[-1]["acao"], "Exclusão")


class EquipamentosVinculadosTest(TesteComDadosTemporarios):

    def test_lista_os_equipamentos_da_marca_por_serie(self):
        marca = marcas.criar_marca(dados_marca(), ADMIN)
        outra = marcas.criar_marca(dados_marca(nome="Outra"), ADMIN)
        inversores = repositorios.inversores()
        inversores.adicionar({"numero_serie": "B-2", "marca_id": marca["id"], "situacao": "Ativo"})
        inversores.adicionar({"numero_serie": "A-1", "marca_id": marca["id"], "situacao": "Inativo"})
        inversores.adicionar({"numero_serie": "C-3", "marca_id": outra["id"], "situacao": "Ativo"})
        self.assertEqual([i["numero_serie"] for i in marcas.equipamentos_vinculados(marca["id"])],
                         ["A-1", "B-2"])

    def test_somente_ativos(self):
        marca = marcas.criar_marca(dados_marca(), ADMIN)
        inversores = repositorios.inversores()
        inversores.adicionar({"numero_serie": "A-1", "marca_id": marca["id"], "situacao": "Ativo"})
        inversores.adicionar({"numero_serie": "B-2", "marca_id": marca["id"], "situacao": "Inativo"})
        self.assertEqual([i["numero_serie"] for i in
                          marcas.equipamentos_vinculados(marca["id"], somente_ativos=True)], ["A-1"])


class ConsultaEExportacaoDeMarcasTest(TesteComDadosTemporarios):

    def setUp(self):
        super().setUp()
        for nome in ("Beta", "alfa", "Gama"):
            marcas.criar_marca(dados_marca(nome=nome, site_oficial=f"https://{nome}.invalid"), ADMIN)

    def test_ordem_por_nome_crescente_e_decrescente(self):
        self.assertEqual([m["nome"] for m in marcas.buscar_marcas("", "nome")], ["alfa", "Beta", "Gama"])
        self.assertEqual([m["nome"] for m in marcas.buscar_marcas("", "-nome")], ["Gama", "Beta", "alfa"])

    def test_tabela_de_exportacao(self):
        colunas, linhas = marcas.tabela_de_exportacao(marcas.buscar_marcas("beta"))
        self.assertEqual(colunas, ["Nome", "Site Oficial", "E-mail de Suporte", "Telefone de Suporte"])
        self.assertEqual(linhas, [["Beta", "https://Beta.invalid", "suporte@example.invalid", ""]])


class FichaDaMarcaTest(TesteComDadosTemporarios):

    def test_campos_e_somente_equipamentos_ativos(self):
        marca = marcas.criar_marca(dados_marca(site_oficial=""), ADMIN)
        repositorios.inversores().adicionar({"numero_serie": "B", "marca_id": marca["id"], "situacao": "Ativo"})
        repositorios.inversores().adicionar({"numero_serie": "A", "marca_id": marca["id"], "situacao": "Inativo"})
        titulo_ficha, campos, (titulo, colunas, linhas) = marcas.ficha(marca["id"])
        self.assertEqual(titulo_ficha, "Ficha do fabricante Marca Estudo A")
        self.assertEqual(dict(campos)["Nome"], "Marca Estudo A")
        self.assertEqual(dict(campos)["Site oficial"], "Não informado")
        self.assertEqual(titulo, "Equipamentos ativos vinculados")
        self.assertEqual(colunas, ["Série", "Tipo", "Situação"])
        self.assertEqual(linhas, [["B", "Inversor", "Ativo"]])
