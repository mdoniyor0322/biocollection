"""UI-хелперы для шаблонов: иконки и метки."""
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

_PATHS = {
    "grid": '<path d="M3 3h7v7H3zM14 3h7v7h-7zM14 14h7v7h-7zM3 14h7v7H3z"/>',
    "flask": '<path d="M9 3h6M10 3v5.5L5.5 17a2.5 2.5 0 0 0 2.2 3.7h8.6A2.5 2.5 0 0 0 18.5 17L14 8.5V3M7.3 14h9.4"/>',
    "snow": '<path d="M12 2v20M4.2 7l15.6 10M19.8 7L4.2 17M12 5l3 2M12 5l-3 2M12 19l3-2M12 19l-3-2M5 10v3M19 10v3"/>',
    "pulse": '<path d="M3 12h4l3 8 4-16 3 8h4"/>',
    "clip": '<rect x="6" y="4" width="12" height="17" rx="2"/><path d="M9 4V3a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v1M9 11h6M9 15h4"/>',
    "cog": '<circle cx="12" cy="12" r="3"/><path d="M19.4 13a7 7 0 0 0 0-2l2-1.5-2-3.4-2.3 1a7 7 0 0 0-1.7-1L15 3.5H9l-.3 2.6a7 7 0 0 0-1.7 1l-2.3-1-2 3.4L4.6 11a7 7 0 0 0 0 2l-2 1.5 2 3.4 2.3-1a7 7 0 0 0 1.7 1l.3 2.6h6l.3-2.6a7 7 0 0 0 1.7-1l2.3 1 2-3.4z"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>',
    "moon": '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "alert": '<path d="M12 9v4M12 17h.01M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    "back": '<path d="M15 18l-6-6 6-6"/>',
    "dna": '<path d="M8 3c0 5 8 7 8 12M16 3c0 5-8 7-8 12M8 21c0-3 8-5 8-9M7 6h10M8.5 9h7M8.5 15h7M7 18h10"/>',
    "pill": '<path d="M10.5 20.5 3.5 13.5a4.95 4.95 0 0 1 7-7l7 7a4.95 4.95 0 0 1-7 7zM8.5 8.5l7 7"/>',
    "phage": '<path d="M12 3v4M9 7h6l-1 4H10zM10 11l-1.5 3M14 11l1.5 3M12 11v4M12 15l-2 3M12 15l2 3M12 18v3"/>',
    "loc": '<path d="M12 21s7-6.3 7-11a7 7 0 1 0-14 0c0 4.7 7 11 7 11z"/><circle cx="12" cy="10" r="2.4"/>',
    "cal": '<rect x="3" y="4.5" width="18" height="17" rx="2"/><path d="M3 9h18M8 2.5v4M16 2.5v4"/>',
    "drop": '<path d="M12 3c3 4 6 7 6 10a6 6 0 0 1-12 0c0-3 3-6 6-10z"/>',
}


@register.simple_tag
def icon(name):
    p = _PATHS.get(name, "")
    return mark_safe(
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
        'stroke-linecap="round" stroke-linejoin="round">' + p + "</svg>")


@register.filter
def status_cls(value):
    return {"active": "ok", "stored": "info", "issued": "warn", "discarded": "neutral"}.get(value, "neutral")


@register.filter
def absval(value):
    try:
        return abs(value)
    except TypeError:
        return value
