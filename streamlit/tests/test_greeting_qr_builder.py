"""components.build_greeting_qr, which the guided Send step uses to make the code."""
from tabs import components


def test_build_greeting_qr_returns_url_png_and_stats():
    url, png_bytes, stats = components.build_greeting_qr("A", "B", "Hello", "general")
    assert isinstance(url, str) and url
    assert png_bytes.startswith(b"\x89PNG\r\n\x1a\n")
    assert isinstance(stats, dict)
    # get_greeting_stats also returns char_count, which the plan did not list
    assert {"byte_size", "recommended_qr_version", "fits_in_qr"} <= set(stats)
