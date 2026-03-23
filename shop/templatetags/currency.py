from django import template

register = template.Library()

@register.filter
def currency(value):
    """Format value as Emalangeni currency"""
    if value is None:
        return 'E 0.00'
    try:
        return f'E {float(value):,.2f}'
    except (ValueError, TypeError):
        return 'E 0.00'

@register.filter
def currency_without_symbol(value):
    """Format value without currency symbol"""
    if value is None:
        return '0.00'
    try:
        return f'{float(value):,.2f}'
    except (ValueError, TypeError):
        return '0.00'
