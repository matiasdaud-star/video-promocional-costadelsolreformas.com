#!/usr/bin/env python3
"""Plantilla genérica de obra · Costa del Sol Reformas (estética nueva: azul marino y dorado).

Reutiliza las piezas del vídeo de la caseta (gancho con barrido, mapa, pasos numerados, antes/después,
subtítulos karaoke y tarjeta final). Cada obra define textos, voz y montaje en obras/<obra>/proyecto.py.

Uso: python3 render_obra.py OBRA FORMATO LANG CORTE [stills t1,t2,...]
  FORMATO: 9x16 | 4x5 | 1x1 | 16x9     LANG: es | en     CORTE: main (voz) | reel (30 s, música)
"""
import math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

PROJ = sys.argv[1] if len(sys.argv) > 1 else "arroyo"
sys.argv = [sys.argv[0]] + sys.argv[2:]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FMT = sys.argv[1] if len(sys.argv) > 1 else "9x16"
LANG = sys.argv[2] if len(sys.argv) > 2 else "es"
CUT = sys.argv[3] if len(sys.argv) > 3 else "main"
W, H = {"9x16": (1080, 1920), "4x5": (1080, 1350), "1x1": (1080, 1080), "16x9": (1920, 1080)}[FMT]
FPS = 30
WIDE = W > H
NAVY, NAVY_D = (11, 37, 69), (6, 15, 30)
GOLD, GOLD_L = (184, 138, 46), (217, 180, 92)
CREAM, WHITE = (246, 241, 232), (255, 255, 255)
WARM = (255, 214, 150)
CLIPS = os.path.join(ROOT, "clips")
ASSETS = os.path.join(HERE, PROJ, "assets")
IA = ASSETS

# zona segura: en vertical, reels/stories tapan arriba y abajo
if FMT == "9x16":
    SAFE_T, SAFE_B = 270, 1560
else:
    SAFE_T, SAFE_B = int(H * 0.07), int(H * 0.93)
CY = (SAFE_T + SAFE_B) / 2
U = 0.86 if WIDE else (0.92 if FMT == "1x1" else 1.0)

_f = {}
def font(name, size):
    k = (name, int(size * U))
    if k not in _f:
        _f[k] = ImageFont.truetype(os.path.join(ROOT, "fonts", name + ".ttf"), k[1])
    return _f[k]
SERIF, SERIF_I, SERIF_B = "CormorantGaramond-500", "CormorantGaramond-500i", "CormorantGaramond-600"
SANS, SANS_L, SANS_M, SANS_B = "Montserrat-400", "Montserrat-300", "Montserrat-500", "Montserrat-600"

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def ease_back(x):
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t
def lerp2(p, q, t): return (lerp(p[0], q[0], t), lerp(p[1], q[1], t))

T = {"ilus": ""}
PHONE = "612 286 273"
DEC = "," if LANG == "es" else "."
# ---------------- imágenes ----------------
def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.06)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * 1.02 + 2)))
    b = b.point(lambda v: int(v * 0.97))
    return Image.merge("RGB", (r, g, b))
_img = {}
def still(path):
    if path not in _img:
        _img[path] = grade(Image.open(path).convert("RGB"))
    return _img[path]
_cn = {}
def clip_frame(name, sec):
    d = os.path.join(CLIPS, name)
    if name not in _cn: _cn[name] = len([f for f in os.listdir(d) if f.endswith((".jpg", ".png"))])
    n = _cn[name]
    fi = clamp(sec * FPS, 0, n - 1)
    i = int(fi) + 1
    ext = ".png" if os.path.exists(os.path.join(d, f"{i:04d}.png")) else ".jpg"
    im = Image.open(os.path.join(d, f"{i:04d}{ext}")).convert("RGB")
    fr_ = fi - int(fi)
    if fr_ > 0.05 and i < n:      # cámara lenta: mezcla con el fotograma siguiente para que no salte
        im = Image.blend(im, Image.open(os.path.join(d, f"{i + 1:04d}{ext}")).convert("RGB"), fr_)
    return im if name.startswith("cg_mapa") else grade(im)

def place(im, zoom=1.0, fx=0.5, fy=0.5, maxr=None):
    """Encaja la imagen (vertical casi siempre) en el formato. Devuelve (fotograma, mapeo fuente→pantalla).
    Si el encuadre es muy distinto (vertical en 16:9), fondo desenfocado + imagen entera."""
    if maxr is None: maxr = 2.2 if WIDE else 3.2
    iw, ih = im.size
    ar_i, ar_f = iw / ih, W / H
    if max(ar_i / ar_f, ar_f / ar_i) < maxr:
        s = max(W / iw, H / ih) * zoom
        vw, vh = W / s, H / s
        cx = clamp(fx * iw, vw / 2, iw - vw / 2)
        cy = clamp(fy * ih, vh / 2, ih - vh / 2)
        a = 1 / s
        fr = im.transform((W, H), Image.AFFINE, (a, 0, cx - W / 2 * a, 0, a, cy - H / 2 * a), resample=Image.BICUBIC)
        ox, oy = cx - vw / 2, cy - vh / 2
        return fr, (lambda p: ((p[0] - ox) * s, (p[1] - oy) * s)), s
    sw_, sh_ = W // 10, H // 10
    sc_ = max(sw_ / iw, sh_ / ih)
    sm = im.resize((max(sw_, int(iw * sc_) + 1), max(sh_, int(ih * sc_) + 1)), Image.BILINEAR)
    bg = sm.crop(((sm.width - sw_) // 2, (sm.height - sh_) // 2, (sm.width - sw_) // 2 + sw_, (sm.height - sh_) // 2 + sh_))
    bg = bg.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC)
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    s = min(W / iw, H / ih) * 0.98 * zoom
    fg = im.resize((int(iw * s), int(ih * s)), Image.LANCZOS)
    ox, oy = (W - fg.width) // 2, (H - fg.height) // 2
    if fg.height > H:       # zoom > 1: recorta verticalmente según fy
        oy = int(lerp(0, H - fg.height, fy))
    bg.paste(fg, (ox, oy))
    return bg, (lambda p: (ox + p[0] * s, oy + p[1] * s)), s

def _vig():
    sm = Image.new("L", (96, 96)); px = sm.load()
    for y in range(96):
        for x in range(96):
            d = math.hypot((x - 48) / 48, (y - 48) / 48)
            px[x, y] = int(255 * clamp(1 - 0.6 * max(0, d - 0.5) ** 1.5))
    return sm.resize((W, H), Image.BICUBIC)
VIG = _vig()
BLACK = Image.new("RGB", (W, H), (0, 0, 0))
def vignette(fr): return Image.composite(fr, BLACK, VIG)
def _navybg():
    sm = Image.new("RGB", (96, 96)); px = sm.load()
    for y in range(96):
        for x in range(96):
            d = clamp(math.hypot((x - 48) / 60, (y - 40) / 70))
            px[x, y] = tuple(int(NAVY[i] * (1 - d) + NAVY_D[i] * d) for i in range(3))
    return sm.resize((W, H), Image.BICUBIC)
NAVYBG = _navybg()
def shade(fr, amount): return Image.blend(fr, BLACK, amount) if amount > 0 else fr
def new_layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def flat(fr, L):
    fr = fr.convert("RGBA"); fr.alpha_composite(L); return fr.convert("RGB")

# degradados arriba/abajo para que el texto se lea sobre vídeo
def _grad(top):
    g = Image.new("L", (1, 256))
    for y in range(256):
        v = y / 255 if top else 1 - y / 255
        g.putpixel((0, y), int(255 * clamp(1 - v * 1.6) ** 1.6 * 0.75))
    return g
GT = _grad(True).resize((W, int(H * 0.30)))
GB = _grad(False).resize((W, int(H * 0.34)))
def legibility(fr, top=1.0, bottom=1.0):
    if top > 0:
        fr.paste(BLACK.crop((0, 0, W, GT.height)), (0, 0), GT.point(lambda v: int(v * top)))
    if bottom > 0:
        fr.paste(BLACK.crop((0, 0, W, GB.height)), (0, H - GB.height), GB.point(lambda v: int(v * bottom)))
    return fr

# ---------------- texto ----------------
def text_w(txt, f, track=0):
    return sum(f.getlength(c) for c in txt) + track * (len(txt) - 1) if txt else 0

def draw_text(layer, txt, f, cx, y, fill, alpha=1.0, track=0, shadow=True, scale=1.0, align="c"):
    if alpha <= 0 or not txt: return
    a = int(255 * clamp(alpha))
    if scale != 1.0:
        tw = int(text_w(txt, f, track)) + 40; th = int(f.size * 1.6)
        tmp = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        draw_text(tmp, txt, f, tw / 2, th / 2, fill, alpha, track, shadow=False)
        tmp = tmp.resize((max(1, int(tw * scale)), max(1, int(th * scale))), Image.LANCZOS)
        if shadow:
            sh = Image.new("RGBA", tmp.size, (0, 0, 0, 0))
            sh.putalpha(tmp.getchannel("A").point(lambda v: int(v * 0.6)))
            sh = sh.filter(ImageFilter.GaussianBlur(10))
            layer.alpha_composite(sh, (int(cx - tmp.width / 2), int(y - tmp.height / 2 + 4)))
        layer.alpha_composite(tmp, (int(cx - tmp.width / 2), int(y - tmp.height / 2)))
        return
    d = ImageDraw.Draw(layer)
    tw = text_w(txt, f, track)
    x = cx - tw / 2 if align == "c" else (cx if align == "l" else cx - tw)
    if shadow:
        pad = int(f.size)
        bw, bh = int(tw + pad * 2), int(f.size * 2.2)
        sh = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); xx = pad
        for c in txt:
            sd.text((xx, bh / 2 + 3), c, font=f, fill=(0, 0, 0, int(a * 0.6)), anchor="lm")
            xx += f.getlength(c) + track
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), (int(x - pad), int(y - bh / 2)))
    for c in txt:
        d.text((x, y), c, font=f, fill=fill + (a,), anchor="lm")
        x += f.getlength(c) + track

def reveal(t, t0, t1, fade=0.35):
    if t < t0 or t > t1: return 0, 0
    ai = ease_out((t - t0) / fade)
    ao = 1 - ease_io((t - (t1 - fade * 0.8)) / (fade * 0.8))
    return min(ai, ao), (1 - ai) * 30

def gold_line(layer, cx, y, w, alpha, thick=3):
    if alpha <= 0 or w <= 0: return
    ImageDraw.Draw(layer).rectangle([cx - w / 2, y - thick / 2, cx + w / 2, y + thick / 2],
                                    fill=GOLD_L + (int(255 * alpha),))

def pill(layer, cx, cy, txt, f, alpha, pad=26, fill=NAVY_D, fg=GOLD_L, track=3):
    if alpha <= 0: return 0
    tw = text_w(txt, f, track); h = f.size * 1.9
    ImageDraw.Draw(layer).rounded_rectangle([cx - tw / 2 - pad, cy - h / 2, cx + tw / 2 + pad, cy + h / 2],
                                            radius=h / 2, fill=fill + (int(215 * alpha),),
                                            outline=GOLD + (int(255 * alpha),), width=2)
    draw_text(layer, txt, f, cx, cy, fg, alpha, track, shadow=False)
    return tw + 2 * pad

def ilus_tag(L, a):
    """Etiqueta discreta para las imágenes generadas (transparencia)."""
    f = font(SANS_M, 22)
    tw = text_w(T["ilus"], f, 2)
    x1 = W - (40 if not WIDE else 60); y = SAFE_T + 30 if FMT == "9x16" else SAFE_T + 10
    ImageDraw.Draw(L).rounded_rectangle([x1 - tw - 36, y - 20, x1, y + 20], radius=20, fill=(0, 0, 0, int(140 * a)))
    draw_text(L, T["ilus"], f, x1 - 18 - tw / 2, y, CREAM, a * 0.95, track=2, shadow=False)

def step_kicker(L, lt, d, n):
    """«02 · MONTAJE» arriba, como los pasos del vídeo de la pared de TV."""
    a, dy = reveal(lt, 0.05, d + 0.6, 0.35)
    if a <= 0: return
    y = SAFE_T + (70 if FMT == "9x16" else 45)
    fn, fl = font(SERIF_I, 88), font(SANS_B, 30)
    label = T["steps"][n - 1]
    wn, wl = text_w(f"{n:02d}", fn), text_w(label, fl, 6)
    gap = 34
    x = W / 2 - (wn + gap + wl) / 2
    draw_text(L, f"{n:02d}", fn, x + wn / 2, y + dy - 6, GOLD_L, a)
    ImageDraw.Draw(L).line([(x + wn + gap / 2, y - 26 + dy), (x + wn + gap / 2, y + 26 + dy)], fill=GOLD_L + (int(200 * a),), width=2)
    draw_text(L, label, fl, x + wn + gap + wl / 2, y + dy, CREAM, a, track=6)
    pg = clamp(lt / d)
    gold_line(L, W / 2 - (wn + gap + wl) / 2 + (wn + gap + wl) * pg / 2, y + 52, (wn + gap + wl) * pg, a * 0.9, thick=2)

# ---------------- iconos ----------------
def icon(L, kind, c, r, a):
    d = ImageDraw.Draw(L); col = GOLD_L + (int(255 * a),)
    x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], fill=NAVY_D + (int(225 * a),), outline=col, width=3)
    k = r * 0.5
    if kind == "socket":
        d.ellipse([x - k, y - k, x + k, y + k], outline=col, width=3)
        for sx in (-1, 1):
            d.ellipse([x + sx * k * 0.42 - 4, y - 4, x + sx * k * 0.42 + 4, y + 4], fill=col)
    elif kind == "bulb":
        d.ellipse([x - k * 0.8, y - k * 1.1, x + k * 0.8, y + k * 0.5], outline=col, width=3)
        d.rectangle([x - k * 0.38, y + k * 0.55, x + k * 0.38, y + k * 1.0], outline=col, width=3)
    elif kind == "ac":
        for i in range(3):
            ang = i * math.pi / 3
            dx, dy = math.cos(ang) * k * 1.05, math.sin(ang) * k * 1.05
            d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=col, width=3)
            for sgn in (-1, 1):
                ex, ey = x + sgn * dx * 0.7, y + sgn * dy * 0.7
                px_, py_ = -math.sin(ang) * k * 0.28, math.cos(ang) * k * 0.28
                d.line([(ex + sgn * dx * 0.2 + px_, ey + sgn * dy * 0.2 + py_), (ex, ey)], fill=col, width=2)
                d.line([(ex + sgn * dx * 0.2 - px_, ey + sgn * dy * 0.2 - py_), (ex, ey)], fill=col, width=2)
    elif kind == "bolt":
        pts = [(x + k * 0.2, y - k * 1.1), (x - k * 0.55, y + k * 0.15), (x - k * 0.02, y + k * 0.15),
               (x - k * 0.25, y + k * 1.1), (x + k * 0.6, y - k * 0.2), (x + k * 0.05, y - k * 0.2)]
        d.polygon(pts, outline=col, fill=None)
        d.line(pts + [pts[0]], fill=col, width=3)

def callout(L, kind, p, label, a, lt_in, side=1):
    """Icono anclado a un punto del vídeo real, con pulso y etiqueta."""
    if a <= 0: return
    d = ImageDraw.Draw(L)
    x, y = p
    for k in range(2):
        q = (lt_in * 0.9 - k * 0.45) % 1.0
        if lt_in > k * 0.45:
            rr = 16 + 60 * q
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=GOLD_L + (int(200 * (1 - q) * a),), width=3)
    d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=GOLD_L + (int(255 * a),))
    f = font(SANS_B, 30)
    tw = text_w(label, f, 3)
    r = 42
    lx = x + side * (110 + r)
    lx = clamp(lx, r + 30 + (tw + 50 if side < 0 else 0), W - r - 40 - (tw + 50 if side > 0 else 0))
    ly = y - 120
    pe = ease_out(lt_in / 0.4)
    ex, ey = lerp2((x, y), (lx, ly), pe)
    d.line([(x, y), (ex, ey)], fill=GOLD_L + (int(230 * a),), width=3)
    if pe > 0.6:
        aa = a * ease_out((pe - 0.6) / 0.4)
        icon(L, kind, (lx, ly), r, aa)
        bx = lx + side * (r + 14 + (tw + 40) / 2)
        pill(L, bx, ly, label, f, aa, pad=20, fg=WHITE)

# ---------------- escenas ----------------
def sc_hook(lt, d):
    """Terraza real vacía → barrido dorado → caseta-gimnasio (imagen ilustrativa) + pregunta."""
    w0, w1 = 0.55, 1.25
    a_im, _, _ = place(still(os.path.join(ASSETS, "terraza_vacia.jpg")), 1.10 - 0.04 * lt, 0.5, 0.55)
    b_im, _, _ = place(still(os.path.join(IA, "gym_exterior_b.png")), 1.04 + 0.03 * lt, 0.5, 0.55)
    p = ease_io((lt - w0) / (w1 - w0))
    xw = int(W * p)
    fr = a_im.copy()
    if xw > 0: fr.paste(b_im.crop((0, 0, xw, H)), (0, 0))
    fr = legibility(vignette(fr), 0.8, 1.0)
    T0 = w1 + 0.1
    if lt > T0: fr = shade(fr, 0.30 * ease_out((lt - T0) / 0.4))
    L = new_layer()
    if 0 < xw < W:
        ImageDraw.Draw(L).rectangle([xw - 3, 0, xw + 3, H], fill=GOLD_L + (255,))
        gl = new_layer(); ImageDraw.Draw(gl).rectangle([xw - 18, 0, xw + 18, H], fill=WARM + (120,))
        L.alpha_composite(gl.filter(ImageFilter.GaussianBlur(16)))
    if p > 0.5: ilus_tag(L, ease_out((p - 0.5) / 0.3))
    # pregunta con «pop»
    big = (150 if FMT == "9x16" else 128) * (0.92 if LANG == "en" else 1.0)
    yc = CY + (40 if FMT == "9x16" else 10)
    a1 = clamp(lt / 0.12)
    sc = 0.75 + 0.25 * ease_back(lt / 0.45)
    draw_text(L, T["hook1"], font(SERIF_I, big), W / 2, yc - big * 0.58, CREAM, a1, scale=sc)
    a2 = clamp((lt - 0.25) / 0.12); sc2 = 0.75 + 0.25 * ease_back((lt - 0.25) / 0.45)
    draw_text(L, T["hook2"], font(SERIF_I, big), W / 2, yc + big * 0.42, CREAM, a2, scale=sc2)
    a3, dy = reveal(lt, T0, d + 1, 0.35)
    gold_line(L, W / 2, yc + big * 1.05, 360 * ease_out((lt - T0) / 0.5), a3)
    draw_text(L, T["hook_sub"], font(SANS_M, 30), W / 2, yc + big * 1.05 + 55 + dy, GOLD_L, a3, track=6)
    return flat(fr, L)

def sc_map(lt, d, speed=1.0):
    fr = clip_frame(f"cg_mapa_{FMT}_{LANG}", lt * speed)
    L = new_layer()
    a, dy = reveal(lt, 0.3, d + 1, 0.4)
    draw_text(L, T["brief"], font(SANS_B, 30), W / 2, SAFE_T + 50 + dy, GOLD_L, a, track=8)
    gold_line(L, W / 2, SAFE_T + 92, 120 * ease_out((lt - 0.4) / 0.5), a, thick=2)
    return flat(fr, L)

def sc_clip(lt, d, name, t0=0.0, zoom=(1.0, 1.06), fx=0.5, fy=0.5, step=None, speed=1.0, calls=None, lift=False,
            title=None, ilus=False):
    z = lerp(zoom[0], zoom[1], clamp(lt / max(d, 0.1)))
    src = t0 + lt * speed
    im = clip_frame(name, src) if not name.endswith((".jpg", ".png")) else still(name)
    fr, mp, s = place(im, z, fx, fy)
    fr = legibility(vignette(fr), 1.0 if step or title else 0.4, 0.9)
    L = new_layer()
    if step: step_kicker(L, lt, d, step)
    if ilus: ilus_tag(L, ease_out(lt / 0.3))
    if title:
        a, dy = reveal(lt, 0.25, d + 1, 0.4)
        y = SAFE_T + (90 if FMT == "9x16" else 60)
        draw_text(L, title, font(SERIF_I, 92 if not WIDE else 80), W / 2, y + dy, CREAM, a)
    if calls:
        for c in calls:
            kf = c["keys"]          # [(seg_fuente, (x, y)), ...] en coordenadas de la imagen fuente
            if src < kf[0][0] - 0.01 or src > kf[-1][0] + 0.3: continue
            for (ta, pa), (tb, pb) in zip(kf, kf[1:] + [kf[-1]]):
                if src <= tb or tb == ta: break
            u = clamp((src - ta) / (tb - ta)) if tb > ta else 0
            pt = mp(lerp2(pa, pb, u))
            lt_in = (src - kf[0][0]) / speed
            al = ease_out(lt_in / 0.25) * (1 - ease_io((src - kf[-1][0]) / 0.3))
            callout(L, c["kind"], pt, c["label"], al, lt_in, c.get("side", 1))
    if lift: lift_overlay(L, lt, d, mp)
    return flat(fr, L)

def lift_overlay(L, lt, d, mp):
    """Trayectoria de la grúa (línea dorada discontinua que sube) + contador de 1.300 kg + chip del palé."""
    p0, p1 = mp((660, 1500)), mp((660, 230))
    pr = ease_io((lt - 0.15) / (d * 0.8))
    dd = ImageDraw.Draw(L)
    seg, n = 26, 0
    length = p0[1] - p1[1]
    yy = p0[1]
    while yy > p0[1] - length * pr:
        y2 = max(yy - seg, p0[1] - length * pr)
        dd.line([(p0[0], yy), (p0[0], y2)], fill=GOLD_L + (235,), width=5)
        yy -= seg * 1.8
    if pr > 0:
        y = p0[1] - length * pr
        dd.polygon([(p0[0] - 18, y + 14), (p0[0] + 18, y + 14), (p0[0], y - 14)], fill=GOLD_L + (255,))
    # contador
    v = 1300 * ease_out((lt - 0.2) / 1.4)
    txt = (f"{int(v):,}".replace(",", ".") if LANG == "es" else f"{int(v):,}") + " kg"
    a, dy = reveal(lt, 0.2, d + 1, 0.35)
    big = 150 if FMT == "9x16" else 118
    yb = CY + (180 if FMT == "9x16" else 120)
    if WIDE: yb = CY + 40
    if a > 0:
        g = new_layer(); bw_ = big * 2.6
        ImageDraw.Draw(g).ellipse([W / 2 - bw_, yb - big * 0.9, W / 2 + bw_, yb + big * 1.9], fill=(4, 12, 24, int(170 * a)))
        L.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    draw_text(L, txt, font(SERIF_B, big), W / 2, yb + dy, CREAM, a)
    draw_text(L, T["kg_sub"], font(SANS_M, 28), W / 2, yb + big * 0.62 + dy, GOLD_L, a, track=5)
    a2, dy2 = reveal(lt, 0.9, d + 1, 0.35)
    pill(L, W / 2, yb + big * 0.62 + 80 + dy2, T["pallet"], font(SANS_B, 26), a2, fg=WHITE)

def sc_wipe(lt, d, a_path, b_path, la, lb, step=None, ilus=False, w=(0.5, 1.3), fy=0.5):
    """Antes/después con barrido dorado (como la pared de TV)."""
    a_im, _, _ = place(still(a_path), 1.08 - 0.03 * lt, 0.5, fy)
    b_im, _, _ = place(still(b_path), 1.03 + 0.03 * lt, 0.5, fy)
    p = ease_io((lt - w[0]) / (w[1] - w[0]))
    xw = int(W * p)
    fr = a_im.copy()
    if xw > 0: fr.paste(b_im.crop((0, 0, xw, H)), (0, 0))
    fr = legibility(vignette(fr), 1.0, 0.9)
    L = new_layer()
    if 0 < xw < W:
        ImageDraw.Draw(L).rectangle([xw - 3, 0, xw + 3, H], fill=GOLD_L + (255,))
        gl = new_layer(); ImageDraw.Draw(gl).rectangle([xw - 18, 0, xw + 18, H], fill=WARM + (120,))
        L.alpha_composite(gl.filter(ImageFilter.GaussianBlur(16)))
    if step: step_kicker(L, lt, d, step)
    if ilus and p > 0.5: ilus_tag(L, ease_out((p - 0.5) / 0.3))
    y = CY + (H * 0.16 if not WIDE else H * 0.2)
    f = font(SANS_B, 32)
    a1 = clamp(lt / 0.2) * (1 - ease_io((lt - w[0] - 0.1) / 0.25))
    pill(L, W / 2, y, la, f, a1, pad=30, fg=WHITE)
    a2, dy = reveal(lt, w[1] - 0.1, d + 1, 0.25)
    if lb: pill(L, W / 2, y + dy, lb, f, a2, pad=30)
    return flat(fr, L)

def sc_gym(lt, d, w=(0.9, 1.7)):
    """Interior real terminado → gimnasio equipado (imagen ilustrativa) + frase."""
    fr = sc_wipe(lt, d, os.path.join(ASSETS, "interior_barnizado.jpg"), os.path.join(IA, "gym_interior_a.png"),
                 T["real"], "", ilus=True, w=w, fy=0.6)
    L = new_layer()
    a, dy = reveal(lt, w[1] + 0.1, d + 1, 0.45)
    big = 84 if FMT == "9x16" else (70 if not WIDE else 66)
    words = T["gym"].split(", ") if "," in T["gym"] else [T["gym"]]
    y = SAFE_T + (110 if FMT == "9x16" else 70)
    for i, ln in enumerate(words):
        draw_text(L, ln + ("," if i < len(words) - 1 else ""), font(SERIF_I, big), W / 2, y + i * big * 1.05 + dy, CREAM, a)
    return flat(fr, L)

# --- plano animado de la caseta (cotas del fabricante: 4,50 × 4,50 m exterior, 18,6 m² útiles)
def dim(L, p, q, prog, a, label, off=(0, 0), size=34):
    if prog <= 0 or a <= 0: return
    d = ImageDraw.Draw(L); col = GOLD_L + (int(255 * a),)
    e = lerp2(p, q, prog)
    ang = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = -math.sin(ang), math.cos(ang)
    d.line([p, e], fill=col, width=3)
    for c in ((p, e) if prog >= 1 else (p,)):
        d.line([(c[0] - nx * 14, c[1] - ny * 14), (c[0] + nx * 14, c[1] + ny * 14)], fill=col, width=3)
    if prog < 1: d.ellipse([e[0] - 6, e[1] - 6, e[0] + 6, e[1] + 6], fill=col)
    m = lerp2(p, q, 0.5)
    pa = a * ease_out((prog - 0.3) / 0.5)
    if pa > 0:
        f = font(SANS_B, size); tw = text_w(label, f, 2)
        bx, by = m[0] + off[0], m[1] + off[1]
        d.rounded_rectangle([bx - tw / 2 - 18, by - f.size * 0.85, bx + tw / 2 + 18, by + f.size * 0.85], radius=f.size,
                            fill=NAVY + (int(235 * pa),), outline=GOLD_L + (int(255 * pa),), width=2)
        draw_text(L, label, f, bx, by, WHITE, pa, track=2, shadow=False)

def sc_plan(lt, d):
    u = lambda a0, a1: clamp((lt / d - a0) / (a1 - a0))   # fases relativas a la duración
    fr = NAVYBG.copy()
    L = new_layer(); dd = ImageDraw.Draw(L)
    # cuadrícula técnica tenue
    ga = int(26 * ease_out(u(0, 0.1)))
    for gx in range(0, W, 60): dd.line([(gx, 0), (gx, H)], fill=GOLD_L + (ga // 2,), width=1)
    for gy in range(0, H, 60): dd.line([(0, gy), (W, gy)], fill=GOLD_L + (ga // 2,), width=1)
    # geometría
    if WIDE:
        S = (SAFE_B - SAFE_T) * 0.62; cx, cy = W * 0.34, CY + 20
    elif FMT == "9x16":
        S = W * 0.58; cx, cy = W / 2, CY + 25
    elif FMT == "4x5":
        S = (SAFE_B - SAFE_T) * 0.44; cx, cy = W / 2, CY + 95
    else:
        S = (SAFE_B - SAFE_T) * 0.40; cx, cy = W / 2, CY + 95
    x0, y0, x1, y1 = cx - S / 2, cy - S / 2, cx + S / 2, cy + S / 2
    k = S / 4.50                       # px por metro
    wall = max(6, 0.12 * k)            # grosor visual de muro (exagerado para leerse)
    # título
    a, dy = reveal(lt, 0.15, d + 1, 0.4)
    if WIDE:
        tx, ty = W * 0.72, SAFE_T + 140
    else:
        tx, ty = W / 2, SAFE_T + (80 if FMT == "9x16" else 40)
    draw_text(L, T["plan_k"], font(SANS_B, 28), tx, ty + dy, GOLD_L, a, track=8)
    draw_text(L, T["plan_t"], font(SERIF_I, 96 if not WIDE else 88), tx, ty + 78 + dy, CREAM, a)
    draw_text(L, T["plan_sub"], font(SANS_M, 26), tx, ty + 145 + dy, GOLD_L, a * 0.9, track=5)
    # muros: el perímetro se dibuja
    pw = ease_io(u(0.05, 0.32))
    per = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    tot = 4 * S; drawn = tot * pw; pts = [per[0]]
    for (ax, ay), (bx, by) in zip(per, per[1:]):
        sl = math.hypot(bx - ax, by - ay)
        if drawn >= sl: pts.append((bx, by)); drawn -= sl
        else: pts.append((ax + (bx - ax) * drawn / sl, ay + (by - ay) * drawn / sl)); break
    if pw > 0:
        dd.line(pts, fill=CREAM + (255,), width=int(wall), joint="curve")
        dd.line([(px_ + 0, py_) for px_, py_ in pts], fill=GOLD_L + (255,), width=2)
    # relleno suelo
    fa = ease_out(u(0.3, 0.45))
    if fa > 0:
        dd.rectangle([x0 + wall / 2, y0 + wall / 2, x1 - wall / 2, y1 - wall / 2], fill=GOLD + (int(38 * fa),))
        for i in range(1, 15):         # tarima
            yy = y0 + wall / 2 + i * (S - wall) / 15
            dd.line([(x0 + wall / 2, yy), (x1 - wall / 2, yy)], fill=GOLD_L + (int(28 * fa),), width=1)
    # puerta doble (1,62 m) en la fachada inferior, ventanas (0,87 m) en los laterales
    pa = ease_out(u(0.3, 0.42))
    if pa > 0:
        dw = 1.62 * k; dx0 = cx - dw / 2
        dd.rectangle([dx0, y1 - wall, dx0 + dw, y1 + wall], fill=NAVY + (255,))
        leaf = dw / 2
        sw = ease_out(u(0.34, 0.48))
        for side in (-1, 1):
            hx = cx + side * leaf      # bisagra
            ang = math.radians(90 * sw)
            ex = hx - side * leaf * math.cos(ang); ey = y1 - leaf * math.sin(ang)
            dd.line([(hx, y1), (ex, ey)], fill=GOLD_L + (int(255 * pa),), width=3)
            bb = [hx - leaf, y1 - leaf, hx + leaf, y1 + leaf]
            if sw > 0.02:
                if side < 0: dd.arc(bb, 270, 270 + 90 * sw, fill=GOLD_L + (int(150 * pa),), width=2)
                else: dd.arc(bb, 270 - 90 * sw, 270, fill=GOLD_L + (int(150 * pa),), width=2)
        ww = 0.87 * k
        for xw_ in (x0, x1):
            wy0 = cy - ww / 2
            dd.rectangle([xw_ - wall / 2 - 1, wy0, xw_ + wall / 2 + 1, wy0 + ww], fill=NAVY + (255,))
            for off in (-wall / 3, 0, wall / 3):
                dd.line([(xw_ + off, wy0), (xw_ + off, wy0 + ww)], fill=GOLD_L + (int(255 * pa),), width=2)
    # cotas que cuentan
    ph = u(0.32, 0.52)
    dim(L, (x0, y1 + 70), (x1, y1 + 70), ease_io(ph), 1.0, num(4.5 * ease_out(ph)) + " m", off=(0, 0))
    pv = u(0.42, 0.62)
    dim(L, (x0 - 70, y1), (x0 - 70, y0), ease_io(pv), 1.0, num(4.5 * ease_out(pv)) + " m", off=(0, 0))
    # superficie útil
    pm = u(0.58, 0.75)
    if pm > 0:
        v = 18.6 * ease_out(pm)
        draw_text(L, num(v, 1) + " m²", font(SERIF_B, int(S * 0.20 / U) if not WIDE else int(S * 0.19 / U)), cx, cy - S * 0.08,
                  CREAM, ease_out(pm * 2))
        draw_text(L, T["m2"], font(SANS_B, 28), cx, cy + S * 0.07, GOLD_L, ease_out(pm * 2), track=8)
    # instalación: iconos en el plano
    pi_ = u(0.72, 0.88)
    if pi_ > 0:
        r = max(26, S * 0.06)
        items = [("bulb", (cx, y0 + S * 0.24), 0.0), ("socket", (x0 + S * 0.16, cy + S * 0.28), 0.25),
                 ("socket", (x1 - S * 0.16, cy + S * 0.28), 0.4), ("ac", (x1 - S * 0.2, y0 + S * 0.14), 0.55)]
        for kind, c, dl in items:
            aa = ease_back(clamp((pi_ - dl * 0.6) / 0.45))
            if aa > 0: icon(L, kind, c, r * min(1, aa), clamp(aa))
    # fichas
    pc = u(0.62, 0.8)
    chips = [f"{T['height']} {num(2.43)} m", f"{T['door']} {num(1.62)} × {num(1.88)}", T["win"]]
    f = font(SANS_B, 26 if not WIDE else 26)
    if WIDE:
        for i, ch in enumerate(chips):
            al = ease_out(clamp((pc - i * 0.15) / 0.4))
            pill(L, tx, ty + 300 + i * 90 + (1 - al) * 20, ch, f, al, pad=26, fg=WHITE)
    else:   # fila de fichas bajo el título (abajo quedan los subtítulos)
        fs = font(SANS_B, 22)
        ws = [text_w(c, fs, 2) + 44 for c in chips]
        gap = 14
        x = W / 2 - (sum(ws) + gap * (len(ws) - 1)) / 2
        yb = ty + (215 if FMT == "9x16" else 190)
        for i, (ch, wch) in enumerate(zip(chips, ws)):
            al = ease_out(clamp((pc - i * 0.15) / 0.4))
            pill(L, x + wch / 2, yb + (1 - al) * 16, ch, fs, al, pad=22, fg=WHITE, track=2)
            x += wch + gap
    return flat(fr, L)

LOGO = Image.open(os.path.join(ROOT, "brand", "logo-blanco-nuevo.png")).convert("RGBA")
def sc_end(lt, d, bg=None, ilus=True):
    if bg:      # la cocina renovada sigue visible detrás de la tarjeta final
        im, _, _ = place(src(bg), 1.04 + 0.02 * lt, 0.5, 0.5)
        base = Image.blend(im, NAVYBG, 0.58).convert("RGBA")
    else:
        base = NAVYBG.copy().convert("RGBA")
    L = new_layer()
    cx = W / 2
    if not WIDE:
        big = FMT == "9x16"
        top = SAFE_T + (40 if big else 0)
        span = SAFE_B - top
        y_logo = top + span * 0.12
        y_t = top + span * (0.33 if big else 0.34)
        y_s = y_t + (105 if big else 85); y_line = y_s + (70 if big else 55)
        y_cta = y_line + (120 if big else 85); y_cs = y_cta + (70 if big else 60)
        y_btn = y_cs + (150 if big else 110); y_url = y_btn + (140 if big else 115)
        logo_sc = 1.5 if big else 0.95
    else:
        big = False
        y_logo = SAFE_T + 120; y_t = SAFE_T + 330; y_s = y_t + 75; y_line = y_s + 45
        y_cta = y_line + 70; y_cs = y_cta + 52; y_btn = y_cs + 95; y_url = y_btn + 95
        logo_sc = 0.8
    if FMT == "1x1":
        logo_sc = 0.7; y_logo = SAFE_T + 75; y_t = SAFE_T + 240; y_s = y_t + 78; y_line = y_s + 45
        y_cta = y_line + 62; y_cs = y_cta + 52; y_btn = y_cs + 92; y_url = y_btn + 98
    la = ease_out((lt - 0.1) / 0.7)
    if la > 0:
        sc = logo_sc * (0.94 + 0.06 * la)
        lg = LOGO.resize((int(LOGO.width * sc), int(LOGO.height * sc)), Image.LANCZOS)
        lg.putalpha(lg.getchannel("A").point(lambda v: int(v * la)))
        L.alpha_composite(lg, (int(cx - lg.width / 2), int(y_logo - lg.height / 2)))
    a, dy = reveal(lt, 0.4, d + 5, 0.5)
    tsize = (112 if len(T["end_t"]) < 16 else 98) * (1.2 if big else 1.0)
    draw_text(L, T["end_t"], font(SERIF_I, tsize), cx, y_t + dy, CREAM, a)
    draw_text(L, T["end_s"], font(SANS_M, 26), cx, y_s + dy, GOLD_L, a, track=4)
    gold_line(L, cx, y_line, 420 * ease_out((lt - 0.8) / 0.7), 1.0, thick=2)
    a, dy = reveal(lt, 1.1, d + 5, 0.5)
    draw_text(L, T["cta"], font(SERIF, 64 if big else 56), cx, y_cta + dy, CREAM, a)
    draw_text(L, T["cta_sub"], font(SANS_M, 24), cx, y_cs + dy, GOLD_L, a, track=3)
    a, dy = reveal(lt, 1.6, d + 5, 0.5)
    if a:
        pulse = 1 + 0.025 * math.sin((lt - 1.6) * 5) if lt > 2.2 else 1
        bk = 1.15 if big else 1.0
        bw, bh = 560 * U * pulse * bk, 112 * U * pulse * bk; by = y_btn + dy
        ImageDraw.Draw(L).rounded_rectangle([cx - bw / 2, by - bh / 2, cx + bw / 2, by + bh / 2], radius=bh / 2,
                                            fill=GOLD + (int(255 * a),))
        draw_text(L, PHONE, font(SANS_B, 54), cx, by, WHITE, a, track=3, shadow=False)
    a, dy = reveal(lt, 2.0, d + 5, 0.5)
    draw_text(L, T["url"], font(SANS, 36), cx, y_url + dy, CREAM, a, track=2)
    if bg and ilus: ilus_tag(L, 0.9)
    base.alpha_composite(L)
    return base.convert("RGB")


# ---------------- escenas genéricas de obra ----------------
def src(spec, lt=0.0):
    """spec: ("clip", nombre, segundo) o ruta de imagen."""
    if isinstance(spec, tuple): return clip_frame(spec[1], spec[2] + lt * (spec[3] if len(spec) > 3 else 0))
    return still(spec)

def sc_hook_obra(lt, d, a, b, w=(0.55, 1.25), fy=0.5, ilus=False):
    """Antes → barrido dorado → después, con la pregunta/frase del gancho."""
    w0, w1 = w
    a_im, _, _ = place(src(a, lt), 1.10 - 0.04 * lt, 0.5, fy)
    b_im, _, _ = place(src(b, lt), 1.04 + 0.03 * lt, 0.5, fy)
    p = ease_io((lt - w0) / (w1 - w0))
    xw = int(W * p)
    fr = a_im.copy()
    if xw > 0: fr.paste(b_im.crop((0, 0, xw, H)), (0, 0))
    fr = legibility(vignette(fr), 0.8, 1.0)
    T0 = w1 + 0.1
    if lt > T0: fr = shade(fr, 0.30 * ease_out((lt - T0) / 0.4))
    L = new_layer()
    if 0 < xw < W:
        ImageDraw.Draw(L).rectangle([xw - 3, 0, xw + 3, H], fill=GOLD_L + (255,))
        gl = new_layer(); ImageDraw.Draw(gl).rectangle([xw - 18, 0, xw + 18, H], fill=WARM + (120,))
        L.alpha_composite(gl.filter(ImageFilter.GaussianBlur(16)))
    if ilus and p > 0.5: ilus_tag(L, ease_out((p - 0.5) / 0.3))
    big = (150 if FMT == "9x16" else 128) * T.get("hook_k", 1.0)
    yc = CY + (40 if FMT == "9x16" else 10)
    a1 = clamp(lt / 0.12); sc = 0.75 + 0.25 * ease_back(lt / 0.45)
    draw_text(L, T["hook1"], font(SERIF_I, big), W / 2, yc - big * 0.58, CREAM, a1, scale=sc)
    a2 = clamp((lt - 0.25) / 0.12); sc2 = 0.75 + 0.25 * ease_back((lt - 0.25) / 0.45)
    draw_text(L, T["hook2"], font(SERIF_I, big), W / 2, yc + big * 0.42, CREAM, a2, scale=sc2)
    a3, dy = reveal(lt, T0, d + 1, 0.35)
    gold_line(L, W / 2, yc + big * 1.05, 360 * ease_out((lt - T0) / 0.5), a3)
    draw_text(L, T["hook_sub"], font(SANS_M, 30), W / 2, yc + big * 1.05 + 55 + dy, GOLD_L, a3, track=6)
    if lt < w0 + 0.2 and T.get("before"):
        pill(L, W / 2, CY + H * 0.27, T["before"], font(SANS_B, 30), clamp(lt / 0.2) * (1 - ease_io((lt - w0) / 0.2)), pad=26, fg=WHITE)
    return flat(fr, L)

def sc_map(lt, d, speed=1.0):
    fr = clip_frame(f"{MAP_CLIP}_{FMT}_{LANG}", lt * speed)
    L = new_layer()
    a, dy = reveal(lt, 0.3, d + 1, 0.4)
    draw_text(L, T["brief"], font(SANS_B, 30), W / 2, SAFE_T + 50 + dy, GOLD_L, a, track=8)
    gold_line(L, W / 2, SAFE_T + 92, 120 * ease_out((lt - 0.4) / 0.5), a, thick=2)
    return flat(fr, L)

def sc_wipe_obra(lt, d, a, b, la, lb, step=None, w=(0.5, 1.3), fy=0.5):
    a_im, _, _ = place(src(a), 1.08 - 0.03 * lt, 0.5, fy)
    b_im, _, _ = place(src(b), 1.03 + 0.03 * lt, 0.5, fy)
    p = ease_io((lt - w[0]) / (w[1] - w[0]))
    xw = int(W * p)
    fr = a_im.copy()
    if xw > 0: fr.paste(b_im.crop((0, 0, xw, H)), (0, 0))
    fr = legibility(vignette(fr), 1.0, 0.9)
    L = new_layer()
    if 0 < xw < W:
        ImageDraw.Draw(L).rectangle([xw - 3, 0, xw + 3, H], fill=GOLD_L + (255,))
        gl = new_layer(); ImageDraw.Draw(gl).rectangle([xw - 18, 0, xw + 18, H], fill=WARM + (120,))
        L.alpha_composite(gl.filter(ImageFilter.GaussianBlur(16)))
    if step: step_kicker(L, lt, d, step)
    y = CY + (H * 0.16 if not WIDE else H * 0.2)
    f = font(SANS_B, 32)
    a1 = clamp(lt / 0.2) * (1 - ease_io((lt - w[0] - 0.1) / 0.25))
    pill(L, W / 2, y, la, f, a1, pad=30, fg=WHITE)
    a2, dy = reveal(lt, w[1] - 0.1, d + 1, 0.25)
    if lb: pill(L, W / 2, y + dy, lb, f, a2, pad=30)
    return flat(fr, L)

def sc_ia(lt, d, a, b, la, w=(0.6, 1.4), fy=0.5):
    """Real → barrido → propuesta generada con IA (con etiqueta «Imagen ilustrativa») y frase arriba."""
    fr = sc_wipe_obra(lt, d, a, b, la, "", w=w, fy=fy)
    L = new_layer()
    p = ease_io((lt - w[0]) / (w[1] - w[0]))
    if p > 0.5: ilus_tag(L, ease_out((p - 0.5) / 0.3))
    al, dy = reveal(lt, w[1] + 0.1, d + 1, 0.45)
    big = 84 if FMT == "9x16" else (70 if not WIDE else 66)
    y = SAFE_T + (130 if FMT == "9x16" else 80)
    for i, ln in enumerate(T["ia_t"].split("|")):
        draw_text(L, ln.strip(), font(SERIF_I, big), W / 2, y + i * big * 1.08 + dy, CREAM, al)
    return flat(fr, L)

def check(L, c, r, a, prog):
    d = ImageDraw.Draw(L); x, y = c
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD + (int(255 * a),))
    p1, p2, p3 = (x - r * 0.45, y + r * 0.02), (x - r * 0.1, y + r * 0.36), (x + r * 0.5, y - r * 0.34)
    if prog > 0:
        q = lerp2(p1, p2, clamp(prog / 0.4))
        d.line([p1, q], fill=WHITE + (int(255 * a),), width=max(3, int(r * 0.16)))
        if prog > 0.4:
            q2 = lerp2(p2, p3, clamp((prog - 0.4) / 0.6))
            d.line([p2, q2], fill=WHITE + (int(255 * a),), width=max(3, int(r * 0.16)))

def sc_scope(lt, d, bg, items_at):
    """Fondo real desenfocado + lista del alcance de la obra con checks dorados (marcados según la voz)."""
    im, _, _ = place(src(bg, lt), 1.12 + 0.03 * lt, 0.5, 0.5)
    fr = im.filter(ImageFilter.GaussianBlur(14))
    fr = Image.blend(fr, NAVYBG, 0.62)
    L = new_layer()
    a, dy = reveal(lt, 0.15, d + 1, 0.4)
    top = SAFE_T + (120 if FMT == "9x16" else (40 if not WIDE else 30))
    draw_text(L, T["scope_k"], font(SANS_B, 30), W / 2, top + dy, GOLD_L, a, track=8)
    gold_line(L, W / 2, top + 42, 120 * ease_out((lt - 0.3) / 0.5), a, thick=2)
    tsz = 96 if FMT == "9x16" else (82 if not WIDE else 76)
    draw_text(L, T["scope_t"], font(SERIF_I, tsz), W / 2, top + 42 + tsz * 0.9 + dy, CREAM, a)
    items = T["scope"]
    fs = font(SANS_M, 40 if FMT == "9x16" else 34)
    lh = (118 if FMT == "9x16" else (92 if FMT == "4x5" else 80)) * U
    y0 = top + 42 + tsz * 1.9 + lh * 0.4
    maxw = max(text_w(it, fs, 2) for it in items)
    r = 26 * U
    x0 = W / 2 - (maxw + r * 2 + 30) / 2
    for i, it in enumerate(items):
        t0 = items_at[i] if i < len(items_at) else items_at[-1] + 0.4 * (i - len(items_at) + 1)
        al = ease_out((lt - t0) / 0.35)
        if al <= 0: continue
        y = y0 + i * lh + (1 - al) * 18
        ImageDraw.Draw(L).rounded_rectangle([x0 - 26, y - lh * 0.40, x0 + maxw + r * 2 + 56, y + lh * 0.40], radius=lh * 0.2,
                                            fill=NAVY_D + (int(150 * al),), outline=GOLD + (int(120 * al),), width=1)
        check(L, (x0 + r, y), r, al, (lt - t0 - 0.1) / 0.4)
        draw_text(L, it, fs, x0 + r * 2 + 30, y, WHITE, al, track=2, shadow=False, align="l")
    return flat(fr, L)

# ---------------- obra: textos, voz y montaje ----------------
exec(open(os.path.join(HERE, PROJ, "proyecto.py"), encoding="utf-8").read())
def shot_frame(s, t): return s["fn"](t - s["t"], s["d"], **s["kw"])
def render_core(t):
    idx = max(i for i, s in enumerate(SHOTS) if t >= s["t"])
    s = SHOTS[idx]
    fr = shot_frame(s, t)
    lt = t - s["t"]
    if idx > 0 and lt < s["fade"]:
        fr = Image.blend(shot_frame(SHOTS[idx - 1], t), fr, ease_io(lt / s["fade"]))
    return fr

# ---------------- subtítulos karaoke ----------------
def build_caps():
    caps = []
    for i, at in enumerate(VO_AT):
        parts = [p.strip() for p in VO_TXT[i].split("|")]
        L_ = VO_LEN[i] - 0.25
        tot = sum(len(p) for p in parts)
        acc = 0
        for p in parts:
            a = at + 0.1 + L_ * acc / tot
            acc += len(p)
            b = at + 0.1 + L_ * acc / tot
            caps.append([a, b + 0.12, p])
    caps.sort()
    for c, nx in zip(caps, caps[1:]): c[1] = min(c[1], nx[0])
    return [tuple(c) for c in caps]
CAPS = build_caps()
CAP_Y = SAFE_B - (60 if FMT == "9x16" else 40)

def wrap(words, f, maxw):
    lines, cur = [], []
    for w in words:
        if cur and text_w(" ".join(cur + [w]), f) > maxw:
            lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines

def draw_caps(L, t):
    f = font(SANS_B, 44 if FMT == "9x16" else 40)
    for a, b, txt in CAPS:
        if not (a <= t < b): continue
        if t >= SHOTS[-1]["t"] + 0.3: return        # en la tarjeta final no
        words = txt.split()
        lt, dur = t - a, max(0.3, b - a - 0.15)
        al = ease_out(lt / 0.15) * (1 - ease_io((t - (b - 0.1)) / 0.1))
        wts = [len(w) + 1 for w in words]; tot = sum(wts)
        acc, cur_i = 0, len(words) - 1
        for i, wt in enumerate(wts):
            acc += wt
            if lt < dur * 0.92 * acc / tot: cur_i = i; break
        lines = wrap(words, f, min(W * 0.86, 990 if not WIDE else 1300))
        sp = f.getlength(" ")
        k = 0
        lh = f.size * 1.35
        for li, ln in enumerate(lines):
            y = CAP_Y - (len(lines) - 1 - li) * lh + (1 - ease_out(lt / 0.2)) * 12
            lw = text_w(" ".join(ln), f)
            x = W / 2 - lw / 2
            for w in ln:
                ww = text_w(w, f)
                draw_text(L, w, f, x + ww / 2, y, GOLD_L if k == cur_i else WHITE, al)
                x += ww + sp; k += 1

def render_frame(t):
    fr = render_core(t)
    if CAPS:
        L = new_layer(); draw_caps(L, t); fr = flat(fr, L)
    return fr

def main():
    out_dir = os.path.join(HERE, PROJ, "out")
    os.makedirs(out_dir, exist_ok=True)
    name = f"{PROJ}_{CUT}_{FMT}_{LANG}"
    if len(sys.argv) > 4 and sys.argv[4] == "stills":
        sd = os.path.join(out_dir, "stills"); os.makedirs(sd, exist_ok=True)
        for ts in map(float, sys.argv[5].split(",")):
            render_frame(ts).save(os.path.join(sd, f"{name}_{ts:05.2f}.jpg"), quality=86)
        return
    out = os.path.join(out_dir, name + "_video.mp4")
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-level", "4.2",
                          "-g", "60", "-maxrate", "25M", "-bufsize", "40M", "-pix_fmt", "yuv420p",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out],
                         stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(i / FPS).tobytes())
        if i % 150 == 0: print(f"{name} {i}/{n}", flush=True)
    p.stdin.close(); p.wait()
    print("OK", out, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
