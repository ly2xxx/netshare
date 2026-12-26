"""
Write a card tab (tab key "demo")
Walks a visitor through writing a card: Occasion, Look, Words, Send.
The steps themselves live in tabs/guided_greeting.py; this file holds the
shell around them (stepper, navigation, the funnel entry).
"""

import streamlit as st

from i18n import get_text as _
from tabs import guided_funnel, guided_greeting
from utils.demo_data import get_seasonal_demo
from utils.file_utils import get_available_backgrounds, get_available_gifs
from utils.stationery import stepper_html
from utils.wizard import (
    FUNNEL_STEPS,
    get_step,
    go_back,
    go_next,
    missing_funnel_fields,
    missing_greeting_fields,
    prefill_from_params,
    reset_guided,
)


_STEP_LABEL_KEYS = {
    "theme": "guided.flow.steps.occasion",
    "background": "guided.flow.steps.look",
    "message": "guided.flow.steps.words",
    "generate": "guided.flow.steps.send",
}


_FUNNEL_LABEL_KEYS = {
    "content": "guided.flow.funnel_steps.content",
    "offer": "guided.flow.funnel_steps.offer",
    "branding": "guided.flow.funnel_steps.branding",
    "generate": "guided.flow.funnel_steps.generate",
}


def _step_labels() -> list[str]:
    """Translated step names, in guided_greeting.GREETING_STEPS order."""
    return [_(_STEP_LABEL_KEYS[step]) for step in guided_greeting.GREETING_STEPS]


def _funnel_step_labels() -> list[str]:
    """Translated funnel step names, in FUNNEL_STEPS order."""
    return [_(_FUNNEL_LABEL_KEYS[step]) for step in FUNNEL_STEPS]


def _on_funnel() -> bool:
    return st.session_state.get("guided_path") == "funnel"


def _start_greeting() -> None:
    st.session_state["guided_path"] = "greeting"
    st.session_state["guided_step"] = 0
    st.session_state["guided_generated"] = False


def _start_funnel() -> None:
    st.session_state["guided_path"] = "funnel"
    st.session_state["guided_step"] = 0
    st.session_state["guided_generated"] = False


def _missing_words() -> list[str]:
    """The Words step's required fields that are still blank."""
    return missing_greeting_fields({
        "from": st.session_state.get("guided_g_from", ""),
        "to": st.session_state.get("guided_g_to", ""),
        "message": st.session_state.get("guided_g_message", ""),
    })


def _missing_funnel_fields(step: int) -> list[str]:
    """The funnel step's required fields that are still blank or invalid."""
    fields = {
        "landing_url": st.session_state.get("guided_f_landing_url", ""),
        "headline": st.session_state.get("guided_f_headline", ""),
        "offer_text": st.session_state.get("guided_f_offer_text", ""),
        "cta_text": st.session_state.get("guided_f_cta_text", ""),
    }
    return [
        name for name in missing_funnel_fields(fields)
        if (step == 0 and name == "landing_url") or (step == 1 and name != "landing_url")
    ]


def _can_go_next() -> bool:
    """Next waits for the current step's required fields: Words on the card path,
    Content and Offer on the funnel path."""
    step = get_step(st.session_state)
    if _on_funnel():
        return not _missing_funnel_fields(step)
    if step == 2:
        return not _missing_words() and guided_greeting.message_fits()
    return True


def _start_over() -> None:
    """Clear every guided_ field and go back to step 1 of the same path.

    A shared link is not applied again, and the card restarts from the
    seasonal sample."""
    path = st.session_state.get("guided_path") or "greeting"
    prefilled = st.session_state.get("guided_prefilled", False)
    reset_guided(st.session_state)
    st.session_state["guided_path"] = path
    st.session_state["guided_step"] = 0
    st.session_state["guided_generated"] = False
    if prefilled:
        st.session_state["guided_prefilled"] = True
    if path == "greeting":
        st.session_state["guided_g_from"] = get_seasonal_demo().from_name


def _render_navigation(step: int) -> None:
    """Back on the left, "Next: <step>" on the right, Start over below."""
    labels = _funnel_step_labels() if _on_funnel() else _step_labels()
    total = len(labels)
    back_col, next_col = st.columns([1, 1])
    with back_col:
        if step > 0:
            st.button(
                _("guided.flow.back"),
                key="guided_back_btn",
                width="stretch",
                on_click=go_back,
                args=(st.session_state,),
            )
    with next_col:
        if step < total - 1:
            st.button(
                _("guided.flow.next", step=labels[step + 1]),
                key="guided_next_btn",
                type="primary",
                width="stretch",
                disabled=not _can_go_next(),
                on_click=go_next,
                args=(st.session_state, total),
            )
    st.button(
        _("guided.flow.start_over"),
        key="guided_start_over_btn",
        type="tertiary",
        on_click=_start_over,
    )


def _render_funnel_path() -> None:
    """The guided marketing funnel, with the same stepper and navigation as the card."""
    step = get_step(st.session_state)
    st.markdown(stepper_html(_funnel_step_labels(), step), unsafe_allow_html=True)
    guided_funnel.render_step(step)

    missing = _missing_funnel_fields(step)
    if missing:
        st.warning(_("guided.missing_fields", fields=", ".join(missing)))

    st.divider()
    _render_navigation(step)


def render() -> None:
    """Write a card: open straight into the four steps; the funnel is one click away."""
    st.title(_("guided.header"))
    st.caption(_("guided.flow.subtitle"))

    if not st.session_state.get("guided_path"):
        _start_greeting()
    if st.session_state.get("guided_path") == "greeting":
        # A shared link (?from=...&message=...) fills the card once and opens Words
        for warning in prefill_from_params(
            st.session_state, st.query_params, get_available_gifs(), get_available_backgrounds()
        ):
            st.warning(warning)

    if st.session_state.get("guided_path") == "funnel":
        _render_funnel_path()
        st.button(
            _("guided.flow.back_to_greeting"),
            key="guided_choose_greeting_btn",
            type="tertiary",
            on_click=_start_greeting,
        )
        return

    step = get_step(st.session_state)
    st.markdown(stepper_html(_step_labels(), step), unsafe_allow_html=True)
    guided_greeting.render_step(step)

    if step == 2:
        missing = _missing_words()
        if missing:
            st.warning(_("guided.missing_fields", fields=", ".join(missing)))

    st.divider()
    _render_navigation(step)
    st.button(
        _("guided.flow.funnel_entry"),
        key="guided_choose_funnel_btn",
        type="tertiary",
        on_click=_start_funnel,
    )
