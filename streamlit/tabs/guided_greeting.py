"""
Guided greeting path of the Get Started tab.

Each field is stored in its own guided_g_* session key. Widgets use the key
<stored key>_input, start from the stored value, and write their value back
on every run, because Streamlit drops a widget's key when it isn't rendered.
"""

import html
import os
from datetime import datetime

import streamlit as st

from config import THEME_ICONS
from i18n import get_text as _
from qr.display import display_greeting_letter
from tabs.components import render_qr_generation_flow
from utils.demo_data import get_seasonal_demo
from utils.file_utils import get_available_gifs
from utils.wizard import GREETING_STEPS, missing_greeting_fields, strip_html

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
                help=_("guided.greeting.theme_help", theme=theme.replace("_", " ").title()),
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


def _render_greeting_card_preview(from_name: str, to_name: str, message: str, theme: str) -> None:
    """Live card preview, in the same style as the Create Greeting tab."""
    theme_emoji = THEME_ICONS.get(theme) or "🎁"
    safe_from = html.escape(from_name)
    safe_to = html.escape(to_name)
    st.markdown(f"""
<div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 20px; color: white; box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4); max-width: 600px; margin: 0 auto;">
    <div style="text-align: center; margin-bottom: 20px;">
        <div style="font-size: 3em; margin-bottom: 10px;">{theme_emoji}</div>
    </div>
    <div style="background: rgba(255,255,255,0.95); color: #333; padding: 25px; border-radius: 15px; position: relative;">
        <p style="margin: 5px 0 0 0; font-weight: 600; font-size: 1.1em;">{_("guided.greeting.from")}: {safe_from}</p>
        <p style="margin: 5px 0 20px 0; font-weight: 600; font-size: 1.1em;">{_("guided.greeting.to")}: {safe_to}</p>
        <p style="font-family: Georgia, serif; font-size: 1.15em; line-height: 1.6; color: #444; font-style: italic; margin: 0;">"{message}"</p>
    </div>
</div>
""", unsafe_allow_html=True)


def _strip_message_html() -> None:
    """on_change for the message box: strip HTML in the box itself, flag the warning."""
    raw = st.session_state.get("guided_g_message_input", "")
    clean, changed = strip_html(raw)
    st.session_state.guided_g_message = clean
    if changed:
        st.session_state.guided_g_message_input = clean
        st.session_state.guided_g_html_removed = True


def _render_message_step() -> None:
    st.subheader(_("guided.steps.message.title"))

    col1, col2 = st.columns(2)
    with col1:
        from_value = st.text_input(
            _("guided.greeting.from"),
            value=st.session_state.get("guided_g_from", ""),
            key="guided_g_from_input",
        )
    with col2:
        to_value = st.text_input(
            _("guided.greeting.to"),
            value=st.session_state.get("guided_g_to", ""),
            key="guided_g_to_input",
        )
    st.session_state.guided_g_from = from_value
    st.session_state.guided_g_to = to_value

    message_value = st.text_area(
        _("guided.greeting.message"),
        value=st.session_state.get("guided_g_message", ""),
        height=100,
        key="guided_g_message_input",
        on_change=_strip_message_html,
    )
    if st.session_state.pop("guided_g_html_removed", False):
        st.warning(_("guided.greeting.html_removed"))
    st.session_state.guided_g_message = message_value

    visible_value = st.text_input(
        _("guided.greeting.visible_label"),
        value=st.session_state.get("guided_g_visible", ""),
        key="guided_g_visible_input",
    )
    st.session_state.guided_g_visible = visible_value

    missing = missing_greeting_fields({
        "from": st.session_state.guided_g_from,
        "to": st.session_state.guided_g_to,
        "message": st.session_state.guided_g_message,
    })
    if missing:
        st.warning(_("guided.missing_fields", fields=", ".join(missing)))

    _render_greeting_card_preview(
        st.session_state.guided_g_from,
        st.session_state.guided_g_to,
        st.session_state.guided_g_message,
        st.session_state.guided_g_theme,
    )


def _mark_generated() -> None:
    st.session_state.guided_generated = True


def _render_generate_step() -> None:
    st.subheader(_("guided.steps.generate.title"))

    from_name = st.session_state.get("guided_g_from", "")
    to_name = st.session_state.get("guided_g_to", "")
    message = st.session_state.get("guided_g_message", "")
    theme = st.session_state.get("guided_g_theme", "")
    background = st.session_state.get("guided_g_background", "")
    visible_message = st.session_state.get("guided_g_visible", "")

    st.write(_(
        "guided.generate.summary",
        from_name=from_name,
        to_name=to_name,
        theme=theme,
        background=background or _("guided.greeting.no_background"),
    ))

    if not st.session_state.get("guided_generated", False):
        st.info(_("guided.generate.not_generated"))
        st.button(
            _("guided.generate.button"),
            key="guided_generate_btn",
            type="primary",
            on_click=_mark_generated,
        )
        return

    col1, col2 = st.columns(2)
    with col1:
        render_qr_generation_flow(
            from_name=from_name,
            to_name=to_name,
            message=message,
            theme=theme,
            background=background,
            visible_message=visible_message,
        )
    with col2:
        display_greeting_letter({
            "to": to_name,
            "from": from_name,
            "message": message,
            "theme": theme,
            "background": background,
            "created": datetime.now().strftime("%Y-%m-%d"),
        })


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
