"""Testes unitários das regras de negócio de inversores (UCS001 e UCS003).

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from ativos import repositorios
from ativos.servicos import inversores, marcas
from ativos.tests.base import TesteComDadosTemporarios, dados_inversor, dados_marca
from contas.usuarios import Usuario

ADMIN = Usuario("admin", "Administrador Estudo", "administrador")


class InversorTestBase(TesteComDadosTemporarios):

    def setUp(self):
        super().setUp()
        self.marca = marcas.criar_marca(dados_marca(), ADMIN)

    def criar(self, **campos):
        return inversores.criar_inversor(dados_inversor(self.marca["id"], **campos), ADMIN)


class CriarInversorTest(InversorTestBase):

    def test_cria_com_listas_vazias_de_paineis_e_historico(self):
        criado = self.criar()
        gravado = repositorios.inversores().obter(criado["id"])
        self.assertEqual(gravado["numero_serie"], "INV-ESTUDO-001")
        self.assertEqual(gravado["paineis"], [])
        self.assertEqual(gravado["historico"], [])

    def test_serie_repetida_e_recusada_ignorando_maiusculas_e_espacos(self):
        self.criar()
        with self.assertRaises(inversores.DadosInvalidos) as erro:
            self.criar(numero_serie=" inv-estudo-001 ")
        self.assertEqual(erro.exception.erros,
                         {"numero_serie": ["Já existe um inversor com este número de série."]})
        self.assertEqual(len(repositorios.inversores().listar()), 1)

    def test_potencia_e_data_sao_gravadas_como_texto(self):
        from datetime import date
        from decimal import Decimal

        criado = self.criar(potencia_kw=Decimal("5.50"), data_instalacao=date(2026, 10, 1))
        self.assertEqual(criado["potencia_kw"], "5.5")
        self.assertEqual(criado["data_instalacao"], "2026-10-01")

    def test_inclusao_vai_para_a_auditoria(self):
        self.criar()
        self.assertEqual(repositorios.auditoria().listar()[-1]["entidade"], "Inversor")


class BuscarInversoresTest(InversorTestBase):

    def test_busca_por_parte_da_serie_com_nome_da_marca(self):
        self.criar(numero_serie="INV-A")
        self.criar(numero_serie="INV-B")
        self.criar(numero_serie="OUTRO")
        encontrados = inversores.buscar_inversores({"serie": "inv-"})
        self.assertEqual([i["numero_serie"] for i in encontrados], ["INV-A", "INV-B"])
        self.assertEqual(encontrados[0]["marca_nome"], "Marca Estudo A")


class AtualizarInversorTest(InversorTestBase):

    def test_atualiza_potencia_e_nao_muda_a_serie(self):
        criado = self.criar()
        inversores.atualizar_inversor(
            criado["id"], dados_inversor(self.marca["id"], numero_serie="OUTRA", potencia_kw="6"), ADMIN
        )
        gravado = inversores.obter_inversor(criado["id"])
        self.assertEqual(gravado["potencia_kw"], "6")
        self.assertEqual(gravado["numero_serie"], "INV-ESTUDO-001")

    def test_atualizacao_preserva_paineis_e_historico(self):
        criado = self.criar()
        repositorios.inversores().atualizar(criado["id"], {"historico": [{"tipo": "Geração"}]})
        inversores.atualizar_inversor(criado["id"], dados_inversor(self.marca["id"], potencia_kw="6"), ADMIN)
        self.assertEqual(inversores.obter_inversor(criado["id"])["historico"], [{"tipo": "Geração"}])

    def test_inexistente(self):
        with self.assertRaises(inversores.InversorNaoEncontrado):
            inversores.obter_inversor(404)


class ExcluirInversorTest(InversorTestBase):

    def test_sem_paineis_e_sem_historico_remove_do_arquivo(self):
        criado = self.criar()
        self.assertEqual(inversores.excluir_inversor(criado["id"], ADMIN), "removido")
        self.assertIsNone(repositorios.inversores().obter(criado["id"]))

    def test_com_historico_inativa_e_preserva(self):
        criado = self.criar()
        historico = [{"data": "2026-10-15", "tipo": "Manutenção", "descricao": "x"}]
        repositorios.inversores().atualizar(criado["id"], {"historico": historico})
        self.assertEqual(inversores.excluir_inversor(criado["id"], ADMIN), "inativado")
        gravado = inversores.obter_inversor(criado["id"])
        self.assertEqual(gravado["situacao"], "Inativo")
        self.assertEqual(gravado["historico"], historico)

    def test_com_painel_vinculado_e_recusado_mesmo_com_historico(self):
        criado = self.criar()
        repositorios.inversores().atualizar(
            criado["id"], {"paineis": ["P-1"], "historico": [{"tipo": "Geração"}]}
        )
        with self.assertRaises(inversores.ExclusaoNaoPermitida):
            inversores.excluir_inversor(criado["id"], ADMIN)
        self.assertEqual(inversores.obter_inversor(criado["id"])["situacao"], "Ativo")

    def test_motivo_do_impedimento(self):
        criado = self.criar()
        self.assertIsNone(inversores.impedimento_de_exclusao(inversores.obter_inversor(criado["id"])))
        repositorios.inversores().atualizar(criado["id"], {"paineis": ["P-1"]})
        self.assertIn("painéis vinculados",
                      inversores.impedimento_de_exclusao(inversores.obter_inversor(criado["id"])))


class RegistrarHistoricoTest(InversorTestBase):

    def test_acrescenta_ao_historico_e_audita(self):
        criado = self.criar()
        item = {"data": "2026-10-15", "tipo": "Manutenção", "descricao": "Troca de ventoinha"}
        inversores.registrar_historico(criado["id"], item, ADMIN)
        inversores.registrar_historico(criado["id"], {**item, "tipo": "Geração"}, ADMIN)
        historico = inversores.obter_inversor(criado["id"])["historico"]
        self.assertEqual([h["tipo"] for h in historico], ["Manutenção", "Geração"])
        self.assertEqual(repositorios.auditoria().listar()[-1]["acao"], "Registro de histórico")

    def test_inversor_inexistente(self):
        with self.assertRaises(inversores.InversorNaoEncontrado):
            inversores.registrar_historico(404, {"tipo": "Geração"}, ADMIN)


class ConsultaEExportacaoDeInversoresTest(InversorTestBase):

    def setUp(self):
        super().setUp()
        outra = marcas.criar_marca(dados_marca(nome="Outra Marca"), ADMIN)
        self.criar(numero_serie="B-02", potencia_kw="10", usina="Usina Norte")
        self.criar(numero_serie="A-01", potencia_kw="3", situacao="Inativo")
        inversores.criar_inversor(dados_inversor(outra["id"], numero_serie="C-03", potencia_kw="7"), ADMIN)

    def series(self, filtros=None, ordem=""):
        return [i["numero_serie"] for i in inversores.buscar_inversores(filtros or {}, ordem)]

    def test_ordem_padrao_por_serie(self):
        self.assertEqual(self.series(), ["A-01", "B-02", "C-03"])

    def test_ordens_disponiveis(self):
        self.assertEqual(self.series(ordem="-serie"), ["C-03", "B-02", "A-01"])
        self.assertEqual(self.series(ordem="potencia"), ["A-01", "C-03", "B-02"])
        self.assertEqual(self.series(ordem="-potencia"), ["B-02", "C-03", "A-01"])

    def test_ordem_desconhecida_usa_a_padrao(self):
        self.assertEqual(self.series(ordem="qualquer"), ["A-01", "B-02", "C-03"])

    def test_filtros_combinados(self):
        self.assertEqual(self.series({"usina": "norte"}), ["B-02"])
        self.assertEqual(self.series({"situacao": "Inativo"}), ["A-01"])
        self.assertEqual(self.series({"marca_id": str(self.marca["id"])}), ["A-01", "B-02"])
        self.assertEqual(self.series({"marca_id": str(self.marca["id"]), "situacao": "Ativo"}), ["B-02"])
        self.assertEqual(self.series({"modelo": "inexistente"}), [])

    def test_tabela_de_exportacao(self):
        colunas, linhas = inversores.tabela_de_exportacao(inversores.buscar_inversores({"serie": "B-02"}))
        self.assertEqual(colunas, ["Número de Série", "Potência", "Modelo", "Fabricante", "Fornecedor",
                                   "Usina", "Posse", "Situação", "Garantia de Compra",
                                   "Garantia de Instalação"])
        self.assertEqual(linhas, [["B-02", "10 kW", "Modelo Estudo A", "Marca Estudo A",
                                   "Fornecedor Estudo A", "Usina Norte", "Operadora Estudo A",
                                   "Ativo", "", ""]])


class FichaDoInversorTest(InversorTestBase):

    def test_campos_da_ficha(self):
        criado = self.criar(potencia_kw="8")
        campos = dict(inversores.campos_da_ficha(inversores.obter_inversor(criado["id"])))
        self.assertEqual(campos["Número de série"], "INV-ESTUDO-001")
        self.assertEqual(campos["Marca"], "Marca Estudo A")
        self.assertEqual(campos["Potência nominal"], "8 kW")
        self.assertEqual(campos["Data de instalação"], "01/10/2026")
        self.assertEqual(campos["Garantia de instalação"], "Não informado")

    def test_ficha_tem_titulo_e_nenhuma_tabela(self):
        criado = self.criar()
        titulo, campos, tabela = inversores.ficha(criado["id"])
        self.assertEqual(titulo, "Ficha do inversor INV-ESTUDO-001")
        self.assertIsNone(tabela)
