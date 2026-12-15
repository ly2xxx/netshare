"""Which main tab the app opens on.

Pure helpers with no streamlit import, so tests pass plain dicts. Tab keys are
stable identifiers; the labels shown to people are translated in app.py.
"""
from typing import Any, Mapping, Optional, Sequence

ALL_TABS = ["demo", "create", "scan", "examples", "funnel", "batch", "about"]


def visible_tabs(show_batch: bool) -> list[str]:
    """Every tab key, in order; ``batch`` only when it is asked for."""
    if show_batch:
        return list(ALL_TABS)
    return [key for key in ALL_TABS if key != "batch"]


def _resolve(value: Any, visible: Sequence[str]) -> Optional[str]:
    """A visible tab key for ``value`` (a key or a legacy integer index), else None."""
    if isinstance(value, (list, tuple)):
        value = value[0] if value else None
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    if text.isdigit():
        index = int(text)
        if index >= len(ALL_TABS):
            return None
        text = ALL_TABS[index]
    return text if text in visible else None


def initial_tab(params: Mapping, visible: Sequence[str], remembered: Optional[str] = None) -> str:
    """The tab to open: ``_tab``, then ``tab``, then ``remembered``, else ``"demo"``.

    Unknown values, out-of-range indexes and tabs not in ``visible`` are skipped.
    """
    for candidate in (params.get("_tab"), params.get("tab"), remembered):
        key = _resolve(candidate, visible)
        if key is not None:
            return key
    return "demo"
