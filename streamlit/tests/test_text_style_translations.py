"""Text Size and Style piece 3: the Send step's text-style labels, in English and Chinese."""
import json
from pathlib import Path

EXPECTED = {
    "en": {
        "guided.flow.text.size": "Text size",
        "guided.flow.text.font": "Text style",
        "guided.flow.text.font_clean": "Clean",
        "guided.flow.text.font_classic": "Classic",
        "guided.flow.text.font_handwritten": "Handwritten",
        "guided.flow.text.emphasis": "Emphasis",
        "guided.flow.text.bold": "Bold",
        "guided.flow.text.italic": "Italic",
    },
    "zh": {
        "guided.flow.text.size": "文字大小",
        "guided.flow.text.font": "字体",
        "guided.flow.text.font_clean": "简洁",
        "guided.flow.text.font_classic": "经典",
        "guided.flow.text.font_handwritten": "手写",
        "guided.flow.text.emphasis": "强调",
        "guided.flow.text.bold": "粗体",
        "guided.flow.text.italic": "斜体",
    },
}


def _lookup(data, key):
    if key in data:
        return data[key]
    for part in key.split("."):
        data = data[part]
    return data


def test_text_style_translation_keys():
    data = json.loads((Path(__file__).resolve().parents[1] / "translations.json").read_text(encoding="utf-8"))
    for lang, entries in EXPECTED.items():
        for key, value in entries.items():
            assert _lookup(data[lang], key) == value, (lang, key)
