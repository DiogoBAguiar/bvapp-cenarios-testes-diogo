"""
Regras de negócio de inversores — UCS001, UCS003.

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from datetime import date
from decimal import Decimal

from ativos import auditoria, repositorios
from ativos.servicos.marcas import DadosInvalidos

__all__ = ["DadosInvalidos"]


class InversorNaoEncontrado(LookupError):
    pass


class ExclusaoNaoPermitida(Exception):
    pass


CAMPOS = (
    "numero_serie", "marca_id", "modelo", "fornecedor", "usina", "operadora",
    "potencia_kw", "data_instalacao", "situacao", "garantia_compra", "garantia_instalacao",
)


def _normalizar(texto: str) -> str:
    return (texto or "").strip().casefold()


def _texto_potencia(valor) -> str:
    return format(Decimal(str(valor)).normalize(), "f")


def _texto_data(valor) -> str:
    return valor.isoformat() if isinstance(valor, date) else str(valor)


def _preparar(dados: dict) -> dict:
    preparado = {campo: dados.get(campo, "") for campo in CAMPOS}
    preparado["numero_serie"] = str(preparado["numero_serie"]).strip()
    preparado["marca_id"] = int(preparado["marca_id"])
    preparado["potencia_kw"] = _texto_potencia(preparado["potencia_kw"])
    preparado["data_instalacao"] = _texto_data(preparado["data_instalacao"])
    return preparado


def _verificar_serie_unica(serie: str) -> None:
    # [RN1] A série é única entre os inversores (CA #24416, CA-2.1.1.1.04).
    if repositorios.inversores().filtrar(lambda i: _normalizar(i["numero_serie"]) == _normalizar(serie)):
        raise DadosInvalidos({"numero_serie": ["Já existe um inversor com este número de série."]})


def _com_nome_da_marca(inversor: dict) -> dict:
    marca = repositorios.marcas().obter(inversor.get("marca_id"))
    return {**inversor, "marca_nome": marca["nome"] if marca else "Marca removida"}


def _registro(id_inversor: int) -> dict:
    """Cópia do registro gravado, sem campos derivados."""
    inversor = repositorios.inversores().obter(id_inversor)
    if inversor is None:
        raise InversorNaoEncontrado(id_inversor)
    return dict(inversor)


def obter_inversor(id_inversor: int) -> dict:
    return _com_nome_da_marca(_registro(id_inversor))


def buscar_inversores(filtros: dict | None = None) -> list[dict]:
    filtros = filtros or {}
    serie = _normalizar(filtros.get("serie", ""))
    encontrados = repositorios.inversores().filtrar(lambda i: serie in _normalizar(i["numero_serie"]))
    return [_com_nome_da_marca(i) for i in sorted(encontrados, key=lambda i: i["numero_serie"])]


def criar_inversor(dados: dict, usuario) -> dict:
    dados = _preparar(dados)
    _verificar_serie_unica(dados["numero_serie"])
    inversor = repositorios.inversores().adicionar({**dados, "paineis": [], "historico": []})
    auditoria.registrar(usuario, "Inversor", inversor, "Inclusão")
    return inversor


def atualizar_inversor(id_inversor: int, dados: dict, usuario) -> dict:
    antes = _registro(id_inversor)
    dados = _preparar({**dados, "numero_serie": antes["numero_serie"]})  # [RN2]
    depois = repositorios.inversores().atualizar(id_inversor, dados)
    auditoria.registrar(usuario, "Inversor", depois, "Alteração", auditoria.diferencas(antes, depois))
    return depois


def impedimento_de_exclusao(inversor: dict) -> str | None:
    if inversor.get("paineis"):
        return "Exclusão não permitida: o inversor possui painéis vinculados."
    return None


def excluir_inversor(id_inversor: int, usuario) -> str:
    """[RN3] Painel vinculado recusa; histórico inativa; sem ambos remove do arquivo."""
    inversor = obter_inversor(id_inversor)
    motivo = impedimento_de_exclusao(inversor)
    if motivo:
        raise ExclusaoNaoPermitida(motivo)
    if inversor.get("historico"):
        repositorios.inversores().atualizar(id_inversor, {"situacao": "Inativo"})
        auditoria.registrar(usuario, "Inversor", inversor, "Exclusão",
                            {"situacao": [inversor["situacao"], "Inativo"]})
        return "inativado"
    repositorios.inversores().remover(id_inversor)
    auditoria.registrar(usuario, "Inversor", inversor, "Exclusão", {"registro": ["existente", "removido"]})
    return "removido"


def registrar_historico(id_inversor: int, item: dict, usuario) -> dict:
    historico = [*_registro(id_inversor).get("historico", []), item]
    atualizado = repositorios.inversores().atualizar(id_inversor, {"historico": historico})
    auditoria.registrar(usuario, "Inversor", atualizado, "Registro de histórico",
                        {"historico": ["", f"{item.get('tipo')}: {item.get('descricao')}"]})
    return atualizado
