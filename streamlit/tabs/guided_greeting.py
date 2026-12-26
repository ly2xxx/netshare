"""
Guided greeting path of the Get Started tab.

Each field is stored in its own guided_g_* session key. Widgets use the key
<stored key>_input, start from the stored value, and write their value back
on every run, because Streamlit drops a widget's key when it isn't rendered.
"""

import os
from datetime import date, datetime

import streamlit as st

from config import THEME_ICONS
from i18n import get_text as _
from qr.display import display_greeting_letter
from tabs import components
from utils.demo_data import get_seasonal_demo
from utils.download_tracker import log_download
from utils.stamp_image import stamp_png
from utils.file_utils import get_available_backgrounds, get_available_gifs
from utils.stationery import card_html, stamp_html
from utils.wizard import GREETING_STEPS, is_http_url, strip_html

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _init_fields() -> None:
    """Start the greeting from today's seasonal sample."""
    demo = get_seasonal_demo()
    st.session_state.setdefault("guided_g_theme", "general")
    st.session_state.setdefault("guided_g_from", demo.from_name)
    st.session_state.setdefault("guided_g_to", demo.to_name)
    st.session_state.setdefault("guided_g_message", demo.message)
    st.session_state.setdefault("guided_g_background", "")
    st.session_state.setdefault("guided_g_visible", "")
    st.session_state.setdefault("guided_g_text_y", 0)
    st.session_state.setdefault("guided_g_text_align", "left")
    st.session_state.setdefault("guided_g_text_size", 100)
    st.session_state.setdefault("guided_g_text_font", "clean")
    st.session_state.setdefault("guided_g_text_bold", False)
    st.session_state.setdefault("guided_g_text_italic", False)


def _set_theme(theme: str) -> None:
    st.session_state.guided_g_theme = theme


def _theme_name_key(theme: str) -> str:
    """Translation key of a theme's display name (emoji included)."""
    return "components.themes.burn" if theme == "burn_after_read" else f"components.themes.{theme}"


def _render_theme_step() -> None:
    """Occasion: "No theme" first, then one tile per theme, five to a row; the chosen one is primary."""
    st.subheader(_("guided.steps.theme.title"))
    current = st.session_state.get("guided_g_theme", "general")
    themes = ["general"] + [theme for theme in THEME_ICONS if theme != "general"]
    for start in range(0, len(themes), 5):
        cols = st.columns(5)
        for col, theme in zip(cols, themes[start:start + 5]):
            with col:
                # The translated name already starts with the theme's icon
                if theme == "general":
                    label = _("guided.theme.none")
                    help_text = _("guided.theme.none_help")
                else:
                    label = _(_theme_name_key(theme))
                    help_text = _("guided.greeting.theme_help", theme=theme.replace("_", " ").title())
                st.button(
                    label,
                    key=f"guided_theme_{theme}",
                    help=help_text,
                    width='stretch',
                    type="primary" if theme == current else "secondary",
                    on_click=_set_theme,
                    args=(theme,),
                )


def _render_stored_card_preview() -> None:
    _render_greeting_card_preview(
        st.session_state.get("guided_g_from", ""),
        st.session_state.get("guided_g_to", ""),
        st.session_state.get("guided_g_message", ""),
        st.session_state.get("guided_g_theme", "general"),
    )


def _background_none_label() -> str:
    return _("guided.greeting.no_background")


def _background_video_label() -> str:
    return _("guided.flow.use_video_link")


def _on_background_select_change() -> None:
    """Store the background only when the person picks one, so a video link or a
    private background that came from a shared link survives a visit to Look."""
    chosen = st.session_state.get("guided_g_background_select")
    if chosen == _background_video_label():
        return  # the link box below decides
    st.session_state.guided_g_background = "" if chosen == _background_none_label() else chosen


def _is_private_background(value: str) -> bool:
    """A background from the private keep/ folder that is not also a public gif."""
    return bool(value) and value in get_available_backgrounds() and value not in get_available_gifs()


def _background_link_rejected(value: str) -> bool:
    """An http(s) background that check_background_url refuses."""
    return is_http_url(value) and components.check_background_url(value)[0] == "invalid"


def _render_background_step() -> None:
    """Look: the background choice and its preview, with the card beside them."""
    st.subheader(_("guided.steps.background.title"))
    form_col, preview_col = st.columns([1, 1])
    with form_col:
        none_label, video_label = _background_none_label(), _background_video_label()
        gifs = get_available_gifs()
        options = [none_label] + gifs + [video_label]
        stored = st.session_state.get("guided_g_background", "")
        if stored in gifs:
            index = options.index(stored)
        elif is_http_url(stored):
            index = len(options) - 1
        else:
            index = 0  # no background, or a private one from a shared link
        chosen = st.selectbox(
            _("guided.greeting.background_label"),
            options=options,
            index=index,
            key="guided_g_background_select",
            on_change=_on_background_select_change,
        )
        if _is_private_background(stored):
            # Shown as "No background" above, but the card keeps it until another is picked
            st.caption(f'{_("guided.background.private_named")} {stored}')
        if chosen == video_label:
            url = st.text_input(
                _("guided.flow.video_url"),
                value=stored if is_http_url(stored) else "",
                key="guided_g_video_url_input",
            )
            status, message = components.check_background_url(url)
            if status == "valid":
                st.session_state.guided_g_background = url.strip()
                st.success(message)
            elif status == "invalid":
                st.warning(message)
        elif stored in gifs:
            st.image(os.path.join(APP_DIR, "gif", stored), caption=stored)
    with preview_col:
        _render_stored_card_preview()


def _render_greeting_card_preview(from_name: str, to_name: str, message: str, theme: str) -> None:
    """The card as the recipient will read it (card_html escapes every value)."""
    emoji = THEME_ICONS.get(theme) or "✉️"
    st.markdown(card_html(from_name, to_name, message, emoji), unsafe_allow_html=True)


def _strip_message_html() -> None:
    """on_change for the message box: strip HTML in the box itself, flag the warning."""
    raw = st.session_state.get("guided_g_message_input", "")
    clean, changed = strip_html(raw)
    st.session_state.guided_g_message = clean
    if changed:
        st.session_state.guided_g_message_input = clean
        st.session_state.guided_g_html_removed = True


def message_fits() -> bool:
    """Whether the card as stored so far fits a QR code."""
    background = st.session_state.get("guided_g_background", "")
    return components.greeting_fits(
        st.session_state.get("guided_g_from", ""),
        st.session_state.get("guided_g_to", ""),
        st.session_state.get("guided_g_message", "") or "",
        st.session_state.get("guided_g_theme", "general"),
        background="" if _background_link_rejected(background) else background,
    )


def _render_message_step() -> None:
    """Words: the form on the left, the card on the right, and a length counter."""
    st.subheader(_("guided.steps.message.title"))
    form_col, preview_col = st.columns([1, 1])
    with form_col:
        from_value = st.text_input(
            _("guided.greeting.from"),
            value=st.session_state.get("guided_g_from", ""),
            key="guided_g_from_input",
        )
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
            height=120,
            key="guided_g_message_input",
            on_change=_strip_message_html,
        )
        if st.session_state.pop("guided_g_html_removed", False):
            st.warning(_("guided.greeting.html_removed"))
        st.session_state.guided_g_message = message_value
        count = len(st.session_state.get("guided_g_message", "") or "")
        st.caption(_("guided.flow.counter", count=count))
        if not message_fits():
            st.warning(_("guided.flow.too_long"))

        visible_value = st.text_input(
            _("guided.greeting.visible_label"),
            value=st.session_state.get("guided_g_visible", ""),
            key="guided_g_visible_input",
        )
        st.session_state.guided_g_visible = visible_value
    with preview_col:
        _render_stored_card_preview()


def _mark_generated() -> None:
    st.session_state.guided_generated = True


def _render_stamp_download(png_bytes: bytes, to_name: str, date_text: str) -> None:
    """The stamp as a PNG, under the QR download; left out if the code can't be read."""
    try:
        stamp = stamp_png(png_bytes, to_name, date_text)
    except ValueError:
        return
    st.download_button(
        _("guided.flow.download_stamp"),
        data=stamp,
        file_name="qr-greeting-stamp.png",
        mime="image/png",
        key="guided_download_stamp_btn",
        type="secondary",
        width="stretch",
        on_click=log_download,
        args=("qr-greeting-stamp.png",),
    )


def _render_generate_step() -> None:
    """Send: the code as a stamp beside the letter, then the settings, closed."""
    st.subheader(_("guided.steps.generate.title"))

    from_name = st.session_state.get("guided_g_from", "")
    to_name = st.session_state.get("guided_g_to", "")
    message = st.session_state.get("guided_g_message", "")
    theme = st.session_state.get("guided_g_theme", "general")
    stored_background = st.session_state.get("guided_g_background", "")
    visible_message = st.session_state.get("guided_g_visible", "")
    # A link that fails the check (for example one that came in a shared URL)
    # is left out rather than built into the card
    rejected = _background_link_rejected(stored_background)
    background = "" if rejected else stored_background
    if rejected:
        st.warning(_("guided.background.invalid_link_ignored"))

    # The code and its downloads come first; the settings under them run before
    # the slot is filled, so a change shows in it straight away
    result = st.container()
    with st.expander(_("guided.flow.adjust")):
        st.checkbox(_("guided.flow.all_sides"), key="guided_g_all_sides_input")
        # How big the words are and how they look, on every card
        text_size = st.slider(
            _("guided.flow.text.size"),
            min_value=80,
            max_value=160,
            value=st.session_state.get("guided_g_text_size", 100),
            step=10,
            format="%d%%",
            key="guided_g_text_size_input",
        )
        font_labels = {
            "clean": _("guided.flow.text.font_clean"),
            "classic": _("guided.flow.text.font_classic"),
            "handwritten": _("guided.flow.text.font_handwritten"),
        }
        text_font = st.segmented_control(
            _("guided.flow.text.font"),
            options=["clean", "classic", "handwritten"],
            default=st.session_state.get("guided_g_text_font", "clean"),
            required=True,
            format_func=lambda value: font_labels[value],
            key="guided_g_text_font_input",
        )
        emphasis_labels = {
            "bold": _("guided.flow.text.bold"),
            "italic": _("guided.flow.text.italic"),
        }
        emphasis = st.segmented_control(
            _("guided.flow.text.emphasis"),
            options=["bold", "italic"],
            selection_mode="multi",
            default=[name for name in ("bold", "italic")
                     if st.session_state.get(f"guided_g_text_{name}", False)],
            format_func=lambda value: emphasis_labels[value],
            key="guided_g_text_emphasis_input",
        )
        # Where the message sits on a background letter (a plain letter has no picture to avoid)
        text_y = 0
        text_align = "left"
        if background:
            text_y = st.slider(
                _("guided.flow.position.label"),
                min_value=0,
                max_value=100,
                value=st.session_state.get("guided_g_text_y", 0),
                step=5,
                key="guided_g_text_y_input",
                help=_("guided.flow.position.help"),
            )
            align_labels = {
                "left": _("guided.flow.position.align_left"),
                "center": _("guided.flow.position.align_center"),
                "right": _("guided.flow.position.align_right"),
            }
            text_align = st.segmented_control(
                _("guided.flow.position.align"),
                options=["left", "center", "right"],
                default=st.session_state.get("guided_g_text_align", "left"),
                required=True,
                format_func=lambda value: align_labels[value],
                key="guided_g_text_align_input",
            )
            if text_align is None:
                text_align = "left"
            st.session_state.guided_g_text_y = int(text_y)
            st.session_state.guided_g_text_align = text_align
    st.session_state.guided_g_text_size = int(text_size)
    st.session_state.guided_g_text_font = str(text_font or "clean")
    st.session_state.guided_g_text_bold = "bold" in (emphasis or [])
    st.session_state.guided_g_text_italic = "italic" in (emphasis or [])
    # Only what differs from the default goes into the link and the letter
    text_style = {}
    if st.session_state.guided_g_text_size != 100:
        text_style["text_size"] = st.session_state.guided_g_text_size
    if st.session_state.guided_g_text_font != "clean":
        text_style["text_font"] = st.session_state.guided_g_text_font
    if st.session_state.guided_g_text_bold:
        text_style["text_bold"] = True
    if st.session_state.guided_g_text_italic:
        text_style["text_italic"] = True
    # Only a background letter carries a position; a plain card's link and letter stay as before
    # Left is the default, so it is left out like any other default
    position = {"text_y": text_y} if background else {}
    if background and text_align != "left":
        position["text_align"] = text_align
    if not components.greeting_fits(
        from_name, to_name, message, theme, background=background, **position, **text_style,
    ):
        with result:
            st.warning(_("guided.flow.too_long"))
        return
    url, png_bytes, _stats = components.build_greeting_qr(
        from_name, to_name, message, theme,
        background=background, visible_message=visible_message,
        all_sides=bool(st.session_state.get("guided_g_all_sides_input", False)),
        **position,
        **text_style,
    )
    _mark_generated()
    emoji = THEME_ICONS.get(theme) or "✉️"
    date_text = date.today().isoformat()
    filename = "qr-greeting.png"

    with result:
        stamp_col, letter_col = st.columns([1, 1])
        with stamp_col:
            st.markdown(stamp_html(png_bytes, to_name, emoji, date_text), unsafe_allow_html=True)
            st.download_button(
                _("guided.flow.download"),
                data=png_bytes,
                file_name=filename,
                mime="image/png",
                key="guided_download_btn",
                type="primary",
                width="stretch",
                on_click=log_download,
                args=(filename,),
            )
            _render_stamp_download(png_bytes, to_name, date_text)
        with letter_col:
            display_greeting_letter({
                "to": to_name,
                "from": from_name,
                "message": message,
                "theme": theme,
                "background": background,
                "created": datetime.now().strftime("%Y-%m-%d"),
                **position,
                **text_style,
            })

    st.code(url, language=None)
    st.caption(_("guided.flow.phone_tip"))
    st.link_button(_("common.buttons.buy_coffee"), "https://www.paypal.com/ncp/payment/NUQG396UTFRMG")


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
