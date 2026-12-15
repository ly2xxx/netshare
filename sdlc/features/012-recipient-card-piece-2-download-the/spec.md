<!-- sdlc stage=spec model=deepseek-v4.1-flash:cloud from=intent.md,docs/recipient-and-stamp.md#rules-for-every-piece,docs/recipient-and-stamp.md#facts-the-plan-must-not-guess,docs/recipient-and-stamp.md#done,docs/recipient-and-stamp.md#piece-2@2e135d2 -->
## Summary
Adds a pure `stamp_png(...)` helper that wraps an existing greeting QR in the approved airmail stamp layout and returns downloadable PNG bytes. The Send step and every open example get a secondary stamp-download button under the existing QR download, with translated labels and download logging; unreadable QR input omits only the stamp button.

## Behaviour
1. Given a real `components.build_greeting_qr` PNG for a plain greeting, when `stamp_png(qr_png, to_name, date_text)` returns, then the returned PNG is larger than the source QR PNG.
2. Given the stamp from criterion 1, when it is decoded with `zxingcpp.read_barcodes` as Scan does, then `parse_greeting` returns the same `from`, `to`, and `theme` as the source greeting.
3. Given real `components.build_greeting_qr` output for the densest all-sides image with a visible message, when `stamp_png` returns, then the returned PNG is larger than the source QR PNG.
4. Given the stamp from criterion 3, when it is decoded with `zxingcpp.read_barcodes` as Scan does, then `parse_greeting` returns the same `from`, `to`, and `theme` as the source greeting.
5. Given a readable QR, when `stamp_png` returns, then the QR keeps its native pixel size: the QR area’s width and height in the stamp equal the source QR’s width and height.
6. Given a readable QR, when `stamp_png` returns, then the top-left pixel of the stamp is `config.PALETTE["envelope"]`.
7. Given a readable QR of width `W`, when `stamp_png` returns, then it uses `u = max(8, W // 40)` with a `3u` paper margin, a `5u` label band inside a `rule` border, and a `3u` perforation band of envelope-coloured half-circles on all four edges.
8. Given a readable QR and `to_name`, when `stamp_png` returns, then `For <to_name>` is right-aligned in postbox red under the code.
9. Given a readable QR and a `to_name` outside Latin-1, when `stamp_png` returns, then it uses the first loadable font among `NotoSansCJK-Regular.ttc`, `WenQuanYiMicroHei.ttf`, `msyh.ttf`, or `simhei.ttf`, otherwise the default font.
10. Given a readable QR and `date_text`, when `stamp_png` returns, then a double-ring postmark of diameter `0.42 × W` containing `date_text` and `"QR Greeting"` is drawn in ink at alpha 153, rotated 14° anticlockwise, in the top-right space added outside the stamp so it does not overlap QR modules.
11. Given the bundled Bricolage font cannot be opened, when `stamp_png` runs, then it falls back to `ImageFont.load_default(size=...)` and still returns PNG bytes.
12. Given a readable QR, when `stamp_png` returns, then the envelope background is opaque and the returned bytes are a PNG.
13. Given `qr_png` is unreadable, including `b"PNG"` or empty bytes, when `stamp_png` is called, then it raises `ValueError`.
14. Given the Send step and `stamp_png` succeeds, when it renders, then `guided_download_stamp_btn` is present under `guided_download_btn` with type `secondary`.
15. Given the Send step and `stamp_png` succeeds, when it renders, then the stamp button uses label `_("guided.flow.download_stamp")`, file name `qr-greeting-stamp.png`, mime `image/png`, and width `stretch`.
16. Given the Send step and `stamp_png` raises `ValueError`, when it renders, then no `guided_download_stamp_btn` appears and the existing QR download remains.
17. Given `guided_download_stamp_btn` is clicked with `log_download` monkeypatched, when the click is processed, then `log_download` is called with `qr-greeting-stamp.png`.
18. Given an open example with key `{key}` and stamp generation succeeds, when it renders, then `examples_download_stamp_{key}` is present after `examples_download_{key}` with type `secondary`.
19. Given that open example, when it renders, then the stamp button uses label `_("examples_tab.download_stamp")`, file name `example-{key}-stamp.png`, and mime `image/png`.
20. Given an open example where stamp generation raises `ValueError`, when it renders, then no `examples_download_stamp_{key}` appears and the existing `examples_download_{key}` remains.
21. Given `examples_download_stamp_{key}` is clicked with `log_download` monkeypatched, when the click is processed, then `log_download` is called with `example-{key}-stamp.png`.
22. Given `streamlit/translations.json`, when `guided.flow.download_stamp` and `examples_tab.download_stamp` are resolved, then `en` is `"Download stamp"` and `zh` is `"下载邮票"`.
23. Given the existing tests that use fake PNGs (`FAKE_PNG`/`b"PNG"`) and expect one download button, when the suite runs, then those tests still pass unchanged because `stamp_png` raises `ValueError` and the stamp button is omitted.

## Interfaces
- `streamlit/utils/stamp_image.py`: new pure module. Add `stamp_png(qr_png: bytes, to_name: str, date_text: str) -> bytes`. It imports PIL and `config.PALETTE`, never Streamlit, raises `ValueError` when `qr_png` is unreadable, uses only `config.PALETTE` colours, and uses the approved font fallbacks.
- `streamlit/tabs/guided_greeting.py`, `_render_generate_step`: when `stamp = stamp_png(png_bytes, to_name, date_text)` succeeds, add `st.download_button(label=_("guided.flow.download_stamp"), data=stamp, file_name="qr-greeting-stamp.png", mime="image/png", key="guided_download_stamp_btn", type="secondary", width="stretch", on_click=log_download, args=("qr-greeting-stamp.png",))` under `guided_download_btn`. Do not add it when `stamp_png` raises `ValueError`.
- `streamlit/tabs/examples_tab.py`: for an open example `{key}`, after `examples_download_{key}`, when `stamp_png` succeeds using the example’s QR bytes, recipient name, and the date text already used for that example’s on-screen stamp, add `st.download_button(label=_("examples_tab.download_stamp"), data=stamp, file_name=f"example-{key}-stamp.png", mime="image/png", key=f"examples_download_stamp_{key}", type="secondary", on_click=log_download, args=(f"example-{key}-stamp.png",))`. Do not add it when `stamp_png` raises `ValueError`.
- `streamlit/translations.json`: add `guided.flow.download_stamp` and `examples_tab.download_stamp` under `en` as `"Download stamp"` and under `zh` as `"下载邮票"`.
- Screen changes in `app.py` and `tabs/*.py` must add no colour literals; `tests/test_theme_config.py` must keep passing.

## Out of scope
- The Marketing Funnel’s flow and its view (`render_funnel_view`).
- Batch.
- `greeting_formats.py` and `qr/generator.py`.
- New background files.
- Changes to the on-screen stamp’s design or any new visual direction; the downloadable PNG copies the approved stamp layout.

## Open questions
None
