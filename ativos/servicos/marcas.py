"""
Regras de negócio de marcas (fabricantes) — UCS002, UCS004.

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from ativos import auditoria, repositorios


class DadosInvalidos(ValueError):
    def __init__(self, erros: dict[str, list[str]]):
        super().__init__(erros)
        self.erros = erros


class MarcaNaoEncontrada(LookupError):
    pass


CAMPOS = (
    "nome", "tipo_identificacao", "id_internacional", "situacao",
    "email_suporte", "site_oficial", "telefone_suporte",
)


def _normalizar(nome: str) -> str:
    return nome.strip().casefold()


def _verificar_nome_unico(nome: str, id_atual: int | None = None) -> None:
    # [RN2] Não pode haver duas marcas com o mesmo nome (CA #24556).
    repetidas = repositorios.marcas().filtrar(
        lambda m: _normalizar(m["nome"]) == _normalizar(nome) and m["id"] != id_atual
    )
    if repetidas:
        raise DadosInvalidos({"nome": ["Já existe uma marca com este nome."]})


def obter_marca(id_marca: int) -> dict:
    marca = repositorios.marcas().obter(id_marca)
    if marca is None:
        raise MarcaNaoEncontrada(id_marca)
    return marca


ORDENS = {
    "nome": ("Nome (A→Z)", False),
    "-nome": ("Nome (Z→A)", True),
}
ORDEM_PADRAO = "nome"


def buscar_marcas(termo: str = "", ordem: str = ORDEM_PADRAO) -> list[dict]:
    """Consulta completa (todas as páginas), na ordem escolhida."""
    termo = _normalizar(termo or "")
    _, decrescente = ORDENS.get(ordem, ORDENS[ORDEM_PADRAO])
    encontradas = repositorios.marcas().filtrar(lambda m: termo in _normalizar(m["nome"]))
    return sorted(encontradas, key=lambda m: _normalizar(m["nome"]), reverse=decrescente)


COLUNAS_EXPORTACAO = ["Nome", "Site Oficial", "E-mail de Suporte", "Telefone de Suporte"]


def tabela_de_exportacao(lista: list[dict]) -> tuple[list[str], list[list[str]]]:
    """[RN4] do UCS008 (colunas do levantamento, pendentes nos CAs)."""
    linhas = [[m["nome"], m["site_oficial"], m["email_suporte"], m["telefone_suporte"]] for m in lista]
    return COLUNAS_EXPORTACAO, linhas


def criar_marca(dados: dict, usuario) -> dict:
    dados = {campo: dados.get(campo, "") for campo in CAMPOS}
    _verificar_nome_unico(dados["nome"])
    marca = repositorios.marcas().adicionar(dados)
    auditoria.registrar(usuario, "Marca", marca, "Inclusão")
    return marca


def atualizar_marca(id_marca: int, dados: dict, usuario) -> dict:
    antes = dict(obter_marca(id_marca))
    dados = {campo: dados.get(campo, "") for campo in CAMPOS}
    _verificar_nome_unico(dados["nome"], id_atual=id_marca)
    depois = repositorios.marcas().atualizar(id_marca, dados)
    auditoria.registrar(usuario, "Marca", depois, "Alteração", auditoria.diferencas(antes, depois))
    return depois


def equipamentos_vinculados(id_marca: int, somente_ativos: bool = False) -> list[dict]:
    """Equipamentos (inversores) que referenciam a marca, ordenados por série."""
    vinculados = repositorios.inversores().filtrar(
        lambda i: i.get("marca_id") == id_marca
        and (not somente_ativos or i.get("situacao") == "Ativo")
    )
    return sorted(vinculados, key=lambda i: i["numero_serie"])


def possui_vinculos(id_marca: int) -> bool:
    return bool(equipamentos_vinculados(id_marca))


def excluir_marca(id_marca: int, usuario) -> str:
    """[RN4] Com vínculos inativa e preserva; sem vínculos remove do arquivo."""
    marca = obter_marca(id_marca)
    if possui_vinculos(id_marca):
        repositorios.marcas().atualizar(id_marca, {"situacao": "Inativo"})
        auditoria.registrar(usuario, "Marca", marca, "Exclusão",
                            {"situacao": [marca["situacao"], "Inativo"]})
        return "inativada"
    repositorios.marcas().remover(id_marca)
    auditoria.registrar(usuario, "Marca", marca, "Exclusão", {"registro": ["existente", "removido"]})
    return "removida"


def ficha(id_marca: int):
    """Título, campos e tabela dos equipamentos ativos da ficha (UCS009)."""
    marca = obter_marca(id_marca)
    campos = [
        ("Nome", marca["nome"]),
        ("Tipo de identificação internacional", marca["tipo_identificacao"]),
        ("ID internacional", marca["id_internacional"]),
        ("Situação", marca["situacao"]),
        ("E-mail de suporte", marca["email_suporte"] or "Não informado"),
        ("Site oficial", marca["site_oficial"] or "Não informado"),
        ("Telefone de suporte", marca["telefone_suporte"] or "Não informado"),
    ]
    linhas = [[i["numero_serie"], "Inversor", i["situacao"]]
              for i in equipamentos_vinculados(id_marca, somente_ativos=True)]
    tabela = ("Equipamentos ativos vinculados", ["Série", "Tipo", "Situação"], linhas)
    return f"Ficha do fabricante {marca['nome']}", campos, tabela
