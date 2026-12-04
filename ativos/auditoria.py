"""
Trilha de auditoria das operações de cadastro (auditoria.json).

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from django.utils import timezone

from ativos import repositorios


def diferencas(antes: dict, depois: dict) -> dict:
    """Campos alterados no formato ``{campo: [antes, depois]}``."""
    return {
        campo: [antes.get(campo), valor]
        for campo, valor in depois.items()
        if campo != "id" and antes.get(campo) != valor
    }


def registrar(usuario, entidade, registro, acao, alteracoes=None):
    return repositorios.auditoria().adicionar(
        {
            "quando": timezone.localtime().isoformat(timespec="seconds"),
            "usuario": usuario.login if usuario else "sistema",
            "entidade": entidade,
            "id_registro": registro["id"],
            "descricao": registro.get("nome") or registro.get("numero_serie", ""),
            "acao": acao,
            "alteracoes": alteracoes or {},
        }
    )


def listar_recentes():
    return list(reversed(repositorios.auditoria().listar()))
