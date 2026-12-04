from datetime import date

from django import template

register = template.Library()


@register.filter
def data_br(valor):
    """'2026-10-01' -> '01/10/2026'."""
    try:
        return date.fromisoformat(str(valor)).strftime("%d/%m/%Y")
    except ValueError:
        return valor
