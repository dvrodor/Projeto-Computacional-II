from decimal import Decimal

from django import template

register = template.Library()
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]


@register.filter
def brl(valor):
    """Formata 1234.5 como R$ 1.234,50."""
    try:
        valor = Decimal(valor or 0)
    except Exception:
        return valor
    texto = f"{abs(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"-R$ {texto}" if valor < 0 else f"R$ {texto}"


@register.filter
def nome_mes(numero):
    return MESES[int(numero) - 1]


@register.filter
def pct_barra(valor):
    """Limita a largura da barra de progresso a 100%."""
    return min(int(valor), 100)
