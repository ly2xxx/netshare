"""
The finished QR code as a perforated stamp with a dated postmark, as a PNG.

Pure: Pillow and the palette only, never streamlit. It copies the on-screen
stamp (utils.stationery.stamp_html): the code keeps its native pixels, and the
postmark overlaps the paper's top-right corner without reaching the code, so
the image still scans.
"""
from io import BytesIO
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageColor, ImageDraw, ImageFont

import config

_FONT_DIR = Path(__file__).resolve().parent.parent / "static" / "fonts"
_LATIN_FONT_700 = _FONT_DIR / "bricolage-grotesque-latin-700-normal.woff2"
_LATIN_FONT_600 = _FONT_DIR / "bricolage-grotesque-latin-600-normal.woff2"
_CJK_FONT_NAMES = ("NotoSansCJK-Regular.ttc", "WenQuanYiMicroHei.ttf", "msyh.ttf", "simhei.ttf")


def _stamp_geometry(w: int, h: int) -> dict:
    """Every size and position of the stamp, from the code's width and height."""
    u = max(8, w // 40)
    margin = 3 * u
    label_band = 5 * u
    perforation_band = 2 * u
    postmark_d = round(0.42 * w)
    postmark_offset = postmark_d // 4
    panel_w = w + 2 * margin
    panel_h = h + margin + label_band + margin
    paper_w = panel_w + 2 * perforation_band
    paper_h = panel_h + 2 * perforation_band
    paper_x = u
    paper_y = postmark_d // 2 + postmark_offset + u
    panel_x = paper_x + perforation_band
    panel_y = paper_y + perforation_band
    qr_x = panel_x + margin
    qr_y = panel_y + margin
    return {
        "u": u,
        "margin": margin,
        "label_band": label_band,
        "perforation_band": perforation_band,
        "postmark_d": postmark_d,
        "postmark_offset": postmark_offset,
        "panel_w": panel_w,
        "panel_h": panel_h,
        "paper_w": paper_w,
        "paper_h": paper_h,
        "paper_x": paper_x,
        "paper_y": paper_y,
        "panel_x": panel_x,
        "panel_y": panel_y,
        "qr_x": qr_x,
        "qr_y": qr_y,
        "label_y": qr_y + h,
        "postmark_cx": paper_x + paper_w + postmark_offset,
        "postmark_cy": paper_y - postmark_offset,
        "canvas_w": paper_x + paper_w + postmark_offset + postmark_d // 2 + u,
        "canvas_h": paper_y + paper_h + u,
    }


def _rgba(value: object, alpha: int) -> tuple:
    """A palette value as (r, g, b, alpha)."""
    if isinstance(value, str):
        return tuple(ImageColor.getrgb(value)[:3]) + (alpha,)
    value = tuple(value)
    return value[:3] + (alpha,)


def _load_font(candidates: Iterable, size: int):
    """The first candidate font that loads, else Pillow's default."""
    for candidate in candidates:
        try:
            return ImageFont.truetype(str(candidate), size)
        except (OSError, TypeError, ValueError):
            continue
    try:
        return ImageFont.load_default(size=size)
    except (OSError, TypeError, ValueError):
        # load_default(size=) itself goes through FreeType; the bitmap font never does
        return ImageFont.load_default_imagefont()


def _label_font(to_name: str, size: int):
    try:
        to_name.encode("latin-1")
    except UnicodeEncodeError:
        return _load_font(_CJK_FONT_NAMES, size)
    return _load_font([_LATIN_FONT_700], size)


def _postmark_font(size: int):
    return _load_font([_LATIN_FONT_600], size)


def _draw_perforations(draw: ImageDraw.ImageDraw, g: dict) -> None:
    """Envelope-coloured half-circle bites along all four paper edges."""
    u = g["u"]
    envelope = config.PALETTE["envelope"]
    left, top = g["paper_x"], g["paper_y"]
    right, bottom = left + g["paper_w"] - 1, top + g["paper_h"] - 1
    for x in range(left + u, left + g["paper_w"], 2 * u):
        draw.pieslice((x - u, top - u, x + u, top + u), 0, 180, fill=envelope)
        draw.pieslice((x - u, bottom - u, x + u, bottom + u), 180, 360, fill=envelope)
    for y in range(top + u, top + g["paper_h"], 2 * u):
        draw.pieslice((left - u, y - u, left + u, y + u), 270, 90, fill=envelope)
        draw.pieslice((right - u, y - u, right + u, y + u), 90, 270, fill=envelope)


def _draw_postmark(g: dict, date_text: str) -> Image.Image:
    """The double ring with the date and "QR Greeting", rotated like the on-screen one."""
    d = g["postmark_d"]
    mark = Image.new("RGBA", (d, d), (0, 0, 0, 0))
    draw = ImageDraw.Draw(mark)
    ink = _rgba(config.PALETTE["ink"], 153)
    ring = max(2, d // 50)
    inset = d // 10
    draw.ellipse((0, 0, d - 1, d - 1), outline=ink, width=ring)
    draw.ellipse((inset, inset, d - 1 - inset, d - 1 - inset), outline=ink, width=ring)
    font = _postmark_font(max(1, d // 10))
    draw.text((d / 2, d * 0.38), date_text, font=font, fill=ink, anchor="mm")
    draw.text((d / 2, d * 0.62), "QR Greeting", font=font, fill=ink, anchor="mm")
    return mark.rotate(14, resample=Image.Resampling.BICUBIC, expand=True)


def stamp_png(qr_png: bytes, to_name: str, date_text: str) -> bytes:
    """The QR code as a perforated stamp with a postmark, as PNG bytes.

    Raises ValueError when qr_png is not a readable image.
    """
    try:
        src = Image.open(BytesIO(qr_png))
        src.load()
        qr = src.convert("RGB")
    except (OSError, ValueError, SyntaxError, TypeError) as exc:
        raise ValueError("unreadable QR PNG") from exc

    g = _stamp_geometry(qr.width, qr.height)
    u = g["u"]
    canvas = Image.new("RGB", (g["canvas_w"], g["canvas_h"]), config.PALETTE["envelope"])
    draw = ImageDraw.Draw(canvas)

    draw.rectangle(
        (g["paper_x"], g["paper_y"], g["paper_x"] + g["paper_w"] - 1, g["paper_y"] + g["paper_h"] - 1),
        fill=config.PALETTE["paper"],
    )
    _draw_perforations(draw, g)
    draw.rectangle(
        (g["panel_x"], g["panel_y"], g["panel_x"] + g["panel_w"] - 1, g["panel_y"] + g["panel_h"] - 1),
        outline=config.PALETTE["rule"],
        width=max(2, u // 4),
    )
    canvas.paste(qr, (g["qr_x"], g["qr_y"]))
    label_at = (g["qr_x"] + qr.width, g["label_y"] + g["label_band"] // 2)
    label_font = _label_font(to_name, 3 * u)
    try:
        draw.text(label_at, f"For {to_name}", font=label_font, fill=config.PALETTE["postbox"], anchor="rm")
    except UnicodeEncodeError:
        # Pillow's bitmap font draws Latin-1 only: never fail the stamp over a name
        safe_name = to_name.encode("latin-1", "replace").decode("latin-1")
        draw.text(label_at, f"For {safe_name}", font=label_font, fill=config.PALETTE["postbox"], anchor="rm")
    mark = _draw_postmark(g, date_text)
    canvas.paste(mark, (g["postmark_cx"] - mark.width // 2, g["postmark_cy"] - mark.height // 2), mark)

    out = BytesIO()
    canvas.save(out, format="PNG")
    return out.getvalue()
