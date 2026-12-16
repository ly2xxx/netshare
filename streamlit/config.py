"""
Configuration and constants for QR Greeting Card Generator
Contains theme definitions, CSS styles, and application settings
"""

# Theme to emoji mapping
THEME_ICONS = {
    "snowflake": "❄️",
    "fireworks": "🎆",
    "lights": "✨",
    "stars": "⭐",
    "confetti": "🎉",
    "champagne": "🥂",
    "hearts": "❤️",
    "valentine": "💕",
    "farewell": "👋",
    "burn_after_read": "🔥",  # Mission Impossible spy theme
    "general": None  # No icon for general theme
}

# Animation presets mapped to themes
THEME_ANIMATIONS = {
    "snowflake": "FadeInCenterOut",
    "fireworks": "RadialRipple",
    "lights": "FadeInTopDown",
    "stars": "RadialRippleIn",
    "confetti": "MaterializeIn",
    "champagne": "RadialRipple",
    "hearts": "FadeInCenterOut",
    "valentine": "FadeInCenterOut",
    "farewell": "FadeInTopDown",
    "burn_after_read": "RadialRipple",  # Burning fuse effect
    "general": "MaterializeIn"
}

# Color palettes for themes (QR code colors)
THEME_COLORS = {
    "snowflake": {"module": "#4FC3F7", "ring": "#0288D1"},
    "fireworks": {"module": "#FF5722", "ring": "#FFC107"},
    "lights": {"module": "#FFD700", "ring": "#FFA500"},
    "stars": {"module": "#FFD700", "ring": "#FF8C00"},
    "confetti": {"module": "#E91E63", "ring": "#9C27B0"},
    "champagne": {"module": "#FFD700", "ring": "#FF6F00"},
    "hearts": {"module": "#E91E63", "ring": "#D81B60"},
    "valentine": {"module": "#FF69B4", "ring": "#C71585"},  # Hot pink & medium violet red
    "farewell": {"module": "#1976D2", "ring": "#1565C0"},
    "burn_after_read": {"module": "#FF4500", "ring": "#1A1A1A"},  # Mission Impossible: flame orange + near-black
    "general": {"module": "#1f77b4", "ring": "#ff7f0e"}
}

# Available animation types for QR codes
AVAILABLE_ANIMATIONS = [
    "MaterializeIn",
    "FadeInTopDown",
    "FadeInCenterOut",
    "RadialRipple",
    "RadialRippleIn",
    "None"
]

# Airmail stationery palette: every colour the screens use comes from here
PALETTE = {
    "envelope": "#F6F7F9",
    "paper": "#FFFFFF",
    "ink": "#1D2B4F",
    "postbox": "#C7303C",
    "airmail": "#2F5DA8",
    "pine": "#2C6A55",
    "rule": "#D3D9E3",
    "muted": "#5D6A88",
}

# Page configuration settings
PAGE_CONFIG = {
    "page_title": "QR Greeting",
    "page_icon": "✉️",
    "layout": "wide"
}

# Custom CSS styles, built from PALETTE (a literal percent sign is written %%)
CSS_STYLES = """
<style>
    :root {
        --envelope: %(envelope)s;
        --paper: %(paper)s;
        --ink: %(ink)s;
        --postbox: %(postbox)s;
        --airmail: %(airmail)s;
        --pine: %(pine)s;
        --rule: %(rule)s;
        --muted: %(muted)s;
    }
    .main-header {
        text-align: center;
        padding: 1rem;
        background: var(--ink);
        color: var(--paper);
        border-radius: 6px;
        margin-bottom: 2rem;
    }
    .greeting-box {
        padding: 1.5rem;
        background: var(--paper);
        border-radius: 6px;
        border-left: 4px solid var(--postbox);
        margin: 1rem 0;
    }
    .stats-box {
        padding: 1rem;
        background: var(--envelope);
        border: 1px solid var(--rule);
        border-radius: 6px;
        margin: 0.5rem 0;
    }
    /* The letter is stationery: paper, an airmail-stripe edge, the app's fonts */
    .letter-container {
        max-width: 36rem;
        margin: 20px auto 0;
        padding: 2rem;
        background: var(--paper);
        color: var(--ink);
        border: 6px solid transparent;
        border-image: repeating-linear-gradient(45deg, var(--postbox) 0 12px, var(--paper) 12px 24px, var(--airmail) 24px 36px, var(--paper) 36px 48px) 6;
        box-shadow: 0 1px 2px rgba(29, 43, 79, 0.12), 0 8px 24px rgba(29, 43, 79, 0.08);
        min-height: 400px;
        position: relative;
        font-family: 'Atkinson Hyperlegible Next', sans-serif;
    }
    .letter-container.with-background {
        background-color: rgba(0, 0, 0, 0.65);
        color: var(--paper);
    }
    .letter-header {
        margin-bottom: 30px;
        border-bottom: 2px solid var(--rule);
        padding-bottom: 10px;
    }
    .letter-from, .letter-to {
        font-family: 'Bricolage Grotesque', sans-serif;
        font-weight: 600;
        font-size: 1.1em;
        margin: 5px 0;
    }
    .letter-container.with-background .letter-to, .letter-container.with-background .letter-from { z-index: 2; }
    .letter-body {
        font-size: 1.25em;
        line-height: 1.6;
        white-space: pre-wrap;
        margin-bottom: 60px;
    }
    .letter-watermark {
        position: absolute;
        bottom: 20px;
        right: 20px;
        opacity: 0.8;
        width: 100px;
        height: 100px;
    }
    .letter-footer {
        position: absolute;
        bottom: 20px;
        left: 20px;
        font-size: 0.8em;
        color: var(--muted);
    }
    /* QR Code Protection - Global fallback */
    .qr-code-protected {
        -webkit-touch-callout: none;
        -webkit-user-select: none;
        user-select: none;
        -webkit-user-drag: none;
    }

    /* Stepper: one item per step; earlier steps are done, the current one is now */
    .qg-steps { display: flex; list-style: none; padding: 0; margin: 0.25rem 0 1.5rem; }
    .qg-steps li { flex: 1; display: flex; align-items: center; gap: .6rem; color: var(--muted); font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700; padding-right: .75rem; }
    .qg-steps li::after { content: ""; flex: 1; height: 2px; background: var(--rule); }
    .qg-steps li:last-child::after { display: none; }
    .qg-steps .n { width: 2rem; height: 2rem; border-radius: 50%%; display: grid; place-items: center; border: 2px solid var(--rule); background: var(--paper); color: var(--muted); }
    .qg-steps li.done { color: var(--ink); }
    .qg-steps li.done .n { border-color: var(--ink); background: var(--ink); color: var(--paper); }
    .qg-steps li.done::after { background: var(--ink); }
    .qg-steps li.now { color: var(--postbox); }
    .qg-steps li.now .n { border-color: var(--postbox); background: var(--postbox); color: var(--paper); }

    /* Card: paper with a thin airmail-stripe edge */
    .qg-card { padding: 6px; border-radius: 6px; max-width: 36rem; margin-left: auto; margin-right: auto;
        background-color: var(--paper);
        background-image: repeating-linear-gradient(-45deg, var(--postbox) 0 12px, var(--paper) 12px 20px, var(--airmail) 20px 32px, var(--paper) 32px 40px);
        box-shadow: 0 1px 2px rgba(29, 43, 79, .12), 0 8px 24px rgba(29, 43, 79, .08); }
    .qg-card-inner { background: var(--paper); border-radius: 3px; padding: 2rem 2.25rem 1.75rem; min-height: 16rem; position: relative; }
    .qg-card .emblem { position: absolute; top: 1.25rem; right: 1.5rem; font-size: 2.25rem; }
    .qg-card .to { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 600; font-size: 1.5rem; color: var(--ink); margin: 0 0 1rem; }
    .qg-card .msg { font-size: 1.15rem; line-height: 1.65; color: var(--ink); max-width: 30em; white-space: pre-wrap; margin: 0; }
    .qg-card .from { text-align: right; margin: 1.5rem 0 0; font-style: italic; color: var(--muted); }

    /* Stamp: the finished QR on a perforated stamp; the postmark sits on its edge, never on the code */
    .qg-stampwrap { position: relative; display: inline-block; padding: 2.5rem 4.5rem 0 0; }
    .qg-stamp { display: inline-block; padding: 12px;
        background: radial-gradient(circle at center, transparent 5px, var(--paper) 5.5px) -9px -9px / 18px 18px;
        filter: drop-shadow(0 2px 3px rgba(29, 43, 79, .25)); }
    .qg-stamp-inner { background: var(--paper); padding: 10px 10px 6px; border: 1px solid var(--rule); text-align: center; }
    .qg-stamp-inner img { display: block; width: 220px; height: 220px; image-rendering: pixelated; }
    .qg-stamp-inner .val { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700; color: var(--postbox); font-size: .95rem; margin-top: 4px; display: flex; justify-content: space-between; }
    .qg-postmark { position: absolute; right: 0; top: 0; z-index: 1; width: 112px; height: 112px; border-radius: 50%%;
        border: 2.5px solid var(--ink); opacity: .6; color: var(--ink); display: grid; place-items: center; text-align: center;
        transform: rotate(-14deg); font-family: 'Bricolage Grotesque', sans-serif; font-weight: 600; line-height: 1.15; font-size: .9rem; }
    .qg-postmark::before { content: ""; position: absolute; inset: 6px; border-radius: 50%%; border: 1px solid var(--ink); }
    .qg-postmark small { display: block; font-size: .7rem; }

    *:focus-visible { outline: 3px solid var(--postbox); outline-offset: 2px; }

    @media (max-width: 640px) {
        .qg-steps li:not(.now) { flex: 0 0 auto; font-size: 0; gap: 0; }
        .qg-steps li:not(.now)::after { width: 1rem; flex: 0 0 1rem; }
        .qg-steps li:not(.now) .n { font-size: .9rem; }
    }
    @media (prefers-reduced-motion: reduce) {
        * { transition: none !important; animation: none !important; }
    }
    .letter-to, .letter-from { font-family: var(--letter-font, 'Bricolage Grotesque', sans-serif); font-size: calc(1.1em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 600); font-style: var(--letter-style, normal); }
    .letter-body { font-family: var(--letter-font, 'Atkinson Hyperlegible Next', sans-serif); font-size: calc(1.25em * var(--letter-scale, 1)); font-weight: var(--letter-weight, 400); font-style: var(--letter-style, normal); }
</style>
""" % PALETTE
