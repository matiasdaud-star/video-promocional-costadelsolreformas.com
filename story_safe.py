"""Story-safe mode (AD_STORY=1): keeps text clear of the Instagram/Facebook
story UI (profile bar at the top, reply bar at the bottom) while the footage
stays full-bleed. Call apply(globals(), bottom=...) after importing render."""
import os
from PIL import Image, ImageDraw
import render as R

ON = os.environ.get("AD_STORY") == "1"
TOP_SHIFT, TOP_END = 70, 700        # text above y=700 moves down, up to +70 px at the very top
_bottom = None                      # (start_y, shift): text at or below start_y moves up by shift

def safe_y(y):
    if y < TOP_END:
        return y + TOP_SHIFT * (1 - max(y, 0) / TOP_END)
    if _bottom and y >= _bottom[0]:
        return y - _bottom[1]
    return y

_draw_text, _gold_line = R.draw_text, R.gold_line

def draw_text(layer, txt, f, cx, y, *a, **k):
    return _draw_text(layer, txt, f, cx, safe_y(y), *a, **k)

def gold_line(layer, cx, y, *a, **k):
    return _gold_line(layer, cx, safe_y(y), *a, **k)

def endcard(t, under):
    """Same end card as render.endcard, laid out inside the story safe area."""
    lt = t - R.END
    base = Image.blend(under, R.ENDBG, R.ease_io(lt / 0.7)) if lt < 0.7 else R.ENDBG.copy()
    layer = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
    cx, E = R.W / 2, R.ENDTXT
    la = R.ease_out((lt - 0.35) / 0.9)
    if la > 0:
        sc = 1.45 * (0.94 + 0.06 * la)
        lg = R.LOGO.resize((int(R.LOGO.width * sc), int(R.LOGO.height * sc)), Image.LANCZOS)
        lg.putalpha(lg.getchannel("A").point(lambda v: int(v * la)))
        layer.alpha_composite(lg, (int(cx - lg.width / 2), int(560 - lg.height / 2)))
    _gold_line(layer, cx, 870, 520 * R.ease_out((lt - 1.0) / 0.9), 1.0, thick=2)
    a, dy = R.reveal(t, R.END + 1.3, R.TOTAL + 5)
    _draw_text(layer, E["title"], R.font(R.SERIF, 96), cx, 980 + dy, R.CREAM, a)
    _draw_text(layer, E["sub"], R.font(R.SANS_M, 26), cx, 1062 + dy, R.GOLD_L, a, track=4)
    a, dy = R.reveal(t, R.END + 1.9, R.TOTAL + 5)
    if a:
        bw, bh, by = 640, 124, 1220 + dy
        ImageDraw.Draw(layer).rounded_rectangle([cx - bw / 2, by - bh / 2, cx + bw / 2, by + bh / 2],
                                                radius=bh / 2, fill=R.GOLD + (int(255 * a),))
        _draw_text(layer, E["phone"], R.font(R.SANS_B, E["phone_size"]), cx, by, (255, 255, 255), a, track=3, shadow=False)
    a, dy = R.reveal(t, R.END + 2.4, R.TOTAL + 5)
    _draw_text(layer, "costadelsolreformas.com", R.font(R.SANS, 40), cx, 1365 + dy, R.CREAM, a, track=2)
    a, dy = R.reveal(t, R.END + 2.9, R.TOTAL + 5)
    _draw_text(layer, E["zones"], R.font(R.SANS_L, 26), cx, 1470 + dy, R.CREAM, a * 0.8, track=1)
    _draw_text(layer, E["trust"], R.font(R.SANS_M, 26), cx, 1520 + dy, R.GOLD_L, a, track=1)
    base = base.convert("RGBA")
    base.alpha_composite(layer)
    return base.convert("RGB")

def apply(g, bottom=None):
    global _bottom
    if not ON:
        return
    _bottom = bottom
    R.draw_text, R.gold_line, R.endcard = draw_text, gold_line, endcard
    for name, fn in (("draw_text", draw_text), ("gold_line", gold_line)):
        if name in g:
            g[name] = fn
