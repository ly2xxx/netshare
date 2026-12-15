"""The stamp image: larger than the code, still scans, the code's pixels exact."""
from io import BytesIO

import pytest
import zxingcpp
from PIL import Image, ImageColor, ImageFont

import config
from greeting_formats import parse_greeting
from tabs.components import build_greeting_qr
from utils import stamp_image
from utils.stamp_image import _stamp_geometry, stamp_png

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _rgb(value):
    return tuple(ImageColor.getrgb(value)[:3]) if isinstance(value, str) else tuple(value)[:3]


def _qr(theme="general", visible_message="", all_sides=False):
    _url, png, _stats = build_greeting_qr(
        from_name="Mia", to_name="Noah", message="Hello from the test", theme=theme,
        background="", visible_message=visible_message, all_sides=all_sides,
    )
    return png


def _assert_round_trip(png, theme):
    source = Image.open(BytesIO(png)).convert("RGB")
    stamp = Image.open(BytesIO(stamp_png(png, "Noah", "2026-12-15")))
    assert stamp.format == "PNG" and stamp.mode == "RGB"
    assert stamp.width > source.width and stamp.height > source.height
    results = zxingcpp.read_barcodes(stamp.convert("L"))
    assert results
    parsed = parse_greeting(results[0].text)
    assert parsed["from"] == "Mia" and parsed["to"] == "Noah" and parsed["theme"] == theme
    geo = _stamp_geometry(source.width, source.height)
    crop = stamp.crop((geo["qr_x"], geo["qr_y"], geo["qr_x"] + source.width, geo["qr_y"] + source.height))
    assert crop.convert("RGB").tobytes() == source.tobytes()


def test_stamp_png_plain_roundtrip():
    _assert_round_trip(_qr(), "general")


def test_stamp_png_dense_all_sides_roundtrip():
    png = _qr(theme="burn_after_read", visible_message="This message is visible", all_sides=True)
    _assert_round_trip(png, "burn_after_read")


def test_stamp_geometry_matches_approved_layout():
    g = _stamp_geometry(400, 300)
    assert g["u"] == 10
    assert g["margin"] == 30 and g["label_band"] == 50 and g["perforation_band"] == 20
    assert g["postmark_d"] == 168 and g["postmark_offset"] == 42
    assert g["panel_w"] == 460 and g["panel_h"] == 300 + 30 + 50 + 30 == 410
    assert g["paper_w"] == 500 and g["paper_h"] == 450
    assert g["paper_x"] == 10 and g["paper_y"] == 168 // 2 + 42 + 10 == 136
    assert g["panel_x"] == 30 and g["panel_y"] == 156
    assert g["qr_x"] == 10 + 20 + 30 == 60 and g["qr_y"] == 136 + 20 + 30 == 186
    assert g["label_y"] == 486
    assert g["postmark_cx"] == 10 + 500 + 42 and g["postmark_cy"] == 136 - 42
    assert g["canvas_w"] == 10 + 500 + 42 + 84 + 10
    assert g["canvas_h"] == 136 + 450 + 10


def test_stamp_png_rejects_unreadable_input():
    for data in (b"PNG", b""):
        with pytest.raises(ValueError):
            stamp_png(data, "Noah", "2026-12-15")


def test_stamp_png_top_left_is_envelope():
    stamp = Image.open(BytesIO(stamp_png(_qr(), "Noah", "2026-12-15")))
    assert stamp.getpixel((0, 0)) == _rgb(config.PALETTE["envelope"])


def test_stamp_png_postmark_does_not_reach_middle_of_paper():
    png = _qr()
    source = Image.open(BytesIO(png))
    geo = _stamp_geometry(source.width, source.height)
    stamp = Image.open(BytesIO(stamp_png(png, "Noah", "2026-12-15")))
    pixel = stamp.getpixel((geo["postmark_cx"], geo["paper_y"] + geo["paper_h"] // 2))
    assert pixel != _rgb(config.PALETTE["ink"])


def test_stamp_png_uses_cjk_font_for_non_latin1_name(monkeypatch):
    png = _qr()
    bitmap = ImageFont.load_default_imagefont()  # made before patching: it never uses truetype
    tried = []

    def fake_truetype(candidate, size, *args, **kwargs):
        tried.append(candidate)
        if candidate == "NotoSansCJK-Regular.ttc":
            return bitmap
        raise OSError("not here")

    monkeypatch.setattr(stamp_image.ImageFont, "truetype", fake_truetype)
    assert stamp_png(png, "李", "2026-12-15").startswith(PNG_SIGNATURE)
    assert tried[0] == "NotoSansCJK-Regular.ttc"


def test_stamp_png_falls_back_when_bundled_font_missing(monkeypatch):
    png = _qr()
    bitmap = ImageFont.load_default_imagefont()

    def refuse(*args, **kwargs):
        raise OSError("no fonts")

    monkeypatch.setattr(stamp_image.ImageFont, "truetype", refuse)
    monkeypatch.setattr(stamp_image.ImageFont, "load_default", lambda *a, **k: bitmap)
    assert stamp_png(png, "Noah", "2026-12-15").startswith(PNG_SIGNATURE)
