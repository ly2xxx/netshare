"""Escape text and links before they go into HTML.

Used wherever a value from a link or a scanned QR code is put into
st.markdown(..., unsafe_allow_html=True) or components.html. No streamlit import.
"""
import html

from utils.wizard import is_http_url


def escape_text(value, quote=True) -> str:
    """``value`` as HTML-safe text: "" for None, else html.escape(str(value))."""
    if value is None:
        return ""
    return html.escape(str(value), quote=quote)


def safe_link(url) -> str:
    """The escaped, stripped URL when it is http(s), else "#"."""
    if not url:
        return "#"
    text = str(url).strip()
    if not is_http_url(text):
        return "#"
    return html.escape(text, quote=True)
