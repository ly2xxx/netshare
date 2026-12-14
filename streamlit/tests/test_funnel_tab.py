"""The Marketing Funnel tab's shared result renderer."""
from streamlit.testing.v1 import AppTest


def _render_sample_funnel_result():
    from tabs.funnel_tab import render_funnel_result
    render_funnel_result(
        {
            "brand": "Acme",
            "theme": "fireworks",
            "video_url": "",
            "offer_text": "Big sale",
            "headline": "Spring offer",
            "cta_text": "Shop Now →",
            "landing_url": "https://example.com",
            "promo_code": "SAVE10",
            "urgency": "Today only",
        },
        "Scan me",
    )


def test_render_funnel_result_shows_one_download_button():
    at = AppTest.from_function(_render_sample_funnel_result).run(timeout=30)
    assert not at.exception
    assert len(at.get("download_button")) == 1
    assert any("Spring offer" in m.value for m in at.markdown)


def _render_funnel_tab():
    from tabs import funnel_tab
    funnel_tab.render()


def test_funnel_tab_generate_still_renders_result():
    at = AppTest.from_function(_render_funnel_tab).run(timeout=30)
    assert not at.exception
    at.text_input(key="funnel_landing_input").input("https://example.com").run(timeout=30)
    at.button(key="funnel_generate_btn").click().run(timeout=30)
    assert not at.exception
    assert len(at.get("download_button")) == 1
