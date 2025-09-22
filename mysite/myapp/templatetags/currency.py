from django import template

register = template.Library()


@register.filter(name='gbp')
def format_gbp(value):
    try:
        amount = float(value)
    except (TypeError, ValueError):
        return value
    # Format as £ with two decimal places, with thousands separator if needed
    return f"£{amount:,.2f}"


