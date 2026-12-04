"""
Perfis e permissões do módulo de Ativos.

Autor: Diogo Bruno Ferreira Martins de Aguiar

Permissões no formato ``<grupo>.<ação>``. Os perfis B, C, L e E são
sintéticos, criados para os cenários UCS007, UCS010 e UCS011; não são
papéis novos do produto.
"""

ACOES = ("listar", "visualizar", "criar", "editar", "excluir")


def _todas(grupo):
    return {f"{grupo}.{acao}" for acao in ACOES}


PERFIS = {
    "administrador": {
        "nome": "Administrador",
        "permissoes": _todas("inversores") | _todas("marcas") | {"auditoria.listar"},
    },
    "gerente": {
        "nome": "Gerente",
        # CA #24473: Gerente exclui inversores; CA #24595: marcas só administradores.
        "permissoes": _todas("inversores") | (_todas("marcas") - {"marcas.excluir"}),
    },
    "perfil_b": {
        "nome": "Perfil B",
        "permissoes": set(),
    },
    "perfil_c": {
        "nome": "Perfil C",
        "permissoes": {"inversores.listar", "marcas.listar"},
    },
    "perfil_l": {
        "nome": "Perfil L",
        "permissoes": {
            "inversores.listar", "inversores.visualizar",
            "marcas.listar", "marcas.visualizar",
        },
    },
    "perfil_e": {
        "nome": "Perfil E",
        "permissoes": {"marcas.listar", "marcas.visualizar", "marcas.editar"},
    },
}


def tem_permissao(perfil: str | None, permissao: str) -> bool:
    return permissao in PERFIS.get(perfil or "", {}).get("permissoes", set())


def nome_do_perfil(perfil: str) -> str:
    return PERFIS[perfil]["nome"]
