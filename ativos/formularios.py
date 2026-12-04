"""
Formulários (validação de campos) do módulo de Ativos.

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
from decimal import Decimal

from django import forms

SITUACOES = [("Ativo", "Ativo"), ("Inativo", "Inativo")]


class MarcaForm(forms.Form):
    # [RN1] obrigatórios: nome, identificação internacional e situação.
    nome = forms.CharField(label="Nome", max_length=120)
    tipo_identificacao = forms.CharField(label="Tipo de identificação internacional", max_length=60)
    id_internacional = forms.CharField(label="ID internacional", max_length=60)
    situacao = forms.ChoiceField(label="Situação", choices=SITUACOES)
    # [RN3] e-mail de suporte com formato válido; contatos opcionais.
    email_suporte = forms.EmailField(
        label="E-mail de suporte",
        required=False,
        error_messages={"invalid": "Informe um e-mail de suporte válido."},
    )
    site_oficial = forms.CharField(label="Site oficial", max_length=200, required=False)
    telefone_suporte = forms.CharField(label="Telefone de suporte", max_length=30, required=False)


class InversorForm(forms.Form):
    # [RN1] obrigatórios; garantias opcionais enquanto a unidade está pendente.
    numero_serie = forms.CharField(label="Número de série", max_length=60)
    marca_id = forms.TypedChoiceField(label="Marca", coerce=int)
    modelo = forms.CharField(label="Modelo", max_length=80)
    fornecedor = forms.CharField(label="Fornecedor", max_length=80)
    usina = forms.CharField(label="Usina", max_length=80)
    operadora = forms.CharField(label="Operadora", max_length=80)
    potencia_kw = forms.DecimalField(label="Potência nominal (kW)", min_value=Decimal("0.01"),
                                     max_digits=8, decimal_places=2)
    data_instalacao = forms.DateField(
        label="Data de instalação (dd/mm/aaaa)",
        input_formats=["%d/%m/%Y", "%Y-%m-%d"],
        widget=forms.DateInput(format="%d/%m/%Y"),
    )
    situacao = forms.ChoiceField(label="Situação", choices=SITUACOES)
    garantia_compra = forms.CharField(label="Garantia de compra", max_length=60, required=False)
    garantia_instalacao = forms.CharField(label="Garantia de instalação", max_length=60, required=False)

    def __init__(self, *args, edicao=False, **kwargs):
        super().__init__(*args, **kwargs)
        from ativos import repositorios

        marca_atual = self.initial.get("marca_id")
        disponiveis = repositorios.marcas().filtrar(
            lambda m: m["situacao"] == "Ativo" or m["id"] == marca_atual
        )
        self.fields["marca_id"].choices = [("", "Selecione a marca")] + [
            (m["id"], m["nome"]) for m in sorted(disponiveis, key=lambda m: m["nome"].casefold())
        ]
        if edicao:
            # [RN2] Na edição, o número de série é somente leitura.
            self.fields["numero_serie"].disabled = True
            self.fields["numero_serie"].widget.attrs["readonly"] = True


class HistoricoForm(forms.Form):
    """Registro de geração ou manutenção (massa de estudo do UCS003)."""

    historico_data = forms.DateField(label="Data (dd/mm/aaaa)", input_formats=["%d/%m/%Y", "%Y-%m-%d"])
    historico_tipo = forms.ChoiceField(
        label="Tipo", choices=[("Geração", "Geração"), ("Manutenção", "Manutenção")]
    )
    historico_descricao = forms.CharField(label="Descrição", max_length=200)

    def como_registro(self) -> dict:
        return {
            "data": self.cleaned_data["historico_data"].isoformat(),
            "tipo": self.cleaned_data["historico_tipo"],
            "descricao": self.cleaned_data["historico_descricao"],
        }
