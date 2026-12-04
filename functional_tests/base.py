"""
Base reaproveitável dos testes funcionais (Selenium + servidor de teste).

Autor: Diogo Bruno Ferreira Martins de Aguiar

Cada teste recebe uma pasta de dados JSON vazia e uma pasta de downloads
próprias; nada do que o teste grava chega à pasta ``dados/`` do projeto.

Variáveis de ambiente úteis na apresentação:
- ``BVAPP_NAVEGADOR``: ``chrome`` (padrão), ``edge`` ou ``firefox``;
- ``BVAPP_HEADLESS=0``: abre a janela do navegador para acompanhar o teste.
"""
import os
import shutil
import tempfile
import time
from pathlib import Path

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import override_settings
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By

MAX_ESPERA = 10


def esperar(funcao):
    """Repete a verificação até passar ou estourar ``MAX_ESPERA`` segundos."""

    def modificada(*args, **kwargs):
        inicio = time.time()
        while True:
            try:
                return funcao(*args, **kwargs)
            except (AssertionError, WebDriverException):
                if time.time() - inicio > MAX_ESPERA:
                    raise
                time.sleep(0.2)

    return modificada


def criar_navegador(pasta_downloads):
    nome = os.environ.get("BVAPP_NAVEGADOR", "chrome").lower()
    headless = os.environ.get("BVAPP_HEADLESS", "1") != "0"
    preferencias = {
        "download.default_directory": str(pasta_downloads),
        "download.prompt_for_download": False,
        "plugins.always_open_pdf_externally": True,
    }
    if nome == "firefox":
        opcoes = webdriver.FirefoxOptions()
        if headless:
            opcoes.add_argument("-headless")
        opcoes.set_preference("browser.download.folderList", 2)
        opcoes.set_preference("browser.download.dir", str(pasta_downloads))
        opcoes.set_preference("pdfjs.disabled", True)
        opcoes.set_preference(
            "browser.helperApps.neverAsk.saveToDisk", "application/pdf,text/csv"
        )
        return webdriver.Firefox(options=opcoes)
    if nome == "edge":
        opcoes = webdriver.EdgeOptions()
        classe = webdriver.Edge
    else:
        opcoes = webdriver.ChromeOptions()
        classe = webdriver.Chrome
    if headless:
        opcoes.add_argument("--headless=new")
    opcoes.add_argument("--window-size=1280,900")
    opcoes.add_experimental_option("prefs", preferencias)
    return classe(options=opcoes)


class FunctionalTest(StaticLiveServerTestCase):
    """Testes de ponta a ponta pelo navegador, sem banco de dados."""

    databases = set()

    def setUp(self):
        self.pasta_dados = Path(tempfile.mkdtemp(prefix="bvapp-dados-"))
        self.pasta_downloads = Path(tempfile.mkdtemp(prefix="bvapp-downloads-"))
        self._configuracao = override_settings(
            BVAPP_DADOS_DIR=self.pasta_dados,
            PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
        )
        self._configuracao.enable()
        self.browser = criar_navegador(self.pasta_downloads)

    def tearDown(self):
        self.browser.quit()
        self._configuracao.disable()
        shutil.rmtree(self.pasta_dados, ignore_errors=True)
        shutil.rmtree(self.pasta_downloads, ignore_errors=True)

    # ---- massa de teste -------------------------------------------------

    SENHA_TESTE = "senha-de-teste"

    def criar_usuario(self, login, nome, perfil):
        from contas.usuarios import criar_usuario

        return criar_usuario(login, nome, perfil, self.SENHA_TESTE)

    def entrar_como(self, login):
        self.abrir("/entrar/")
        self.preencher("login", login)
        self.preencher("senha", self.SENHA_TESTE)
        self.clicar("Entrar")
        self.esperar_texto("Sair")

    def criar_marca(self, nome, **campos):
        from ativos.servicos.marcas import criar_marca

        dados = {
            "nome": nome,
            "tipo_identificacao": "Código de estudo",
            "id_internacional": "ID-ESTUDO-A",
            "situacao": "Ativo",
            "email_suporte": "",
            "site_oficial": "",
            "telefone_suporte": "",
        }
        dados.update(campos)
        return criar_marca(dados, usuario=None)

    def vincular_inversor(self, marca_id, serie, situacao="Ativo"):
        """Massa mínima: um equipamento que referencia a marca."""
        from ativos import repositorios

        return repositorios.inversores().adicionar(
            {"numero_serie": serie, "marca_id": marca_id, "situacao": situacao}
        )

    def criar_inversor(self, serie, marca_id, **campos):
        from ativos.servicos.inversores import criar_inversor

        dados = {
            "numero_serie": serie,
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
        extras = {chave: campos.pop(chave) for chave in ("paineis", "historico") if chave in campos}
        dados.update(campos)
        inversor = criar_inversor(dados, usuario=None)
        if extras:
            from ativos import repositorios

            inversor = repositorios.inversores().atualizar(inversor["id"], extras)
        return inversor

    def inversor_no_arquivo(self, id_inversor):
        from ativos import repositorios

        return repositorios.inversores().obter(id_inversor)

    def inversores_com_serie(self, serie):
        from ativos import repositorios

        return repositorios.inversores().filtrar(lambda i: i["numero_serie"] == serie)

    def remover_inversor_por_fora(self, id_inversor):
        """Simula outra pessoa removendo o registro enquanto a tela está aberta."""
        from ativos import repositorios

        repositorios.inversores().remover(id_inversor)

    def remover_marca_por_fora(self, id_marca):
        from ativos import repositorios

        repositorios.marcas().remover(id_marca)

    def marca_no_arquivo(self, id_marca):
        from ativos import repositorios

        return repositorios.marcas().obter(id_marca)

    def marcas_com_nome(self, nome):
        from ativos import repositorios

        return repositorios.marcas().filtrar(lambda m: m["nome"] == nome)

    def inversor_por_serie(self, serie):
        from ativos import repositorios

        encontrados = repositorios.inversores().filtrar(lambda i: i["numero_serie"] == serie)
        return encontrados[0] if encontrados else None

    def sair(self):
        self.clicar("Sair")
        self.esperar_texto("Entrar no BVapp")

    # ---- navegação -------------------------------------------------------

    def abrir(self, caminho):
        self.browser.get(self.live_server_url + caminho)

    def campo(self, nome):
        return self.browser.find_element(By.NAME, nome)

    def preencher(self, nome, valor):
        elemento = self.campo(nome)
        elemento.clear()
        elemento.send_keys(valor)

    def clicar(self, texto):
        """Clica no botão ou link com o texto visível informado."""
        xpath = (
            f"//button[normalize-space()='{texto}'] | "
            f"//a[normalize-space()='{texto}'] | "
            f"//input[@type='submit' and @value='{texto}']"
        )
        self.browser.find_element(By.XPATH, xpath).click()

    @esperar
    def esperar_texto(self, texto):
        self.assertIn(texto, self.browser.find_element(By.TAG_NAME, "body").text)
        return self.browser.find_element(By.TAG_NAME, "body").text

    def texto_da_pagina(self):
        return self.browser.find_element(By.TAG_NAME, "body").text

    def enviar_diretamente(self, caminho, dados, metodo="POST"):
        """Envia a solicitação pelo navegador sem usar os botões da tela.

        Usa a sessão e o token CSRF do navegador; devolve o código HTTP
        (0 quando a resposta é um redirecionamento não seguido).
        """
        script = """
            const [caminho, dados, metodo, pronto] = arguments;
            const cookie = document.cookie.split('; ').find(c => c.startsWith('csrftoken='));
            const token = cookie ? cookie.split('=')[1] : '';
            const opcoes = {method: metodo, redirect: 'manual', headers: {'X-CSRFToken': token}};
            if (metodo === 'POST') { opcoes.body = new URLSearchParams(dados); }
            fetch(caminho, opcoes).then(r => pronto(r.status)).catch(e => pronto('falha: ' + e));
        """
        return self.browser.execute_async_script(script, caminho, dados, metodo)

    # ---- downloads -------------------------------------------------------

    @esperar
    def esperar_download(self, extensao):
        prontos = [
            arquivo
            for arquivo in self.pasta_downloads.iterdir()
            if arquivo.suffix == extensao
        ]
        self.assertEqual(len(prontos), 1, f"esperava 1 arquivo {extensao}")
        return prontos[0]

    def ler_csv(self, caminho):
        """Linhas do CSV exportado (UTF-8 com BOM, separador ';')."""
        import csv

        with open(caminho, encoding="utf-8-sig", newline="") as arquivo:
            leitor = csv.DictReader(arquivo, delimiter=";")
            return leitor.fieldnames, list(leitor)

    def assert_pdf_lista_em_ordem(self, caminho, esperados, ausentes=()):
        """O PDF contém os textos esperados, nessa ordem, e nenhum ausente."""
        conteudo = caminho.read_bytes()
        self.assertTrue(conteudo.startswith(b"%PDF"), "o arquivo não é um PDF")
        posicoes = [conteudo.find(texto.encode("latin-1")) for texto in esperados]
        faltando = [t for t, p in zip(esperados, posicoes) if p == -1]
        self.assertEqual(faltando, [], "textos ausentes no PDF")
        self.assertEqual(posicoes, sorted(posicoes), "ordem diferente da consulta")
        for texto in ausentes:
            self.assertNotIn(texto.encode("latin-1"), conteudo)

    def assert_nenhum_download(self):
        self.assertEqual(list(self.pasta_downloads.iterdir()), [], "nenhum arquivo deveria ser entregue")

    def assert_recusado_sem_arquivo(self, endereco):
        """Abre o endereço direto no navegador: recusa e nenhum arquivo."""
        self.browser.get(endereco)
        self.esperar_texto("Acesso negado")
        self.assert_nenhum_download()

    def limpar_downloads(self):
        for arquivo in self.pasta_downloads.iterdir():
            arquivo.unlink()
