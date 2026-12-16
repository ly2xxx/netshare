"""The airmail look: palette, CSS, Streamlit theme config and bundled fonts."""
import re
import tomllib
from pathlib import Path

import config

ROOT = Path(__file__).resolve().parents[2]
FONT_DIR = ROOT / "streamlit/static/fonts"
CONFIG = ROOT / "streamlit/.streamlit/config.toml"
APP = ROOT / "streamlit/app.py"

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
    names = [Path(face["url"]).name for face in faces]
    # The theme's own fonts are registered, and every bundled font file is
    # registered exactly once (later epics add letter fonts beside them)
    assert FONT_FILES <= set(names)
    assert sorted(names) == sorted(path.name for path in FONT_DIR.glob("*.woff2"))
    for face in faces:
        assert face["url"].startswith("app/static/fonts/")
        assert (ROOT / "streamlit" / face["url"].removeprefix("app/")).is_file()
        assert face["family"] in {"Bricolage Grotesque", "Atkinson Hyperlegible Next", "Lora", "Caveat"}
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


# The colour literals app.py and tabs/*.py held when piece 2 was planned. A screen
# that needs a new colour takes it from config.PALETTE instead of adding one here.
ALLOWED_COLOUR_LITERALS = frozenset({
    '#000', '#16213e', '#1a1a2e', '#1f77b4', '#222', '#2c2c2c', '#2c3e50', '#333',
    '#34495e', '#3498db', '#3E3830', '#3c3c3c', '#444', '#555', '#5a4a3a', '#666',
    '#667eea', '#764ba2', '#888', '#A67C52', '#B8956A', '#E74C3C', '#E8DCC8', '#FAF7F2',
    '#ddd', '#e0e0e0', '#e1e8ed', '#e74c3c', '#e8dcc8', '#ecf0f1', '#f0f0f0', '#f5e6d3',
    '#f5f0e8', '#f7f9fc', '#f9f9f9', '#fdfbf7', '#fefefe', '#ff2b2b', '#ff4b4b', '#ff7f0e',
    '#ffd700', '#fff', '#fffbf0', '#fffcf5', '#fffef8', '#ffffff', 'rgba(0,0,0,0.05)',
    'rgba(0,0,0,0.08)', 'rgba(0,0,0,0.1)', 'rgba(0,0,0,0.12)', 'rgba(0,0,0,0.15)',
    'rgba(0,0,0,0.3)', 'rgba(102, 126, 234, 0.4)', 'rgba(184, 149, 106, 0.3)',
    'rgba(184, 149, 106, 0.4)', 'rgba(184, 149, 106, 0.5)', 'rgba(255,255,255,0.2)',
    'rgba(255,255,255,0.95)', 'rgba(90,74,58,0.15)',
})

SCREEN_FILES = [APP] + sorted((ROOT / "streamlit/tabs").glob("*.py"))


def test_screens_add_no_new_inline_colour_values():
    for path in SCREEN_FILES:
        source = path.read_text(encoding="utf-8")
        new = _colour_literals(source) - ALLOWED_COLOUR_LITERALS
        assert not new, (path.relative_to(ROOT).as_posix(), sorted(new))
