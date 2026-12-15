"""
Pure helpers for the guided Get Started flow.

Every function takes the session-state mapping as ``state`` (any MutableMapping,
so tests can pass a plain dict) and never imports streamlit.
"""

import re
from typing import Any, List, Mapping, MutableMapping, Sequence, Tuple

GREETING_STEPS = ["theme", "background", "message", "generate"]
FUNNEL_STEPS = ["content", "offer", "branding", "generate"]

_GUIDED_PREFIX = "guided_"
_TAG_RE = re.compile(r"<[^>]+>")


def start_path(state: MutableMapping[str, Any], path: str) -> None:
    """Open a guided path at its first step."""
    state["guided_path"] = path
    state["guided_step"] = 0
    state["guided_generated"] = False


def get_step(state: Mapping[str, Any]) -> int:
    """The current step index, 0 when none is stored."""
    return int(state.get("guided_step", 0))


def go_next(state: MutableMapping[str, Any], total: int) -> None:
    """Move one step forward, never past the last step."""
    state["guided_step"] = max(0, min(get_step(state) + 1, total - 1))
    state["guided_generated"] = False


def go_back(state: MutableMapping[str, Any]) -> None:
    """Move one step back, never before the first step."""
    state["guided_step"] = max(0, get_step(state) - 1)
    state["guided_generated"] = False


def reset_guided(state: MutableMapping[str, Any]) -> None:
    """Delete every guided_ key, leaving all other keys alone."""
    for key in list(state.keys()):
        if isinstance(key, str) and key.startswith(_GUIDED_PREFIX):
            del state[key]


def progress_fraction(step: int, total: int) -> float:
    """Fraction of the flow reached at ``step`` (0-based)."""
    return (step + 1) / total


def strip_html(text: str) -> Tuple[str, bool]:
    """Remove <...> tags; return the clean text and whether anything changed."""
    clean_text = _TAG_RE.sub("", text)
    return clean_text, clean_text != text


def missing_greeting_fields(fields: Mapping[str, Any]) -> List[str]:
    """Names of the required greeting fields that are missing or blank, in order."""
    missing = []
    for name in ("from", "to", "message"):
        value = fields.get(name)
        if value is None or not str(value).strip():
            missing.append(name)
    return missing


def is_http_url(url: str) -> bool:
    """True when ``url`` starts with http:// or https://, in any letter case.

    Schemes are case-insensitive, and phone keyboards often capitalise the
    first letter ("Https://...").
    """
    return isinstance(url, str) and url.strip().lower().startswith(("http://", "https://"))


def missing_funnel_fields(fields: Mapping[str, Any]) -> List[str]:
    """Names of the required funnel fields that are missing or blank, in order.

    A landing_url that isn't an http(s) URL counts as missing.
    """
    missing = []
    for name in ("landing_url", "headline", "offer_text", "cta_text"):
        value = fields.get(name)
        if name == "landing_url":
            if not is_http_url(str(value or "")):
                missing.append(name)
        elif value is None or not str(value).strip():
            missing.append(name)
    return missing


_PREFILL_KEYS = ("from", "to", "message", "url", "theme", "background")


def _param_text(params: Mapping, key: str) -> str:
    """A query value as trimmed text: the first item of a list, "" when absent."""
    value = params.get(key)
    if isinstance(value, (list, tuple)):
        value = value[0] if value else None
    if value is None:
        return ""
    return str(value).strip()


def prefill_from_params(
    state: MutableMapping[str, Any],
    params: Mapping,
    gifs: Sequence[str],
    kept: Sequence[str],
) -> List[str]:
    """Fill the greeting from a shared link's parameters, once, and open Words.

    ``from``, ``to``, ``theme`` and ``message`` (with ``url`` on a new line)
    set their guided_g_ field when present. ``background`` is used when it is a
    gif in ``gifs``, a private name in ``kept`` or an http(s) URL; otherwise it
    is left out and a warning is returned. Later calls do nothing.
    """
    if state.get("guided_prefilled"):
        return []
    values = {key: _param_text(params, key) for key in _PREFILL_KEYS}
    if not any(values.values()):
        return []

    warnings: List[str] = []
    for key, field in (("from", "guided_g_from"), ("to", "guided_g_to"), ("theme", "guided_g_theme")):
        if values[key]:
            state[field] = values[key]
    if values["message"]:
        state["guided_g_message"] = values["message"] + ("\n" + values["url"] if values["url"] else "")
    background = values["background"]
    if background:
        if background in gifs or background in kept or is_http_url(background):
            state["guided_g_background"] = background
        else:
            # Imported here so the module itself stays free of streamlit
            from i18n import get_text as _

            warnings.append(_("guided.flow.background_rejected").format(background=background))
    state["guided_prefilled"] = True
    state["guided_step"] = 2
    return warnings
