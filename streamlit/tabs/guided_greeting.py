"""
Guided greeting path of the Get Started tab.

Each field is stored in its own guided_g_* session key. Widgets use the key
<stored key>_input, start from the stored value, and write their value back
on every run, because Streamlit drops a widget's key when it isn't rendered.
"""

import os

import streamlit as st

from config import THEME_ICONS
from i18n import get_text as _
from utils.demo_data import get_seasonal_demo
from utils.file_utils import get_available_gifs
from utils.wizard import GREETING_STEPS

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _init_fields() -> None:
    """Start the greeting from today's seasonal sample."""
    demo = get_seasonal_demo()
    st.session_state.setdefault("guided_g_theme", demo.theme)
    st.session_state.setdefault("guided_g_from", demo.from_name)
    st.session_state.setdefault("guided_g_to", demo.to_name)
    st.session_state.setdefault("guided_g_message", demo.message)
    st.session_state.setdefault("guided_g_background", "")
    st.session_state.setdefault("guided_g_visible", "")


def _set_theme(theme: str) -> None:
    st.session_state.guided_g_theme = theme


def _render_theme_step() -> None:
    st.subheader(_("guided.steps.theme.title"))
    themes = [t for t in THEME_ICONS if t != "general"]
    cols = st.columns(8)
    for idx, theme in enumerate(themes):
        with cols[idx % 8]:
            st.button(
                THEME_ICONS.get(theme) or theme,
                key=f"guided_theme_{theme}",
                help=theme.replace("_", " ").title(),
                width='stretch',
                type="primary" if st.session_state.get("guided_g_theme") == theme else "secondary",
                on_click=_set_theme,
                args=(theme,),
            )


def _render_background_step() -> None:
    st.subheader(_("guided.steps.background.title"))
    no_background = _("guided.greeting.no_background")
    options = [no_background] + get_available_gifs()
    current = st.session_state.get("guided_g_background", "")
    index = options.index(current) if current in options else 0
    chosen = st.selectbox(
        _("guided.greeting.background_label"),
        options=options,
        index=index,
        key="guided_g_background_select",
    )
    background = "" if chosen == no_background else chosen
    st.session_state.guided_g_background = background
    if background:
        st.image(os.path.join(APP_DIR, "gif", background), caption=background)


def _render_message_step() -> None:
    st.subheader(_("guided.steps.message.title"))


def _render_generate_step() -> None:
    st.subheader(_("guided.steps.generate.title"))


_STEP_RENDERERS = {
    "theme": _render_theme_step,
    "background": _render_background_step,
    "message": _render_message_step,
    "generate": _render_generate_step,
}


def render_step(step: int) -> None:
    """Render one step of the guided greeting (0-based index into GREETING_STEPS)."""
    _init_fields()
    _STEP_RENDERERS[GREETING_STEPS[step]]()
