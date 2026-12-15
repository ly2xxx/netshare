"""components.check_background_url, which replaced the Create tab's URL callback."""
from tabs import components


def test_check_background_url_empty_invalid_valid():
    assert components.check_background_url("") == (None, "")
    assert components.check_background_url("   ") == (None, "")
    assert components.check_background_url(None) == (None, "")
    status, message = components.check_background_url("not-a-url")
    assert status == "invalid" and message
    status, message = components.check_background_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    assert status == "valid" and message
    assert components.check_background_url("https://example.com/clip.mp4")[0] == "valid"


def test_old_component_helpers_are_absent():
    assert not hasattr(components, "render_qr_generation_flow")
    assert not hasattr(components, "render_theme_selector")
    assert not hasattr(components, "validate_custom_url_callback")
