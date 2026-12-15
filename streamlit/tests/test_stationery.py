"""Unit tests for utils.stationery: step bar, card and stamp HTML."""
import base64
import re

from utils.stationery import card_html, stamp_html, stepper_html


def test_stepper_html_marks_done_now_and_future_steps():
    out = stepper_html(["Occasion", "Look", "Words", "Send"], 2)
    assert out.startswith('<ol class="qg-steps">') and out.endswith("</ol>")
    items = re.findall(r'<li class="([a-z]*)"><span class="n">([^<]*)</span>([^<]*)</li>', out)
    assert items == [
        ("done", "✓", "Occasion"),
        ("done", "✓", "Look"),
        ("now", "3", "Words"),
        ("", "4", "Send"),
    ]


def test_stepper_html_escapes_labels():
    out = stepper_html(["<script>", "Look"], 0)
    assert "&lt;script&gt;" in out
    assert "<script>" not in out


def test_card_html_structure_empty_values_and_escaping():
    out = card_html("<b>From</b>", "<i>To</i>", "<script>x</script>", "<em>❄️</em>")
    assert out.startswith('<div class="qg-card"><div class="qg-card-inner">')
    assert '<div class="to">Dear &lt;i&gt;To&lt;/i&gt;,</div>' in out
    assert '<div class="from">— &lt;b&gt;From&lt;/b&gt;</div>' in out
    assert '<div class="msg">&lt;script&gt;x&lt;/script&gt;</div>' in out
    assert "<script>" not in out and "<em>" not in out

    empty = card_html("", "", "", "")
    assert "Dear ," in empty
    assert "— " in empty
    assert "None" not in empty


def test_stamp_html_embeds_base64_alt_and_postmark_outside_img():
    png = b"\x89PNG\r\n\x1a\n"
    out = stamp_html(png, "<b>Bob</b>", "❄️", "2026-12-15 <x>")
    b64 = base64.b64encode(png).decode("ascii")
    assert f'src="data:image/png;base64,{b64}"' in out
    assert 'alt="QR code for &lt;b&gt;Bob&lt;/b&gt;"' in out
    assert "For &lt;b&gt;Bob&lt;/b&gt;" in out
    postmark = out.index('<div class="qg-postmark">')
    assert "2026-12-15 &lt;x&gt;" in out[postmark:]
    assert "QR Greeting" in out[postmark:]
    img_end = out.index(">", out.index("<img"))
    stamp_end = out.index("</div></div>", img_end)
    assert postmark > stamp_end
    assert "<b>" not in out
