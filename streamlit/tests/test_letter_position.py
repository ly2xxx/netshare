"""Message Position piece 1: where a background letter's message sits."""
from pathlib import Path

from qr.display import _image_size, letter_position

STREAMLIT_DIR = Path(__file__).resolve().parents[1]


def test_image_size_returns_none_for_unreadable_path():
    assert _image_size(str(STREAMLIT_DIR / "gif" / "definitely-missing.jpg")) is None


def test_image_size_reads_seeberger_dimensions():
    assert _image_size(str(STREAMLIT_DIR / "gif" / "seeberger.jpg")) == (1752, 2336)


def test_letter_position_defaults_to_top_center():
    assert letter_position({}) == (0, "center")
    assert letter_position({"text_y": None, "text_align": None}) == (0, "center")


def test_letter_position_clamps_and_rejects_non_integers():
    assert letter_position({"text_y": 150}) == (100, "center")
    assert letter_position({"text_y": -5}) == (0, "center")
    assert letter_position({"text_y": "x"}) == (0, "center")
    assert letter_position({"text_y": 40.5}) == (0, "center")


def test_letter_position_accepts_valid_alignment():
    for align in ("left", "center", "right"):
        assert letter_position({"text_align": align}) == (0, align)
    for bad in ("justify", "x", None):
        assert letter_position({"text_align": bad}) == (0, "center")
