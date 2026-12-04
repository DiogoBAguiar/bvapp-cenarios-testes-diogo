"""
python manage.py carregar_demo [--limpar]

Autor: Diogo Bruno Ferreira Martins de Aguiar

Prepara a massa fictícia dos cenários UCS001-UCS011 e um usuário por perfil
(senha de demonstração ``bvapp-demo``). Pode ser executado mais de uma vez:
o que já existe não é duplicado.
"""
from django.conf import settings
from django.core.management.base import BaseCommand

from ativos import repositorios
from ativos.servicos import inversores, marcas
from contas.usuarios import buscar_usuario, criar_usuario

SENHA_DEMO = "bvapp-demo"

USUARIOS = [
    ("admin", "Administrador de Demonstração", "administrador"),
    ("gerente", "Gerente de Demonstração", "gerente"),
    ("perfil_b", "Usuário Perfil B", "perfil_b"),
    ("perfil_c", "Usuário Perfil C", "perfil_c"),
    ("perfil_l", "Usuário Perfil L", "perfil_l"),
    ("perfil_e", "Usuário Perfil E", "perfil_e"),
]


def _marca(nome, **campos):
    existente = repositorios.marcas().filtrar(lambda m: m["nome"] == nome)
    if existente:
        return existente[0]
    dados = {"nome": nome, "tipo_identificacao": "Código de estudo",
             "id_internacional": f"ID-{nome.upper().replace(' ', '-')}", "situacao": "Ativo",
             "email_suporte": "", "site_oficial": "", "telefone_suporte": ""}
    dados.update(campos)
    return marcas.criar_marca(dados, usuario=None)


def _inversor(serie, marca, **campos):
    existente = repositorios.inversores().filtrar(lambda i: i["numero_serie"] == serie)
    if existente:
        return existente[0]
    extras = {chave: campos.pop(chave) for chave in ("paineis", "historico") if chave in campos}
    dados = {"numero_serie": serie, "marca_id": marca["id"], "modelo": "Modelo Estudo A",
             "fornecedor": "Fornecedor Estudo A", "usina": "Usina Estudo A",
             "operadora": "Operadora Estudo A", "potencia_kw": "5", "data_instalacao": "2026-10-01",
             "situacao": "Ativo", "garantia_compra": "", "garantia_instalacao": ""}
    dados.update(campos)
    criado = inversores.criar_inversor(dados, usuario=None)
    return repositorios.inversores().atualizar(criado["id"], extras) if extras else criado


class Command(BaseCommand):
    help = "Carrega usuários e a massa fictícia dos cenários para a demonstração."

    def add_arguments(self, parser):
        parser.add_argument("--limpar", action="store_true", help="apaga os JSON antes de carregar")

    def handle(self, *args, limpar=False, **opcoes):
        pasta = settings.BVAPP_DADOS_DIR
        if limpar:
            for arquivo in pasta.glob("*.json"):
                arquivo.unlink()
        for login, nome, perfil in USUARIOS:
            if buscar_usuario(login) is None:
                criar_usuario(login, nome, perfil, SENHA_DEMO)

        marca_a = _marca("Marca Estudo A", email_suporte="suporte@example.invalid")
        marca_acesso = _marca("Marca Estudo Acesso")
        for numero in range(1, 24):
            _marca(f"ESTUDO-MARCAS-{numero:02d}", email_suporte=f"suporte{numero:02d}@example.invalid",
                   site_oficial=f"https://marca{numero:02d}.example.invalid",
                   telefone_suporte=f"(83) 3000-00{numero:02d}")
        for numero in range(1, 4):
            _marca(f"CONTROLE-{numero:02d}")

        for numero in range(1, 24):
            _inversor(f"ESTUDO-INVERSORES-{numero:02d}", marca_a, potencia_kw=str(numero))
        for numero in range(1, 4):
            _inversor(f"CONTROLE-{numero:02d}", marca_a)
        _inversor("INV-ESTUDO-ACESSO-001", marca_acesso)
        _inversor("INV-ESTUDO-PAINEL-001", marca_a, paineis=["PAINEL-ESTUDO-01"])
        marca_ficha = _marca("ESTUDO-MARCAS-01")
        _inversor("EQ-ATIVO-01", marca_ficha)
        _inversor("EQ-ATIVO-02", marca_ficha)
        _inversor("EQ-EXCLUIDO-03", marca_ficha, situacao="Inativo")

        self.stdout.write(self.style.SUCCESS(
            f"Demonstração pronta em {pasta}. Usuários: "
            + ", ".join(login for login, _, _ in USUARIOS) + f" (senha: {SENHA_DEMO})."
        ))
