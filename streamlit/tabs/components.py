"""
Shared UI components for tabs
Contains reusable UI elements and workflows
"""

import io
from typing import Optional, Tuple

# Import internationalization
from i18n import get_text as _

from greeting_formats import (
    create_holiday_greeting,
    get_greeting_stats,
    encode_greeting_to_url
)
from utils.url_utils import (
    is_web_url,
    classify_background,
    convert_youtube_to_embed_url,
    convert_google_drive_to_embed_url,
    convert_facebook_to_embed_url,
    convert_instagram_to_embed_url
)
from qr.generator import fits_in_qr, generate_qr_code
from config import THEME_COLORS


def check_background_url(url) -> Tuple[Optional[str], str]:
    """Check a video link for a card's background.

    Returns (status, message): status is "valid", "invalid", or None for an
    empty link; message says why, in the visitor's language.
    """
    url = str(url or "").strip()

    if not url:
        return None, ""

    if not is_web_url(url):
        return 'invalid', _("components.video_validation.invalid_format")

    bg_type = classify_background(url)

    if bg_type == 'youtube':
        embed_url = convert_youtube_to_embed_url(url)
        if embed_url:
            return 'valid', _("components.video_validation.youtube_valid")
        else:
            return 'invalid', _("components.video_validation.youtube_invalid")

    elif bg_type == 'google_drive':
        embed_url = convert_google_drive_to_embed_url(url)
        if embed_url:
            return 'valid', _("components.video_validation.gdrive_valid")
        else:
            return 'invalid', _("components.video_validation.gdrive_invalid")

    elif bg_type == 'facebook':
        embed_url = convert_facebook_to_embed_url(url)
        if embed_url:
            return 'valid', _("components.video_validation.facebook_valid")
        else:
            return 'invalid', _("components.video_validation.facebook_invalid")

    elif bg_type == 'instagram':
        embed_url = convert_instagram_to_embed_url(url)
        if embed_url:
            return 'valid', _("components.video_validation.instagram_warning")
        else:
            return 'invalid', _("components.video_validation.instagram_invalid")

    elif bg_type == 'direct_video':
        file_ext = url.split('.')[-1].upper()
        return 'valid', _("components.video_validation.direct_valid", format=file_ext)

    elif bg_type == 'other_url':
        return 'invalid', _("components.video_validation.unsupported")

    else:
        return 'invalid', _("components.video_validation.error")


def greeting_fits(from_name: str, to_name: str, message: str, theme: str, **options) -> bool:
    """Whether the card's link fits a QR code. Options as in create_holiday_greeting."""
    return fits_in_qr(encode_greeting_to_url(create_holiday_greeting(
        from_name=from_name, to_name=to_name, message=message, theme=theme, **options)))


def build_greeting_qr(
    from_name: str,
    to_name: str,
    message: str,
    theme: str,
    background: str = "",
    visible_message: str = "",
    all_sides: bool = False,
    text_y: int = 0,
    text_align: str = "left",
    text_size: int = 100,
    text_font: str = "clean",
    text_bold: bool = False,
    text_italic: bool = False,
) -> Tuple[str, bytes, dict]:
    """The greeting's URL, its QR code as PNG bytes, and the URL's QR stats."""
    # Only what differs from the default is passed on
    text_style = {}
    if text_size != 100:
        text_style["text_size"] = text_size
    if text_font != "clean":
        text_style["text_font"] = text_font
    if text_bold:
        text_style["text_bold"] = True
    if text_italic:
        text_style["text_italic"] = True
    greeting = create_holiday_greeting(
        from_name=from_name,
        to_name=to_name,
        message=message,
        theme=theme,
        background=background,
        text_y=text_y,
        text_align=text_align,
        **text_style,
    )
    greeting_url = encode_greeting_to_url(greeting)
    stats = get_greeting_stats(greeting_url)
    theme_colors = THEME_COLORS.get(theme, {"module": "#1f77b4", "ring": "#ff7f0e"})
    qr_img = generate_qr_code(
        greeting_url,
        theme=theme,
        visible_message=visible_message,
        all_sides=all_sides,
        module_color=theme_colors["module"],
        position_ring_color=theme_colors["ring"]
    )
    buf = io.BytesIO()
    qr_img.save(buf, format='PNG')
    return greeting_url, buf.getvalue(), stats
