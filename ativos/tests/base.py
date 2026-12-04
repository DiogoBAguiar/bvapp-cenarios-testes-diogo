"""Base dos testes unitários de Ativos: pasta de dados JSON temporária."""
import shutil
import tempfile
from pathlib import Path

from django.test import SimpleTestCase, override_settings


class TesteComDadosTemporarios(SimpleTestCase):

    def setUp(self):
        self.pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.pasta, ignore_errors=True)
        configuracao = override_settings(BVAPP_DADOS_DIR=self.pasta)
        configuracao.enable()
        self.addCleanup(configuracao.disable)


def dados_marca(**campos):
    dados = {
        "nome": "Marca Estudo A",
        "tipo_identificacao": "Código de estudo",
        "id_internacional": "ID-ESTUDO-A",
        "situacao": "Ativo",
        "email_suporte": "suporte@example.invalid",
        "site_oficial": "",
        "telefone_suporte": "",
    }
    dados.update(campos)
    return dados


def dados_inversor(marca_id, **campos):
    dados = {
        "numero_serie": "INV-ESTUDO-001",
        "marca_id": marca_id,
        "modelo": "Modelo Estudo A",
        "fornecedor": "Fornecedor Estudo A",
        "usina": "Usina Estudo A",
        "operadora": "Operadora Estudo A",
        "potencia_kw": "5",
        "data_instalacao": "2026-10-01",
        "situacao": "Ativo",
        "garantia_compra": "",
        "garantia_instalacao": "",
    }
    dados.update(campos)
    return dados
