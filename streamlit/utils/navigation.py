"""Which main tab the app opens on.

Pure helpers with no streamlit import, so tests pass plain dicts. Tab keys are
stable identifiers; the labels shown to people are translated in app.py.
"""
from typing import Any, Mapping, Optional, Sequence

ALL_TABS = ["demo", "scan", "examples", "funnel", "batch", "about"]
# Old links carry a numeric tab index in this order, from before the Create tab
# was folded into Write a card ("demo"); keep it so ?_tab=2 still opens Scan.
LEGACY_TAB_ORDER = ["demo", "create", "scan", "examples", "funnel", "batch", "about"]
_RETIRED = {"create": "demo"}


def visible_tabs(show_batch: bool) -> list[str]:
    """Every tab key, in order; ``batch`` only when it is asked for."""
    if show_batch:
        return list(ALL_TABS)
    return [key for key in ALL_TABS if key != "batch"]


def _first_text(value: Any) -> str:
    """A query value as trimmed text: the first item of a list, "" for None."""
    if isinstance(value, (list, tuple)):
        value = value[0] if value else None
    if value is None:
        return ""
    return str(value).strip()


def _resolve(value: Any, visible: Sequence[str]) -> Optional[str]:
    """A visible tab key for ``value`` (a key or a legacy integer index), else None."""
    text = _first_text(value)
    if not text:
        return None
    if text.isdigit():
        index = int(text)
        if index >= len(LEGACY_TAB_ORDER):
            return None
        text = LEGACY_TAB_ORDER[index]
    text = _RETIRED.get(text, text)
    return text if text in visible else None


def initial_tab(params: Mapping, visible: Sequence[str], remembered: Optional[str] = None) -> str:
    """The tab to open: ``_tab``, then ``tab``, then a shared card, then ``remembered``.

    A link with ``from`` or ``message`` (a card shared from another app) opens
    Write a card. Unknown values, out-of-range indexes and tabs not in
    ``visible`` are skipped; the fallback is ``"demo"``.
    """
    for candidate in (params.get("_tab"), params.get("tab")):
        key = _resolve(candidate, visible)
        if key is not None:
            return key
    if "demo" in visible and (_first_text(params.get("from")) or _first_text(params.get("message"))):
        return "demo"
    key = _resolve(remembered, visible)
    return key if key is not None else "demo"
