"""Arquivos JSON do módulo de Ativos (um repositório por cadastro)."""
from nucleo.repositorio_json import RepositorioJSON


def marcas() -> RepositorioJSON:
    return RepositorioJSON("marcas.json")


def inversores() -> RepositorioJSON:
    return RepositorioJSON("inversores.json")


def auditoria() -> RepositorioJSON:
    return RepositorioJSON("auditoria.json")
