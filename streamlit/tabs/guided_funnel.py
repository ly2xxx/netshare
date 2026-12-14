"""
Guided marketing funnel path of the Get Started tab.

Each field is stored in its own guided_f_* session key. Widgets use the key
<stored key>_input, start from the stored value, and write their value back
on every run, because Streamlit drops a widget's key when it isn't rendered.
The result is drawn by the Marketing Funnel tab's own render_funnel_result.
"""

import streamlit as st

from i18n import get_text as _
from tabs.funnel_tab import render_funnel_result, theme_options
from utils.video_utils import validate_video_url
from utils.wizard import FUNNEL_STEPS

_DEFAULTS = {
    "guided_f_video_url": "",
    "guided_f_landing_url": "",
    "guided_f_headline": "🎁 EXCLUSIVE OFFER",
    "guided_f_offer_text": "",
    "guided_f_cta_text": "Shop Now →",
    "guided_f_promo_code": "",
    "guided_f_urgency": "",
    "guided_f_brand": "",
    "guided_f_theme": "fireworks",
    "guided_f_visible": "",
}


def _init_fields() -> None:
    for key, value in _DEFAULTS.items():
        st.session_state.setdefault(key, value)


def _mark_generated() -> None:
    st.session_state.guided_generated = True


def _text_input(label_key: str, stored_key: str, **kwargs) -> None:
    """A text input bound to a stored guided_f_* key."""
    value = st.text_input(
        _(label_key),
        value=st.session_state.get(stored_key, _DEFAULTS[stored_key]),
        key=f"{stored_key}_input",
        **kwargs,
    )
    st.session_state[stored_key] = value


def _render_content_step() -> None:
    st.subheader(_("guided.funnel.content_title"))
    _text_input("guided.funnel.video_url", "guided_f_video_url",
                placeholder="https://youtube.com/watch?v=...")
    video_url = st.session_state.get("guided_f_video_url", "")
    if video_url.strip():
        is_valid, video_type, error_msg = validate_video_url(video_url)
        if is_valid:
            st.success(_("guided.funnel.video_valid", video_type=video_type))
        else:
            st.warning(_("guided.funnel.video_invalid", error=error_msg or ""))
    _text_input("guided.funnel.landing_url", "guided_f_landing_url",
                placeholder="https://yoursite.com/offer")


def _render_offer_step() -> None:
    st.subheader(_("guided.funnel.offer_title"))
    _text_input("guided.funnel.headline", "guided_f_headline")
    offer = st.text_area(
        _("guided.funnel.offer_text"),
        value=st.session_state.get("guided_f_offer_text", ""),
        height=100,
        key="guided_f_offer_text_input",
    )
    st.session_state.guided_f_offer_text = offer
    _text_input("guided.funnel.cta_text", "guided_f_cta_text")
    _text_input("guided.funnel.promo_code", "guided_f_promo_code")
    _text_input("guided.funnel.urgency", "guided_f_urgency")


def _render_branding_step() -> None:
    st.subheader(_("guided.funnel.branding_title"))
    _text_input("guided.funnel.brand", "guided_f_brand")
    themes = list(theme_options)
    current = st.session_state.get("guided_f_theme", "fireworks")
    theme = st.selectbox(
        _("guided.funnel.theme"),
        options=themes,
        index=themes.index(current) if current in themes else 0,
        format_func=theme_options.get,
        key="guided_f_theme_input",
    )
    st.session_state.guided_f_theme = theme
    _text_input("guided.funnel.visible", "guided_f_visible")


def _render_generate_step() -> None:
    st.subheader(_("guided.funnel.generate_title"))
    get = st.session_state.get
    st.write(_(
        "guided.funnel.summary",
        landing_url=get("guided_f_landing_url", ""),
        headline=get("guided_f_headline", ""),
        offer_text=get("guided_f_offer_text", ""),
        cta_text=get("guided_f_cta_text", ""),
        brand=get("guided_f_brand", ""),
        theme=get("guided_f_theme", "fireworks"),
        promo_code=get("guided_f_promo_code", ""),
        urgency=get("guided_f_urgency", ""),
    ))

    if not get("guided_generated", False):
        st.info(_("guided.funnel.not_generated"))
        st.button(
            _("guided.funnel.generate_button"),
            key="guided_generate_btn",
            type="primary",
            on_click=_mark_generated,
        )
        return

    funnel_data = {
        "brand": get("guided_f_brand", ""),
        "theme": get("guided_f_theme", "fireworks"),
        "video_url": get("guided_f_video_url", ""),
        "offer_text": get("guided_f_offer_text", ""),
        "headline": get("guided_f_headline", ""),
        "cta_text": get("guided_f_cta_text", ""),
        "landing_url": get("guided_f_landing_url", ""),
        "promo_code": get("guided_f_promo_code", ""),
        "urgency": get("guided_f_urgency", ""),
    }
    render_funnel_result(funnel_data, get("guided_f_visible", ""))


_STEP_RENDERERS = {
    "content": _render_content_step,
    "offer": _render_offer_step,
    "branding": _render_branding_step,
    "generate": _render_generate_step,
}


def render_step(step: int) -> None:
    """Render one step of the guided funnel (0-based index into FUNNEL_STEPS)."""
    _init_fields()
    _STEP_RENDERERS[FUNNEL_STEPS[step]]()
