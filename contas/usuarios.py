"""
Usuários guardados em ``usuarios.json`` (senha somente como hash).

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from dataclasses import dataclass

from django.contrib.auth.hashers import check_password, make_password

from contas.perfis import PERFIS, nome_do_perfil, tem_permissao
from nucleo.repositorio_json import RepositorioJSON


class UsuarioInvalido(ValueError):
    """Dados de usuário recusados (login repetido ou perfil desconhecido)."""


@dataclass(frozen=True)
class Usuario:
    login: str
    nome: str
    perfil: str

    @property
    def nome_perfil(self) -> str:
        return nome_do_perfil(self.perfil)

    def pode(self, permissao: str) -> bool:
        return tem_permissao(self.perfil, permissao)


def _repositorio() -> RepositorioJSON:
    return RepositorioJSON("usuarios.json")


def _para_usuario(registro: dict) -> Usuario:
    return Usuario(registro["login"], registro["nome"], registro["perfil"])


def _registro(login: str) -> dict | None:
    encontrados = _repositorio().filtrar(lambda r: r["login"] == login)
    return encontrados[0] if encontrados else None


def criar_usuario(login: str, nome: str, perfil: str, senha: str) -> Usuario:
    if perfil not in PERFIS:
        raise UsuarioInvalido(f"Perfil desconhecido: {perfil}")
    if _registro(login):
        raise UsuarioInvalido(f"Login já cadastrado: {login}")
    registro = _repositorio().adicionar(
        {"login": login, "nome": nome, "perfil": perfil, "senha_hash": make_password(senha)}
    )
    return _para_usuario(registro)


def buscar_usuario(login: str | None) -> Usuario | None:
    registro = _registro(login) if login else None
    return _para_usuario(registro) if registro else None


def autenticar(login: str, senha: str) -> Usuario | None:
    registro = _registro(login)
    if registro and check_password(senha, registro["senha_hash"]):
        return _para_usuario(registro)
    return None
