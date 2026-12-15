"""Message Position piece 2: build_greeting_qr carries the message's position."""
from tabs.components import build_greeting_qr


def test_build_greeting_qr_passes_non_default_position():
    url, png, stats = build_greeting_qr("A", "B", "Hello", "general", text_y=35, text_align="right")
    assert "wy=35" in url and "wa=r" in url
    assert isinstance(png, bytes) and png
    assert isinstance(stats, dict)


def test_build_greeting_qr_default_position_omits_params():
    url, _png, _stats = build_greeting_qr("A", "B", "Hello", "general")
    assert "wy=" not in url and "wa=" not in url
