"""
Write a card tab (tab key "demo")
Walks a visitor through writing a card: Occasion, Look, Words, Send.
The steps themselves live in tabs/guided_greeting.py; this file holds the
shell around them (stepper, navigation, the funnel entry).
"""

import streamlit as st

from i18n import get_text as _
from tabs import guided_funnel, guided_greeting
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
    progress_fraction,
    reset_guided,
)


_STEP_LABEL_KEYS = {
    "theme": "guided.flow.steps.occasion",
    "background": "guided.flow.steps.look",
    "message": "guided.flow.steps.words",
    "generate": "guided.flow.steps.send",
}


def _step_labels() -> list[str]:
    """Translated step names, in guided_greeting.GREETING_STEPS order."""
    return [_(_STEP_LABEL_KEYS[step]) for step in guided_greeting.GREETING_STEPS]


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


def _can_go_next() -> bool:
    """Next is blocked only on Words, until from, to and message are filled in."""
    if get_step(st.session_state) == 2:
        return not _missing_words()
    return True


def _render_navigation(step: int) -> None:
    """Back on the left, "Next: <step>" on the right, Start over below."""
    total = len(guided_greeting.GREETING_STEPS)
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
                _("guided.flow.next", step=_step_labels()[step + 1]),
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
        on_click=reset_guided,
        args=(st.session_state,),
    )


def _render_funnel_path() -> None:
    """The guided marketing funnel: one step at a time with Back / Next / Start over."""
    steps = FUNNEL_STEPS
    step = get_step(st.session_state)
    st.progress(progress_fraction(step, len(steps)))
    st.caption(_("guided.progress", step=step + 1, total=len(steps)))

    guided_funnel.render_step(step)

    fields = {
        "landing_url": st.session_state.get("guided_f_landing_url", ""),
        "headline": st.session_state.get("guided_f_headline", ""),
        "offer_text": st.session_state.get("guided_f_offer_text", ""),
        "cta_text": st.session_state.get("guided_f_cta_text", ""),
    }
    missing_funnel = [
        name for name in missing_funnel_fields(fields)
        if (step == 0 and name == "landing_url") or (step == 1 and name != "landing_url")
    ]
    if missing_funnel:
        st.warning(_("guided.missing_fields", fields=", ".join(missing_funnel)))

    st.divider()
    col_back, col_next, col_reset = st.columns(3)
    with col_back:
        if step > 0:
            st.button(
                _("guided.buttons.back"),
                key="guided_back_btn",
                width='stretch',
                on_click=go_back,
                args=(st.session_state,),
            )
    with col_next:
        if step < len(steps) - 1:
            st.button(
                _("guided.buttons.next"),
                key="guided_next_btn",
                type="primary",
                width='stretch',
                disabled=bool(missing_funnel),
                on_click=go_next,
                args=(st.session_state, len(steps)),
            )
    with col_reset:
        st.button(
            _("guided.buttons.start_over"),
            key="guided_start_over_btn",
            width='stretch',
            on_click=reset_guided,
            args=(st.session_state,),
        )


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
