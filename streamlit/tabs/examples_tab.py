"""
Examples Tab
Seven sample greetings: each opens to its letter (with its background) beside
its QR stamp and a download that plays back through Scan QR Code.
"""

from datetime import date

import streamlit as st

from config import THEME_ICONS
from i18n import get_text as _
from qr.display import display_greeting_letter
from tabs.components import build_greeting_qr
from utils.download_tracker import log_download
from utils.stamp_image import stamp_png
from utils.stationery import stamp_html

# The examples, in order. Text fields are translation keys, read at render time;
# backgrounds come from the app's own gif/ and keep/ pool (marketing keeps its video link).
EXAMPLES: tuple[dict, ...] = (
    {
        "key": "christmas",
        "title": "examples_tab.christmas.title",
        "from": "examples_tab.christmas.from",
        "to": "examples_tab.christmas.to",
        "message": "examples_tab.christmas.message",
        "theme": "snowflake",
        "background": "Christmas-Animation1.gif",
        "all_sides": False,
    },
    {
        "key": "newyear",
        "title": "examples_tab.newyear.title",
        "from": "examples_tab.newyear.from",
        "to": "examples_tab.newyear.to",
        "message": "examples_tab.newyear.message",
        "theme": "fireworks",
        "background": "NewYear-Animation2.gif",
        "all_sides": False,
    },
    {
        "key": "wedding",
        "title": "examples_tab.wedding.title",
        "from": "examples_tab.wedding.from",
        "to": "examples_tab.wedding.to",
        "message": "examples_tab.wedding.message",
        "theme": "champagne",
        "background": "letter-background-design-01.jpg",
        "all_sides": False,
    },
    {
        "key": "farewell",
        "title": "examples_tab.farewell.title",
        "from": "examples_tab.farewell.from",
        "to": "examples_tab.farewell.to",
        "message": "examples_tab.farewell.message",
        "visible_message": "examples_tab.farewell.visible_message",
        "theme": "farewell",
        "background": "Valentine-Animation2.jpg",
        "all_sides": False,
    },
    {
        "key": "valentine",
        "title": "examples_tab.valentine.title",
        "from": "examples_tab.valentine.from",
        "to": "examples_tab.valentine.to",
        "message": "examples_tab.valentine.message",
        "visible_message": "examples_tab.valentine.visible_message",
        "theme": "valentine",
        "background": "Valentine-Animation1.jpg",
        "all_sides": False,
    },
    {
        "key": "marketing",
        "title": "examples_tab.marketing.title",
        "from": "examples_tab.marketing.from",
        "to": "examples_tab.marketing.to",
        "message": "examples_tab.marketing.message",
        "visible_message": "examples_tab.marketing.visible_message",
        "theme": "lights",
        "background": "https://youtu.be/dQw4w9WgXcQ",
        "all_sides": False,
    },
    {
        "key": "mission",
        "title": "examples_tab.mission.title",
        "from": "examples_tab.mission.from",
        "to": "examples_tab.mission.to",
        "message": "examples_tab.mission.message",
        "visible_message": "examples_tab.mission.visible_message",
        "theme": "burn_after_read",
        "background": "",
        "all_sides": True,
    },
)


def _render_example_stamp_download(key: str, png_bytes: bytes, to_name: str, date_text: str) -> None:
    """The example's stamp as a PNG; left out if the code can't be read."""
    try:
        stamp = stamp_png(png_bytes, to_name, date_text)
    except ValueError:
        return
    file_name = f"example-{key}-stamp.png"
    st.download_button(
        _("examples_tab.download_stamp"),
        data=stamp,
        file_name=file_name,
        mime="image/png",
        key=f"examples_download_stamp_{key}",
        type="secondary",
        on_click=log_download,
        args=(file_name,),
    )


def render() -> None:
    """The examples, each built only while its expander is open."""
    st.title(_("examples_tab.header"))
    st.write(_("examples_tab.intro"))
    today = date.today().isoformat()

    for example in EXAMPLES:
        key = example["key"]
        with st.expander(
            _(example["title"]),
            key=f"examples_open_{key}",
            on_change="rerun",
        ) as expander:
            # app.py renders every tab on every rerun and backgrounds are
            # embedded, so a closed example builds nothing
            if not expander.open:
                continue

            from_name = _(example["from"])
            to_name = _(example["to"])
            message = _(example["message"])
            visible_message = (
                _(example["visible_message"])
                if "visible_message" in example
                else ""
            )
            theme = example["theme"]
            background = example["background"]

            _url, png, _stats = build_greeting_qr(
                from_name=from_name,
                to_name=to_name,
                message=message,
                theme=theme,
                background=background,
                visible_message=visible_message,
                all_sides=example["all_sides"],
            )

            left, right = st.columns([1, 1])

            with left:
                display_greeting_letter(
                    {
                        "to": to_name,
                        "from": from_name,
                        "message": message,
                        "theme": theme,
                        "background": background,
                        "created": today,
                    }
                )

            with right:
                emoji = THEME_ICONS.get(theme) or "✉️"
                st.markdown(
                    stamp_html(png, to_name, emoji, today),
                    unsafe_allow_html=True,
                )
                file_name = f"example-{key}.png"
                st.download_button(
                    _("examples_tab.download"),
                    data=png,
                    file_name=file_name,
                    mime="image/png",
                    key=f"examples_download_{key}",
                    type="secondary",
                    on_click=log_download,
                    args=(file_name,),
                )
                _render_example_stamp_download(key, png, to_name, today)
                st.caption(_("examples_tab.scan_tip"))
