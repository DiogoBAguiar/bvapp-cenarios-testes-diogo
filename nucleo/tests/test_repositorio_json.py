"""Testes unitários do repositório JSON reaproveitável.

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
import json
import shutil
import tempfile
from pathlib import Path

from django.test import SimpleTestCase, override_settings

from nucleo.repositorio_json import RegistroNaoEncontrado, RepositorioJSON


class RepositorioJSONTest(SimpleTestCase):

    def setUp(self):
        self.pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.pasta, ignore_errors=True)
        self.repo = RepositorioJSON("coisas.json", pasta=self.pasta)

    def test_arquivo_inexistente_e_lista_vazia(self):
        self.assertEqual(self.repo.listar(), [])

    def test_adicionar_atribui_id_e_grava_no_arquivo(self):
        criado = self.repo.adicionar({"nome": "A"})
        self.assertEqual(criado, {"id": 1, "nome": "A"})
        conteudo = json.loads((self.pasta / "coisas.json").read_text("utf-8"))
        self.assertEqual(conteudo["registros"], [{"id": 1, "nome": "A"}])

    def test_obter_por_id(self):
        self.repo.adicionar({"nome": "A"})
        b = self.repo.adicionar({"nome": "B"})
        self.assertEqual(self.repo.obter(b["id"])["nome"], "B")
        self.assertIsNone(self.repo.obter(99))

    def test_atualizar_mescla_campos_e_preserva_id(self):
        a = self.repo.adicionar({"nome": "A", "cor": "azul"})
        self.repo.atualizar(a["id"], {"nome": "A2", "id": 500})
        self.assertEqual(self.repo.obter(a["id"]), {"id": 1, "nome": "A2", "cor": "azul"})

    def test_atualizar_inexistente_falha(self):
        with self.assertRaises(RegistroNaoEncontrado):
            self.repo.atualizar(42, {"nome": "X"})

    def test_remover_apaga_do_arquivo_e_nao_reaproveita_id(self):
        a = self.repo.adicionar({"nome": "A"})
        self.repo.remover(a["id"])
        self.assertIsNone(self.repo.obter(a["id"]))
        self.assertNotIn('"A"', (self.pasta / "coisas.json").read_text("utf-8"))
        self.assertEqual(self.repo.adicionar({"nome": "B"})["id"], 2)

    def test_remover_inexistente_falha(self):
        with self.assertRaises(RegistroNaoEncontrado):
            self.repo.remover(7)

    def test_filtrar_com_predicado(self):
        self.repo.adicionar({"n": 1})
        self.repo.adicionar({"n": 2})
        self.repo.adicionar({"n": 3})
        self.assertEqual([r["n"] for r in self.repo.filtrar(lambda r: r["n"] > 1)], [2, 3])

    def test_grava_acentos_legiveis(self):
        self.repo.adicionar({"nome": "Situação"})
        self.assertIn("Situação", (self.pasta / "coisas.json").read_text("utf-8"))

    def test_sem_pasta_usa_configuracao_do_projeto(self):
        with override_settings(BVAPP_DADOS_DIR=self.pasta):
            RepositorioJSON("outra.json").adicionar({"x": 1})
        self.assertTrue((self.pasta / "outra.json").exists())
