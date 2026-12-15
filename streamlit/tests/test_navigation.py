"""Unit tests for utils.navigation: which tab the app opens on."""
from utils.navigation import ALL_TABS, initial_tab, visible_tabs


def test_all_tabs_and_visible_tabs():
    assert ALL_TABS == ["demo", "scan", "examples", "funnel", "batch", "about"]
    assert visible_tabs(False) == ["demo", "scan", "examples", "funnel", "about"]
    assert visible_tabs(True) == ALL_TABS


def test_priority_tab_wins_then_tab_then_remembered_then_demo():
    visible = visible_tabs(False)
    assert initial_tab({"_tab": "scan", "tab": "examples"}, visible, remembered="about") == "scan"
    assert initial_tab({"tab": "examples"}, visible, remembered="about") == "examples"
    assert initial_tab({}, visible, remembered="about") == "about"
    assert initial_tab({"_tab": "nope", "tab": ""}, visible, remembered="about") == "about"
    assert initial_tab({}, visible) == "demo"


def test_hidden_and_unknown_values_are_skipped():
    hidden = visible_tabs(False)
    assert initial_tab({"_tab": "batch"}, hidden) == "demo"
    assert initial_tab({"_tab": "unknown"}, hidden) == "demo"
    assert initial_tab({"_tab": "batch"}, visible_tabs(True)) == "batch"
    assert initial_tab({}, hidden, remembered="batch") == "demo"


def test_legacy_integer_indexes():
    hidden = visible_tabs(False)
    assert initial_tab({"_tab": "2"}, hidden) == "scan"
    assert initial_tab({"tab": 1}, hidden) == "demo"
    assert initial_tab({"tab": "create"}, hidden) == "demo"
    assert initial_tab({"_tab": "1"}, hidden) == "demo"
    assert initial_tab({"_tab": "99", "tab": "scan"}, hidden) == "scan"
    assert initial_tab({"_tab": "5", "tab": "scan"}, hidden) == "scan"
    assert initial_tab({"_tab": "5", "tab": "scan"}, visible_tabs(True)) == "batch"


def test_query_param_list_uses_first_value():
    assert initial_tab({"_tab": ["scan", "create"]}, visible_tabs(False)) == "scan"


def test_from_or_message_opens_demo_before_remembered():
    visible = visible_tabs(False)
    assert initial_tab({"from": "A"}, visible, remembered="about") == "demo"
    assert initial_tab({"message": "Hi"}, visible, remembered="about") == "demo"
    assert initial_tab({"from": ["A"]}, visible, remembered="about") == "demo"
    assert initial_tab({"from": "  "}, visible, remembered="about") == "about"
    assert initial_tab({"_tab": "scan", "from": "A"}, visible) == "scan"
