"""AppTest coverage for the Get Started tab's guided marketing funnel path."""
from streamlit.testing.v1 import AppTest

FUNNEL_KEYS = [
    "guided_f_video_url", "guided_f_landing_url", "guided_f_headline", "guided_f_offer_text",
    "guided_f_cta_text", "guided_f_promo_code", "guided_f_urgency", "guided_f_brand",
    "guided_f_theme", "guided_f_visible",
]


def _app():
    from tabs import demo_tab
    demo_tab.render()


def _run():
    return AppTest.from_function(_app).run(timeout=30)


def _open_funnel():
    """The first tab opens on the card; the tertiary funnel entry switches path."""
    at = _run()
    at.button(key="guided_choose_funnel_btn").click().run(timeout=30)
    assert "guided_choose_greeting_btn" in _keys(at)
    return at


def _keys(at):
    return [b.key for b in at.button]


def _set(at, key, value):
    widget = at.text_area(key=key) if key == "guided_f_offer_text_input" else at.text_input(key=key)
    widget.input(value).run(timeout=30)
    assert not at.exception


def _to_offer(at):
    _set(at, "guided_f_landing_url_input", "https://example.com")
    at.button(key="guided_next_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 1


def _to_generate(at):
    _to_offer(at)
    _set(at, "guided_f_offer_text_input", "Big sale")
    at.button(key="guided_next_btn").click().run(timeout=30)
    _set(at, "guided_f_brand_input", "Acme")
    _set(at, "guided_f_visible_input", "Scan me")
    at.button(key="guided_next_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 3


def test_chooser_starts_funnel_content_step():
    at = _run()
    assert at.button(key="guided_choose_funnel_btn").disabled is False
    at.button(key="guided_choose_funnel_btn").click().run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_path"] == "funnel"
    assert at.session_state["guided_step"] == 0
    assert at.session_state["guided_generated"] is False
    assert len(at.get("progress")) == 0
    assert not any("Step 1 of 4" in c.value for c in at.caption)
    assert "guided_back_btn" not in _keys(at)
    assert "guided_start_over_btn" in _keys(at)
    assert at.session_state["guided_f_headline"] == "🎁 EXCLUSIVE OFFER"
    assert at.session_state["guided_f_cta_text"] == "Shop Now →"
    assert at.session_state["guided_f_theme"] == "fireworks"
    assert at.session_state["guided_f_landing_url"] == ""


def test_content_requires_http_landing_url_and_shows_video_validation(monkeypatch):
    at = _open_funnel()
    assert at.button(key="guided_next_btn").disabled is True
    _set(at, "guided_f_landing_url_input", "example.com")
    assert at.button(key="guided_next_btn").disabled is True
    assert any("landing_url" in w.value for w in at.warning)
    _set(at, "guided_f_landing_url_input", "https://example.com")
    assert at.button(key="guided_next_btn").disabled is False
    assert not any("landing_url" in w.value for w in at.warning)

    from tabs import guided_funnel
    monkeypatch.setattr(guided_funnel, "validate_video_url", lambda url: (True, "youtube", ""))
    _set(at, "guided_f_video_url_input", "https://example.com/video")
    assert any("youtube" in s.value for s in at.success)
    assert at.session_state["guided_f_video_url"] == "https://example.com/video"


def test_offer_required_fields_warning_order_and_optional_fields():
    at = _open_funnel()
    _to_offer(at)
    _set(at, "guided_f_headline_input", "")
    _set(at, "guided_f_offer_text_input", "")
    _set(at, "guided_f_cta_text_input", " ")
    assert at.button(key="guided_next_btn").disabled is True
    assert any("headline, offer_text, cta_text" in w.value for w in at.warning)

    _set(at, "guided_f_headline_input", "Spring offer")
    _set(at, "guided_f_offer_text_input", "Big sale")
    _set(at, "guided_f_cta_text_input", "Buy")
    assert at.session_state["guided_f_promo_code"] == ""
    assert at.session_state["guided_f_urgency"] == ""
    assert at.button(key="guided_next_btn").disabled is False


def test_branding_theme_options_and_stores_values():
    at = _open_funnel()
    _to_offer(at)
    _set(at, "guided_f_offer_text_input", "Big sale")
    at.button(key="guided_next_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 2
    assert at.button(key="guided_next_btn").disabled is False

    from tabs.funnel_tab import theme_options
    box = at.selectbox(key="guided_f_theme_input")
    assert list(box.options) == [theme_options[t] for t in
                                 ["fireworks", "lights", "confetti", "stars", "champagne"]]
    assert box.value == "fireworks"

    _set(at, "guided_f_brand_input", "Acme")
    at.selectbox(key="guided_f_theme_input").select("lights").run(timeout=30)
    _set(at, "guided_f_visible_input", "Scan me")
    assert at.session_state["guided_f_brand"] == "Acme"
    assert at.session_state["guided_f_theme"] == "lights"
    assert at.session_state["guided_f_visible"] == "Scan me"


def test_back_next_and_start_over_clear_guided_funnel_keys():
    at = _open_funnel()
    _to_offer(at)
    at.button(key="guided_back_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 0
    assert at.session_state["guided_generated"] is False
    assert at.text_input(key="guided_f_landing_url_input").value == "https://example.com"

    at.session_state["unrelated_key"] = "keep"
    _set(at, "guided_f_video_url_input", "https://example.com/v.mp4")
    at.button(key="guided_start_over_btn").click().run(timeout=30)
    assert not at.exception
    # Every funnel field is back to what a fresh funnel starts with
    fresh = _open_funnel()
    assert {k: at.session_state[k] for k in FUNNEL_KEYS} == {k: fresh.session_state[k] for k in FUNNEL_KEYS}
    assert at.session_state["guided_f_video_url"] != "https://example.com/v.mp4"
    assert at.session_state["guided_f_landing_url"] == ""
    assert at.session_state["unrelated_key"] == "keep"
    # Start over stays on the funnel, back at its first step
    assert at.session_state["guided_path"] == "funnel"
    assert at.session_state["guided_step"] == 0
    assert "guided_choose_greeting_btn" in _keys(at)


def test_generate_step_summary_no_download_then_one_download():
    at = _open_funnel()
    _to_generate(at)
    assert "guided_next_btn" not in _keys(at)
    assert "guided_back_btn" in _keys(at)
    assert "guided_generate_btn" in _keys(at)
    assert len(at.get("download_button")) == 0
    assert any("https://example.com" in m.value for m in at.markdown)

    at.button(key="guided_generate_btn").click().run(timeout=30)
    assert not at.exception
    assert at.session_state["guided_generated"] is True
    assert len(at.get("download_button")) == 1


def test_generate_uses_stored_values_and_visible_message(monkeypatch):
    from tabs import guided_funnel

    captured = {}

    def fake_render(funnel_data, visible_message):
        captured["data"] = funnel_data
        captured["visible"] = visible_message

    monkeypatch.setattr(guided_funnel, "render_funnel_result", fake_render)
    at = _open_funnel()
    _to_generate(at)
    at.button(key="guided_generate_btn").click().run(timeout=30)
    assert not at.exception

    data = captured["data"]
    assert data["landing_url"] == "https://example.com"
    assert data["headline"] == "🎁 EXCLUSIVE OFFER"
    assert data["offer_text"] == "Big sale"
    assert data["cta_text"] == "Shop Now →"
    assert data["brand"] == "Acme"
    assert data["theme"] == "fireworks"
    assert captured["visible"] == "Scan me"


def test_capitalised_landing_url_enables_next():
    at = _open_funnel()
    _set(at, "guided_f_landing_url_input", "Https://Google.com")
    assert at.button(key="guided_next_btn").disabled is False
    assert not any("landing_url" in w.value for w in at.warning)


def _page(at):
    return "\n".join(m.value for m in at.markdown)


def test_funnel_uses_stepper_and_shared_navigation_without_progress():
    at = _open_funnel()
    page = _page(at)
    assert '<ol class="qg-steps">' in page
    assert '<li class="now"><span class="n">1</span>Content</li>' in page
    assert "Get QR" in page
    assert len(at.get("progress")) == 0
    assert not any("Step 1 of 4" in c.value for c in at.caption)
    assert "guided_back_btn" not in _keys(at)
    assert at.button(key="guided_next_btn").label == "Next: Offer"
    assert at.button(key="guided_next_btn").proto.type == "primary"
    assert at.button(key="guided_start_over_btn").proto.type == "tertiary"


def test_funnel_next_disabled_until_required_fields():
    at = _open_funnel()
    assert at.button(key="guided_next_btn").disabled is True
    _set(at, "guided_f_landing_url_input", "https://example.com")
    assert at.button(key="guided_next_btn").disabled is False
    at.button(key="guided_next_btn").click().run(timeout=30)
    assert at.session_state["guided_step"] == 1
    assert "guided_back_btn" in _keys(at)
    assert at.button(key="guided_next_btn").label == "Next: Branding"


def test_funnel_step_render_has_no_step_caption():
    import re

    at = _open_funnel()
    seen = []

    def check():
        assert not at.exception
        assert len(at.get("progress")) == 0
        assert not any(re.search(r"Step \d of 4", c.value) for c in at.caption)
        seen.append(at.session_state["guided_step"])

    check()
    _to_offer(at)
    check()
    _set(at, "guided_f_offer_text_input", "Big sale")
    at.button(key="guided_next_btn").click().run(timeout=30)
    check()
    at.button(key="guided_next_btn").click().run(timeout=30)
    check()
    assert seen == [0, 1, 2, 3]
    assert "guided_next_btn" not in _keys(at)
