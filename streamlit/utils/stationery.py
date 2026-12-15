"""HTML for the airmail stationery: the step bar, the card and the QR stamp.

Pure functions that return strings, styled by the qg- rules in config.CSS_STYLES.
Every value is escaped here. No streamlit import.
"""
import base64
from typing import Sequence

from utils.safe_html import escape_text


def stepper_html(labels: Sequence[str], current: int) -> str:
    """An <ol class="qg-steps">: earlier steps done (✓), the current one now."""
    items = []
    for index, label in enumerate(labels):
        if index < current:
            css, number = "done", "✓"
        elif index == current:
            css, number = "now", str(index + 1)
        else:
            css, number = "", str(index + 1)
        items.append(f'<li class="{css}"><span class="n">{number}</span>{escape_text(label)}</li>')
    return f'<ol class="qg-steps">{"".join(items)}</ol>'


def card_html(from_name: str, to_name: str, message: str, emoji: str) -> str:
    """The greeting card: "Dear <to>,", the message, "— <from>", with an airmail edge."""
    return (
        '<div class="qg-card"><div class="qg-card-inner">'
        f'<div class="emblem">{escape_text(emoji)}</div>'
        f'<div class="to">Dear {escape_text(to_name)},</div>'
        f'<div class="msg">{escape_text(message)}</div>'
        f'<div class="from">— {escape_text(from_name)}</div>'
        '</div></div>'
    )


def stamp_html(png_bytes: bytes, to_name: str, emoji: str, date_text: str) -> str:
    """The QR as a perforated stamp; the postmark sits beside it, never on the code."""
    b64 = base64.b64encode(bytes(png_bytes)).decode("ascii")
    to = escape_text(to_name)
    return (
        '<div class="qg-stampwrap">'
        '<div class="qg-stamp"><div class="qg-stamp-inner">'
        f'<img src="data:image/png;base64,{b64}" alt="QR code for {to}">'
        f'<div class="val"><span>{escape_text(emoji)}</span><span>For {to}</span></div>'
        '</div></div>'
        f'<div class="qg-postmark"><div>{escape_text(date_text)}<small> QR Greeting</small></div></div>'
        '</div>'
    )
