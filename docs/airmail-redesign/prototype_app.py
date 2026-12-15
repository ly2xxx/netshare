# Visual reference for docs/airmail-redesign.md (not part of the app).
# Run: copy streamlit/static/fonts beside it as static/fonts, and prototype_config.toml
# as .streamlit/config.toml, then `streamlit run prototype_app.py`.
import base64, io, html
import qrcode
import streamlit as st

st.set_page_config(page_title="QR Greeting", page_icon="✉️", layout="wide")

CSS = """
<style>
:root { --envelope:#F6F7F9; --paper:#FFFFFF; --ink:#1D2B4F; --postbox:#C7303C; --airmail:#2F5DA8; --pine:#2C6A55; --rule:#D3D9E3; }
.qg-steps { display:flex; gap:0; list-style:none; padding:0; margin:0.25rem 0 1.5rem; counter-reset: s; }
.qg-steps li { flex:1; display:flex; align-items:center; gap:.6rem; color:#6B7690; font-weight:700; position:relative; padding-right:.75rem; }
.qg-steps li::after { content:""; flex:1; height:2px; background:var(--rule); }
.qg-steps li:last-child::after { display:none; }
.qg-steps .n { width:2rem; height:2rem; border-radius:50%; display:grid; place-items:center; border:2px solid var(--rule); background:var(--paper); color:#6B7690; font-family:'Bricolage Grotesque'; }
.qg-steps li.done { color:var(--ink); } .qg-steps li.done .n { border-color:var(--ink); background:var(--ink); color:#fff; }
.qg-steps li.done::after { background:var(--ink); }
.qg-steps li.now { color:var(--postbox); } .qg-steps li.now .n { border-color:var(--postbox); background:var(--postbox); color:#fff; }
.qg-card { background:var(--paper); padding:6px; border-radius:6px;
  background-image: repeating-linear-gradient(-45deg, var(--postbox) 0 12px, var(--paper) 12px 20px, var(--airmail) 20px 32px, var(--paper) 32px 40px);
  box-shadow: 0 1px 2px rgba(29,43,79,.12), 0 8px 24px rgba(29,43,79,.08); max-width: 34rem; }
.qg-card-inner { background:var(--paper); border-radius:3px; padding:2rem 2.25rem 1.75rem; min-height: 16rem; position:relative; }
.qg-card .emblem { position:absolute; top:1.25rem; right:1.5rem; font-size:2.25rem; }
.qg-card .to { font-family:'Bricolage Grotesque'; font-weight:600; font-size:1.5rem; color:var(--ink); margin:0 0 1rem; }
.qg-card .msg { font-size:1.15rem; line-height:1.65; color:var(--ink); max-width:30em; white-space:pre-wrap; margin:0; }
.qg-card .from { text-align:right; margin:1.5rem 0 0; font-style:italic; color:#46557A; }
.qg-stampwrap { position:relative; display:inline-block; padding: 2.5rem 4.5rem 0 0; }
.qg-stamp { display:inline-block; padding:12px; background: radial-gradient(circle at center, transparent 5px, var(--paper) 5.5px) -9px -9px / 18px 18px; filter: drop-shadow(0 2px 3px rgba(29,43,79,.25)); }
.qg-stamp-inner { background:var(--paper); padding:10px 10px 6px; border:1px solid var(--rule); text-align:center; }
.qg-stamp-inner img { display:block; width:220px; height:220px; image-rendering:pixelated; }
.qg-stamp-inner .val { font-family:'Bricolage Grotesque'; font-weight:700; color:var(--postbox); font-size:.95rem; margin-top:4px; display:flex; justify-content:space-between; }
.qg-postmark { position:absolute; right:0; top:0; z-index:1; width:112px; height:112px; border-radius:50%; border:2.5px solid rgba(29,43,79,.55); color:rgba(29,43,79,.7); display:grid; place-items:center; text-align:center; transform: rotate(-14deg); font-family:'Bricolage Grotesque'; font-weight:600; line-height:1.15; font-size:.9rem; background: transparent; }
.qg-postmark::before { content:""; position:absolute; inset:6px; border-radius:50%; border:1px solid rgba(29,43,79,.4); }
.qg-postmark small { display:block; font-weight:600; font-size:.7rem; }
@media (max-width: 640px) { .qg-steps li:not(.now) { flex:0 0 auto; font-size:0; gap:0; } .qg-steps li:not(.now)::after { width:1rem; flex:0 0 1rem; } .qg-steps li:not(.now) .n { font-size:.9rem; } }
@media (prefers-reduced-motion: reduce) { * { transition:none !important; animation:none !important; } }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

st.title("Write a card")
st.caption("Pick an occasion, choose a look, write your words, then send it as a QR code.")
step = st.radio("proto step", [3, 4], horizontal=True, label_visibility="collapsed")
labels = ["Occasion", "Look", "Words", "Send"]
items = "".join(
    f'<li class="{"done" if i+1 < step else "now" if i+1 == step else ""}"><span class="n">{"✓" if i+1 < step else i+1}</span>{l}</li>'
    for i, l in enumerate(labels))
st.markdown(f'<ol class="qg-steps">{items}</ol>', unsafe_allow_html=True)

def card(frm, to, msg, emoji="❄️"):
    return (f'<div class="qg-card"><div class="qg-card-inner"><div class="emblem">{emoji}</div>'
            f'<p class="to">Dear {html.escape(to)},</p><p class="msg">{html.escape(msg)}</p>'
            f'<p class="from">— {html.escape(frm)}</p></div></div>')

if step == 3:
    left, right = st.columns([5, 6], gap="large")
    with left:
        st.subheader("Your words")
        c1, c2 = st.columns(2)
        frm = c1.text_input("From", "Sarah"); to = c2.text_input("To", "Mike")
        msg = st.text_area("Message", "Wishing you a magical holiday season filled with joy, laughter, and special moments with loved ones!", height=140)
        st.caption(f"{len(msg)} of 300 characters. Shorter messages make a code that is easier to scan.")
        st.text_input("Label printed under the QR (optional)", placeholder="Scan me")
    with right:
        st.markdown(card(frm, to, msg), unsafe_allow_html=True)
else:
    frm, to, msg = "Sarah", "Mike", "Wishing you a magical holiday season filled with joy!"
    qr = qrcode.QRCode(border=1, box_size=8); qr.add_data("https://qr-greeting.example/?tab=view&m=hello"); img = qr.make_image(fill_color="#1D2B4F", back_color="white")
    buf = io.BytesIO(); img.save(buf, format="PNG"); b64 = base64.b64encode(buf.getvalue()).decode()
    left, right = st.columns([5, 6], gap="large")
    with left:
        st.subheader("Ready to send")
        st.markdown(f'<div class="qg-stampwrap"><div class="qg-stamp"><div class="qg-stamp-inner"><img alt="QR code for your card to Mike" src="data:image/png;base64,{b64}"><div class="val"><span>❄️</span><span>For Mike</span></div></div></div>'
                    f'<div class="qg-postmark"><div>15 Dec<br>2026<small>QR Greeting</small></div></div></div>', unsafe_allow_html=True)
        st.download_button("Download QR code", buf.getvalue(), "greeting.png", type="primary")
        st.caption("Or share the link:")
        st.code("https://qr-greeting.example/?tab=view&m=hello", language=None)
    with right:
        st.markdown(card(frm, to, msg), unsafe_allow_html=True)
c1, _, c3 = st.columns([1, 2, 1])
c1.button("Back", width="stretch")
c3.button("Next: Send" if step == 3 else "Write another card", type="primary" if step == 3 else "secondary", width="stretch")
