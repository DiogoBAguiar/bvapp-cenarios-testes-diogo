"""
Repositório genérico de registros em arquivo JSON.

Autor: Diogo Bruno Ferreira Martins de Aguiar

Reaproveitável por qualquer cadastro: cada instância cuida de um arquivo
``{"proximo_id": n, "registros": [...]}``. Os ids nunca são reaproveitados,
o que permite provar uma remoção definitiva pelo próprio arquivo.
"""
import json
import os
import tempfile
import threading
from pathlib import Path

from django.conf import settings

_travas: dict[str, threading.Lock] = {}
_trava_global = threading.Lock()


def _trava(caminho: Path) -> threading.Lock:
    with _trava_global:
        return _travas.setdefault(str(caminho), threading.Lock())


class RegistroNaoEncontrado(LookupError):
    """O id pedido não existe no arquivo."""


class RepositorioJSON:

    def __init__(self, nome_arquivo: str, pasta: Path | None = None):
        self.nome_arquivo = nome_arquivo
        self._pasta = pasta

    @property
    def caminho(self) -> Path:
        pasta = self._pasta if self._pasta is not None else settings.BVAPP_DADOS_DIR
        return Path(pasta) / self.nome_arquivo

    # ---- leitura ---------------------------------------------------------

    def _ler(self) -> dict:
        if not self.caminho.exists():
            return {"proximo_id": 1, "registros": []}
        return json.loads(self.caminho.read_text(encoding="utf-8"))

    def listar(self) -> list[dict]:
        return self._ler()["registros"]

    def obter(self, id_registro: int) -> dict | None:
        return next((r for r in self.listar() if r["id"] == id_registro), None)

    def filtrar(self, predicado) -> list[dict]:
        return [r for r in self.listar() if predicado(r)]

    # ---- escrita ---------------------------------------------------------

    def _gravar(self, conteudo: dict) -> None:
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        descritor, temporario = tempfile.mkstemp(dir=self.caminho.parent, suffix=".tmp")
        with os.fdopen(descritor, "w", encoding="utf-8") as arquivo:
            json.dump(conteudo, arquivo, ensure_ascii=False, indent=2)
        os.replace(temporario, self.caminho)

    def adicionar(self, registro: dict) -> dict:
        with _trava(self.caminho):
            conteudo = self._ler()
            novo = {"id": conteudo["proximo_id"], **{k: v for k, v in registro.items() if k != "id"}}
            conteudo["registros"].append(novo)
            conteudo["proximo_id"] += 1
            self._gravar(conteudo)
            return novo

    def atualizar(self, id_registro: int, dados: dict) -> dict:
        with _trava(self.caminho):
            conteudo = self._ler()
            for registro in conteudo["registros"]:
                if registro["id"] == id_registro:
                    registro.update({k: v for k, v in dados.items() if k != "id"})
                    self._gravar(conteudo)
                    return registro
            raise RegistroNaoEncontrado(id_registro)

    def remover(self, id_registro: int) -> None:
        with _trava(self.caminho):
            conteudo = self._ler()
            restantes = [r for r in conteudo["registros"] if r["id"] != id_registro]
            if len(restantes) == len(conteudo["registros"]):
                raise RegistroNaoEncontrado(id_registro)
            conteudo["registros"] = restantes
            self._gravar(conteudo)
