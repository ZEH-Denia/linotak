"""Template tags for resolving a URL."""

from urllib.parse import urljoin

from django import template

register = template.Library()


@register.filter
def resolve_url(value: str, arg: str) -> str:
    if arg:
        return urljoin(arg, value)
    return value
