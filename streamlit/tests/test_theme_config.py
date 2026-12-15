"""The airmail look: palette, CSS, Streamlit theme config and bundled fonts."""
import re
import subprocess
import tomllib
from pathlib import Path

import config

ROOT = Path(__file__).resolve().parents[2]
FONT_DIR = ROOT / "streamlit/static/fonts"
CONFIG = ROOT / "streamlit/.streamlit/config.toml"
APP = ROOT / "streamlit/app.py"
APPROVED_TAG = "sdlc/006-airmail-redesign-piece-1-airmail-look/approved"

FONT_FILES = {
    "bricolage-grotesque-latin-600-normal.woff2",
    "bricolage-grotesque-latin-700-normal.woff2",
    "atkinson-hyperlegible-next-latin-400-normal.woff2",
    "atkinson-hyperlegible-next-latin-400-italic.woff2",
    "atkinson-hyperlegible-next-latin-700-normal.woff2",
    "atkinson-hyperlegible-next-latin-700-italic.woff2",
}

QG_SELECTORS = [
    ".qg-steps", ".qg-steps li", ".qg-steps li::after", ".qg-steps .n", ".qg-steps li.done",
    ".qg-steps li.now", ".qg-card", ".qg-card-inner", ".qg-card .emblem", ".qg-card .to",
    ".qg-card .msg", ".qg-card .from", ".qg-stampwrap", ".qg-stamp", ".qg-stamp-inner",
    ".qg-stamp-inner img", ".qg-stamp-inner .val", ".qg-postmark", ".qg-postmark::before",
]


def _theme_config():
    with open(CONFIG, "rb") as f:
        return tomllib.load(f)


def test_palette_and_page_config():
    assert config.PALETTE == {
        "envelope": "#F6F7F9",
        "paper": "#FFFFFF",
        "ink": "#1D2B4F",
        "postbox": "#C7303C",
        "airmail": "#2F5DA8",
        "pine": "#2C6A55",
        "rule": "#D3D9E3",
        "muted": "#5D6A88",
    }
    assert config.PAGE_CONFIG["page_title"] == "QR Greeting"
    assert config.PAGE_CONFIG["page_icon"] == "✉️"
    assert config.PAGE_CONFIG["layout"] == "wide"


def test_css_styles_required_rules_and_palette():
    css = config.CSS_STYLES
    assert ":root" in css
    for name, value in config.PALETTE.items():
        assert f"--{name}: {value};" in css, name
    for selector in QG_SELECTORS:
        assert selector in css, selector
    assert ":focus-visible" in css
    assert "prefers-reduced-motion: reduce" in css
    assert "max-width: 640px" in css
    main_header = re.search(r"\.main-header\s*\{([^}]*)\}", css).group(1)
    assert "background: var(--ink)" in main_header
    assert "gradient" not in main_header


def test_theme_config_static_serving_and_colours():
    data = _theme_config()
    server = data["server"]
    assert server["enableStaticServing"] is True
    assert server["headless"] is True
    assert server["port"] == 8501
    assert server["enableCORS"] is False
    assert server["enableXsrfProtection"] is True
    theme = data["theme"]
    assert theme["primaryColor"] == config.PALETTE["postbox"]
    assert theme["backgroundColor"] == config.PALETTE["envelope"]
    assert theme["secondaryBackgroundColor"] == "#E9EDF3"
    assert theme["textColor"] == config.PALETTE["ink"]
    assert theme["linkColor"] == config.PALETTE["airmail"]
    assert theme["borderColor"] == config.PALETTE["rule"]
    assert theme["baseRadius"] == "0.4rem"
    assert theme["buttonRadius"] == "0.4rem"
    assert theme["font"] == "Atkinson Hyperlegible Next"
    assert theme["headingFont"] == "Bricolage Grotesque"


def test_theme_font_faces_are_bundled():
    faces = _theme_config()["theme"]["fontFaces"]
    assert len(faces) == 6
    assert {Path(face["url"]).name for face in faces} == FONT_FILES
    for face in faces:
        assert face["url"].startswith("app/static/fonts/")
        assert (ROOT / "streamlit" / face["url"].removeprefix("app/")).is_file()
        assert face["family"] in {"Bricolage Grotesque", "Atkinson Hyperlegible Next"}
        assert isinstance(face["weight"], int)
        assert face["style"] in {"normal", "italic"}


def test_font_files_exist():
    for name in FONT_FILES:
        assert (FONT_DIR / name).read_bytes()[:4] == b"wOF2", name
    licence = FONT_DIR / "OFL.txt"
    assert licence.is_file()
    assert licence.read_text(encoding="utf-8").strip()


def test_app_py_has_no_data_baseweb():
    source = APP.read_text(encoding="utf-8")
    assert "data-baseweb" not in source
    assert "components.html" not in source


def _colour_literals(text):
    return set(re.findall(r"#[0-9A-Fa-f]{3,8}\b|rgba?\([^)]*\)", text))


def test_screens_add_no_new_inline_colour_values():
    screens = [APP] + sorted((ROOT / "streamlit/tabs").glob("*.py"))
    for path in screens:
        relative_path = path.relative_to(ROOT).as_posix()
        old = subprocess.run(
            ["git", "show", f"{APPROVED_TAG}:{relative_path}"],
            cwd=ROOT, check=True, capture_output=True, text=True,
        ).stdout
        current = path.read_text(encoding="utf-8")
        assert _colour_literals(current) <= _colour_literals(old), relative_path
