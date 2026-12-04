"""
Formulários (validação de campos) do módulo de Ativos.

Autor: Diogo Bruno Ferreira Martins de Aguiar
"""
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
