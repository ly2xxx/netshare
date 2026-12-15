"""The Examples tab: seven examples with backgrounds that play back through Scan."""
import io
import json
from pathlib import Path

import zxingcpp
from PIL import Image

from greeting_formats import parse_greeting
from i18n import get_text
from tabs.components import build_greeting_qr
from tabs.examples_tab import EXAMPLES
from utils.file_utils import get_all_available_backgrounds

APP_ROOT = Path(__file__).parents[1]

ORDER = ["christmas", "newyear", "wedding", "farewell", "valentine", "marketing", "mission"]
APPROVED = {
    "christmas": ("snowflake", "Christmas-Animation1.gif", False),
    "newyear": ("fireworks", "NewYear-Animation2.gif", False),
    "wedding": ("champagne", "letter-background-design-01.jpg", False),
    "farewell": ("farewell", "Valentine-Animation2.jpg", False),
    "valentine": ("valentine", "Valentine-Animation1.jpg", False),
    "marketing": ("lights", "https://youtu.be/dQw4w9WgXcQ", False),
    "mission": ("burn_after_read", "", True),
}
WITH_VISIBLE_MESSAGE = {"farewell", "valentine", "marketing", "mission"}


def _translations():
    return json.loads((APP_ROOT / "translations.json").read_text(encoding="utf-8"))


def test_examples_data_new_copy_values():
    t = _translations()
    assert t["en"]["examples_tab.intro"] == (
        "Open an example to see the card its QR code opens. "
        "Download the code, then upload it in Scan QR Code to try it."
    )
    assert t["zh"]["examples_tab.intro"] == "打开一个示例，查看其二维码打开的卡片。下载二维码，然后在“扫描二维码”中上传试试。"
    assert t["en"]["examples_tab.download"] == "Download QR code"
    assert t["zh"]["examples_tab.download"] == "下载二维码"
    assert t["en"]["examples_tab.scan_tip"] == "To try it, upload this file in Scan QR Code."
    assert t["zh"]["examples_tab.scan_tip"] == "要试一试，请在“扫描二维码”中上传此文件。"


def test_examples_data_translation_keys_exist_in_en_and_zh():
    t = _translations()
    for lang in ("en", "zh"):
        assert "examples_tab.header" in t[lang]
        for example in EXAMPLES:
            for field in ("title", "from", "to", "message", "visible_message"):
                if field in example:
                    assert example[field] in t[lang], (lang, example[field])


def test_examples_data_tuple_matches_approved_order_and_schema():
    assert isinstance(EXAMPLES, tuple)
    assert [e["key"] for e in EXAMPLES] == ORDER
    for example in EXAMPLES:
        key = example["key"]
        theme, background, all_sides = APPROVED[key]
        assert example["theme"] == theme
        assert example["background"] == background
        assert example["all_sides"] is all_sides
        for field in ("title", "from", "to", "message"):
            assert example[field] == f"examples_tab.{key}.{field}"
        if key in WITH_VISIBLE_MESSAGE:
            assert example["visible_message"] == f"examples_tab.{key}.visible_message"
        else:
            assert "visible_message" not in example


def test_examples_data_backgrounds_are_available():
    available = get_all_available_backgrounds()[0]
    for example in EXAMPLES:
        background = example["background"]
        if background and not background.startswith(("http://", "https://")):
            assert background in available, background


def test_examples_data_qr_decodes_back_to_greeting():
    """The download-and-Scan check: each example's PNG reads back as Scan reads it."""
    for example in EXAMPLES:
        from_name = get_text(example["from"])
        to_name = get_text(example["to"])
        message = get_text(example["message"])
        visible = get_text(example["visible_message"]) if "visible_message" in example else ""
        _url, png, _stats = build_greeting_qr(
            from_name=from_name,
            to_name=to_name,
            message=message,
            theme=example["theme"],
            background=example["background"],
            visible_message=visible,
            all_sides=example["all_sides"],
        )
        results = zxingcpp.read_barcodes(Image.open(io.BytesIO(png)).convert("L"))
        assert results, example["key"]
        parsed = parse_greeting(results[0].text)
        assert parsed["from"] == from_name
        assert parsed["to"] == to_name
        assert parsed["message"] == message
        assert parsed["theme"] == example["theme"]
        assert parsed.get("background", "") == example["background"]
