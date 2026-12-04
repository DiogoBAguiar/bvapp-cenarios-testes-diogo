"""Filtro ``pode`` para mostrar só as opções que o perfil pode usar.

Esconder a opção não substitui a recusa no servidor (UCS011 [RN3]).
"""
from django import template

register = template.Library()


@register.filter
def pode(usuario, permissao):
    return bool(usuario) and usuario.pode(permissao)
