"""Custom template filters for safe Markdown rendering."""

import bleach
import markdown
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

ALLOWED_TAGS = [
    "p", "br", "strong", "em",
    "h1", "h2", "h3", "h4", "h5", "h6",
    "ul", "ol", "li",
    "pre", "code", "blockquote",
    "hr", "a", "table", "thead",
    "tbody", "tr", "th", "td",
    "div", "span",
]

ALLOWED_ATTRIBUTES = {
    "a": ["href", "title"],
    "code": ["class"],
    "div": ["class"],
    "span": ["class"],
}


@register.filter
def render_markdown(value):
    """Convert Markdown into sanitized HTML with syntax highlighting."""
    html = markdown.markdown(
        value,
        extensions=[
            "fenced_code",
            "tables",
            "codehilite",
        ],
        extension_configs={
            "codehilite": {
                "css_class": "codehilite",
                "guess_lang": False,
                "noclasses": False,
            },
        },
    )

    clean_html = bleach.clean(
        html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        strip=True,
    )

    return mark_safe(clean_html)