"""Unit tests for the guided flow's pure helpers (utils/wizard.py)."""
from utils.wizard import (
    prefill_from_params,
    FUNNEL_STEPS,
    is_http_url,
    missing_funnel_fields,
    GREETING_STEPS,
    get_step,
    go_back,
    go_next,
    missing_greeting_fields,
    progress_fraction,
    reset_guided,
    start_path,
    strip_html,
)


def test_greeting_steps():
    assert GREETING_STEPS == ["theme", "background", "message", "generate"]


def test_start_path_sets_greeting_state():
    state = {"guided_step": 3, "guided_generated": True}
    start_path(state, "greeting")
    assert state["guided_path"] == "greeting"
    assert state["guided_step"] == 0
    assert state["guided_generated"] is False


def test_get_step_defaults_to_zero_and_returns_stored_value():
    assert get_step({}) == 0
    assert get_step({"guided_step": 2}) == 2


def test_go_back_clamps_at_zero_and_clears_generated():
    state = {"guided_step": 0, "guided_generated": True}
    go_back(state)
    assert state["guided_step"] == 0
    assert state["guided_generated"] is False

    state = {"guided_step": 2, "guided_generated": True}
    go_back(state)
    assert state["guided_step"] == 1
    assert state["guided_generated"] is False


def test_go_next_clamps_at_last_step_and_clears_generated():
    state = {"guided_step": 3, "guided_generated": True}
    go_next(state, 4)
    assert state["guided_step"] == 3
    assert state["guided_generated"] is False

    state = {"guided_step": 1, "guided_generated": True}
    go_next(state, 4)
    assert state["guided_step"] == 2
    assert state["guided_generated"] is False


def test_progress_fraction():
    assert progress_fraction(0, 4) == 0.25
    assert progress_fraction(3, 4) == 1.0


def test_strip_html_without_tags_and_with_tags():
    assert strip_html("plain") == ("plain", False)
    assert strip_html("<b>Hello</b> world") == ("Hello world", True)


def test_missing_greeting_fields_order_and_whitespace():
    assert missing_greeting_fields({"from": " ", "to": "", "message": None}) == ["from", "to", "message"]
    assert missing_greeting_fields({"to": "B"}) == ["from", "message"]
    assert missing_greeting_fields({"from": "A", "to": "B", "message": "Hi"}) == []


def test_reset_guided_deletes_only_guided_keys():
    state = {"guided_path": "greeting", "guided_step": 1, "unrelated": "keep"}
    reset_guided(state)
    assert state == {"unrelated": "keep"}


def test_funnel_steps_and_is_http_url():
    assert FUNNEL_STEPS == ["content", "offer", "branding", "generate"]
    assert is_http_url("http://example.com") is True
    assert is_http_url("https://example.com") is True
    assert is_http_url("example.com") is False
    assert is_http_url("ftp://example.com") is False
    assert is_http_url("") is False


def test_missing_funnel_fields_order_http_and_optional_fields():
    assert missing_funnel_fields({}) == ["landing_url", "headline", "offer_text", "cta_text"]
    fields = {"landing_url": "https://example.com", "headline": " ", "offer_text": "Deal", "cta_text": "Buy"}
    assert missing_funnel_fields(fields) == ["headline"]
    assert missing_funnel_fields({**fields, "landing_url": "example.com"}) == ["landing_url", "headline"]
    complete = {**fields, "headline": "Hi"}
    assert missing_funnel_fields(complete) == []
    assert missing_funnel_fields({**complete, "promo_code": "", "urgency": None}) == []


def test_is_http_url_ignores_scheme_case():
    assert is_http_url("Https://Google.com") is True
    assert is_http_url("HTTP://example.com") is True
    assert missing_funnel_fields({"landing_url": "Https://Google.com", "headline": "H",
                                  "offer_text": "O", "cta_text": "C"}) == []


def test_prefill_from_params_sets_fields_appends_url_and_opens_words():
    state = {}
    warnings = prefill_from_params(state, {
        "from": "A", "to": "B", "message": "Hi", "url": "https://e.test",
        "theme": "general", "background": "Christmas-Animation1.gif",
    }, ["Christmas-Animation1.gif"], [])
    assert warnings == []
    assert state["guided_g_from"] == "A"
    assert state["guided_g_to"] == "B"
    assert state["guided_g_message"] == "Hi\nhttps://e.test"
    assert state["guided_g_theme"] == "general"
    assert state["guided_g_background"] == "Christmas-Animation1.gif"
    assert state["guided_prefilled"] is True
    assert state["guided_step"] == 2


def test_prefill_from_params_runs_once_and_leaves_omitted_fields():
    state = {"guided_g_to": "Old"}
    assert prefill_from_params(state, {"from": ["A", "ignored"]}, [], []) == []
    assert state["guided_g_from"] == "A"
    assert state["guided_g_to"] == "Old"
    assert "guided_g_message" not in state
    snapshot = dict(state)
    assert prefill_from_params(state, {"from": "Z", "to": "Y"}, [], []) == []
    assert state == snapshot


def test_prefill_without_card_params_does_nothing():
    state = {}
    assert prefill_from_params(state, {"tab": "demo", "from": "  "}, [], []) == []
    assert state == {}


def test_prefill_unknown_background_warns_without_setting_and_private_kept_is_kept():
    state = {}
    warnings = prefill_from_params(state, {"background": "missing.gif"}, ["a.gif"], [])
    assert "guided_g_background" not in state
    assert len(warnings) == 1 and "missing.gif" in warnings[0]

    state = {}
    name = "keep/letter-background-design-01.jpg"
    assert prefill_from_params(state, {"background": name}, [], [name]) == []
    assert state["guided_g_background"] == name

    state = {}
    assert prefill_from_params(state, {"background": "https://youtu.be/x"}, [], []) == []
    assert state["guided_g_background"] == "https://youtu.be/x"
