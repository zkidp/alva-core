from .mathops import format_total


def render_invoice(value: int) -> str:
    return "total=" + format_total(value)
