#!/usr/bin/env python3
"""Felicitación Navidad / Año Nuevo 2027 · Costa del Sol Reformas.

«Gracias por confiarnos tu casa»: gancho antes/después en el primer segundo,
12 obras que encienden las 12 ventanas de una fachada dibujada en oro,
2026 → 2027 con chispas, plano de villa con fuegos (Higgsfield) y cierre comercial.

Uso: python3 render_navidad.py FORMATO LANG FINAL [stills t1,t2,...]
  FORMATO: 9x16 | 4x5 | 1x1 | 16x9      LANG: es | en      FINAL: navidad | nuevo
"""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FMT = sys.argv[1] if len(sys.argv) > 1 else "9x16"
LANG = sys.argv[2] if len(sys.argv) > 2 else "es"
FINAL = sys.argv[3] if len(sys.argv) > 3 else "navidad"
W, H = {"9x16": (1080, 1920), "4x5": (1080, 1350), "1x1": (1080, 1080), "16x9": (1920, 1080)}[FMT]
FPS = 30
WIDE = W > H
NAVY, NAVY_D = (11, 37, 69), (6, 15, 30)
GOLD, GOLD_L = (184, 138, 46), (217, 180, 92)
CREAM = (246, 241, 232)
WARM = (255, 214, 150)

# zona segura (stories/reels tapan arriba y abajo en vertical)
if FMT == "9x16":
    SAFE_T, SAFE_B = 270, 1560
else:
    SAFE_T, SAFE_B = int(H * 0.07), int(H * 0.93)
CY = (SAFE_T + SAFE_B) / 2
U = 0.86 if WIDE else 1.0          # escala tipográfica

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

# ---------------- textos ----------------
T = {
 "es": dict(
    antes="ASÍ NOS LO ENCONTRAMOS", despues="ASÍ LO ENTREGAMOS",
    gracias="Gracias", gracias_sub="POR CONFIARNOS VUESTRA CASA",
    montage="2026 · VUESTRAS CASAS, NUESTRO ORGULLO",
    labels=["Pared TV · Benahavís", "Cocina con isla", "Baño en dorado", "Villa · Nagüeles",
            "Cocina negra", "Terraza nocturna", "Baño LED", "Salón-cocina",
            "Jardín y terraza", "Baño completo", "Cocina blanca", "Exterior"],
    facade="12 casas. 12 historias.", facade_sub="GRACIAS POR ABRIRNOS LA PUERTA",
    bye="Gracias,", hello="Hola,",
    villa="Nos vemos en", villa_y="2027",
    navidad=("Feliz Navidad", "Y PRÓSPERO 2027"), nuevo=("¡Feliz 2027!", "QUE ESTE AÑO ESTRENES CASA"),
    cta="Reserva ya tu reforma de 2027", cta_sub="PRESUPUESTO GRATIS · RESPUESTA EN 24 H",
    url="costadelsolreformas.com"),
 "en": dict(
    antes="THIS IS HOW WE FOUND IT", despues="THIS IS HOW WE HANDED IT OVER",
    gracias="Thank you", gracias_sub="FOR TRUSTING US WITH YOUR HOME",
    montage="2026 · YOUR HOMES, OUR PRIDE",
    labels=["TV wall · Benahavís", "Island kitchen", "Gold-detail bathroom", "Villa · Nagüeles",
            "Black kitchen", "Night terrace", "LED bathroom", "Open-plan living",
            "Garden & terrace", "Full bathroom", "White kitchen", "Outdoor living"],
    facade="12 homes. 12 stories.", facade_sub="THANK YOU FOR OPENING YOUR DOORS",
    bye="Goodbye,", hello="Hello,",
    villa="See you in", villa_y="2027",
    navidad=("Merry Christmas", "AND A PROSPEROUS 2027"), nuevo=("Happy 2027!", "MAY THIS BE YOUR NEW-HOME YEAR"),
    cta="Book your 2027 renovation now", cta_sub="FREE QUOTE · REPLY WITHIN 24 H",
    url="costadelsolreformas.com/en"),
}[LANG]
PHONE = "612 286 273"

# ---------------- timeline ----------------
T_WIPE0, T_WIPE1 = 0.85, 1.55       # barrido antes → después
T_GR = 1.6                          # «Gracias»
T_MON = 3.6                         # empieza el carrusel de obras
SHOT = 0.72                         # duración de cada obra
N = 12
T_FAC = T_MON + SHOT * (N - 1) + 0.25   # la última obra se encoge a la fachada  (≈11.8)
T_FLIP = T_FAC + 3.0                # 2026 → 2027
T_VILLA = T_FLIP + 2.4              # plano Higgsfield
T_END = T_VILLA + 4.6               # tarjeta final
TOTAL = T_END + 5.0                 # ≈ 26.8 s

# ---------------- imágenes ----------------
_img = {}
def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.07)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * 1.03 + 2)))
    b = b.point(lambda v: int(v * 0.96))
    return Image.merge("RGB", (r, g, b))
def load(name):
    if name not in _img:
        _img[name] = grade(Image.open(os.path.join(HERE, "obras", name + ".jpg")).convert("RGB"))
    return _img[name]

def cover(im, w, h, zoom=1.0, fx=0.5, fy=0.5):
    iw, ih = im.size
    s = max(w / iw, h / ih) * zoom
    vw, vh = w / s, h / s
    cx = clamp(fx * iw, vw / 2, iw - vw / 2)
    cy = clamp(fy * ih, vh / 2, ih - vh / 2)
    a = 1 / s
    return im.transform((int(w), int(h)), Image.AFFINE, (a, 0, cx - w / 2 * a, 0, a, cy - h / 2 * a),
                        resample=Image.BICUBIC)

def fill_frame(im, zoom=1.0, fx=0.5, fy=0.5, maxr=None):
    if maxr is None: maxr = 2.2 if WIDE else 3.2
    """Imagen a pantalla completa. Si el encuadre es muy distinto, fondo desenfocado + imagen entera."""
    iw, ih = im.size
    ar_i, ar_f = iw / ih, W / H
    if max(ar_i / ar_f, ar_f / ar_i) < maxr:
        return cover(im, W, H, zoom, fx, fy)
    bg = cover(im, W // 8, H // 8).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC)
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    s = min(W / iw, H / ih) * zoom * 0.98
    fg = im.resize((int(iw * s), int(ih * s)), Image.LANCZOS)
    bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return bg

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

def shade(fr, amount):
    return Image.blend(fr, BLACK, amount) if amount > 0 else fr

# ---------------- texto ----------------
def text_w(txt, f, track=0):
    return sum(f.getlength(c) for c in txt) + track * (len(txt) - 1) if txt else 0

def draw_text(layer, txt, f, cx, y, fill, alpha=1.0, track=0, shadow=True, scale=1.0):
    if alpha <= 0 or not txt: return
    a = int(255 * clamp(alpha))
    if scale != 1.0:   # texto escalado (para «pop»): dibuja en capa aparte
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
    x = cx - text_w(txt, f, track) / 2
    if shadow:
        sh = Image.new("RGBA", layer.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); xx = x
        for c in txt:
            sd.text((xx, y + 3), c, font=f, fill=(0, 0, 0, int(a * 0.6)), anchor="lm")
            xx += f.getlength(c) + track
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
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
    if alpha <= 0: return
    tw = text_w(txt, f, track); h = f.size * 1.9
    ImageDraw.Draw(layer).rounded_rectangle([cx - tw / 2 - pad, cy - h / 2, cx + tw / 2 + pad, cy + h / 2],
                                            radius=h / 2, fill=fill + (int(205 * alpha),),
                                            outline=GOLD + (int(255 * alpha),), width=2)
    draw_text(layer, txt, f, cx, cy, fg, alpha, track, shadow=False)

# ---------------- partículas ----------------
rnd = random.Random(2027)
SNOW = [(rnd.random(), rnd.random(), rnd.uniform(1.2, 3.6), rnd.uniform(0.02, 0.07), rnd.random() * 6.28)
        for _ in range(int(140 * W * H / (1080 * 1920)) + 60)]
def snow(layer, t, alpha):
    if alpha <= 0: return
    d = ImageDraw.Draw(layer)
    for x0, y0, r, sp, ph in SNOW:
        y = ((y0 + t * sp) % 1.05 - 0.025) * H
        x = (x0 * W + math.sin(t * 0.9 + ph) * 18) % W
        tw = 0.55 + 0.45 * math.sin(t * 3 + ph * 2)
        a = int(255 * alpha * tw * 0.8)
        d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD_L + (a,))

def bursts_def(t0, centers, seed):
    r = random.Random(seed); out = []
    for i, (cx, cy) in enumerate(centers):
        st = t0 + i * 0.22
        parts = [(r.uniform(0, 6.283), r.uniform(0.55, 1.0)) for _ in range(46)]
        out.append((st, cx, cy, parts))
    return out
def bursts(layer, t, defs, size):
    d = ImageDraw.Draw(layer)
    for st, cx, cy, parts in defs:
        lt = t - st
        if lt < 0 or lt > 1.6: continue
        p = ease_out(lt / 1.1)
        fade = 1 - clamp((lt - 0.6) / 1.0)
        for ang, spd in parts:
            rr = size * spd * p
            x = cx + math.cos(ang) * rr
            y = cy + math.sin(ang) * rr + 60 * lt * lt          # gravedad
            for k in range(3):                                   # estela
                rk = rr * (1 - 0.07 * (k + 1))
                xk = cx + math.cos(ang) * rk; yk = cy + math.sin(ang) * rk + 60 * lt * lt
                a = int(255 * fade * (0.5 - 0.15 * k))
                d.ellipse([xk - 2, yk - 2, xk + 2, yk + 2], fill=GOLD_L + (max(0, a),))
            a = int(255 * fade)
            s = 3.2 * (1 - 0.4 * p) + 1
            d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 236, 190, a))

# ---------------- fachada ----------------
# casa moderna de dos plantas, 12 ventanas (3 filas × 4)
def facade_geom():
    avail_h = (SAFE_B - SAFE_T) * (0.56 if not WIDE else 0.62)
    fw = min(W * 0.92, avail_h * 1.2)
    fh = fw * (0.95 if FMT == "9x16" else 0.80)
    cx = W / 2
    top = CY - fh / 2 + (H * 0.02 if not WIDE else 0)
    x0, x1 = cx - fw / 2, cx + fw / 2
    roof = top + fh * 0.08
    wins = []
    cols, rows = 4, 3
    gx0, gx1 = x0 + fw * 0.08, x1 - fw * 0.08
    gy0, gy1 = roof + fh * 0.10, top + fh * 0.86
    cw = (gx1 - gx0) / cols; rh = (gy1 - gy0) / rows
    for r in range(rows):
        for c in range(cols):
            wx = gx0 + c * cw + cw * 0.12; wy = gy0 + r * rh + rh * 0.12
            wins.append((wx, wy, cw * 0.76, rh * 0.70))
    return dict(x0=x0, x1=x1, top=top, roof=roof, bottom=top + fh, fw=fw, fh=fh, wins=wins)
FG = facade_geom()
ORDER = [5, 2, 10, 0, 7, 9, 3, 6, 11, 1, 4, 8]   # ventana donde va cada obra (orden «aleatorio» elegante)

def draw_facade(layer, t, draw_p, lit, glow=1.0):
    """draw_p 0..1: trazo dibujándose. lit: lista de (idx_obra, alpha)"""
    d = ImageDraw.Draw(layer)
    g = FG; a = int(255 * clamp(draw_p * 3))
    lw = 3
    # trazos (perímetro animado)
    segs = [((g["x0"] - g["fw"] * 0.06, g["roof"]), (g["x1"] + g["fw"] * 0.06, g["roof"])),   # alero
            ((g["x0"], g["roof"]), (g["x0"], g["bottom"])),
            ((g["x1"], g["roof"]), (g["x1"], g["bottom"])),
            ((g["x0"] - g["fw"] * 0.12, g["bottom"]), (g["x1"] + g["fw"] * 0.12, g["bottom"])),  # suelo
            ((g["x0"] + g["fw"] * 0.18, g["top"]), (g["x1"] - g["fw"] * 0.25, g["top"])),     # volumen ático
            ((g["x0"] + g["fw"] * 0.18, g["top"]), (g["x0"] + g["fw"] * 0.18, g["roof"])),
            ((g["x1"] - g["fw"] * 0.25, g["top"]), (g["x1"] - g["fw"] * 0.25, g["roof"]))]
    n = len(segs)
    for i, ((ax, ay), (bx, by)) in enumerate(segs):
        p = clamp(draw_p * n - i)
        if p <= 0: continue
        d.line([(ax, ay), (lerp(ax, bx, p), lerp(ay, by, p))], fill=GOLD_L + (a,), width=lw)
    # ventanas (marco)
    wp = clamp((draw_p - 0.45) / 0.55)
    for k, (wx, wy, ww, wh) in enumerate(g["wins"]):
        pk = clamp(wp * 1.6 - k * 0.05)
        if pk <= 0: continue
        d.rectangle([wx, wy, wx + ww, wy + wh], outline=GOLD + (int(255 * pk),), width=2)
    # ventanas encendidas con la obra dentro
    for idx, al in lit:
        if al <= 0: continue
        wx, wy, ww, wh = g["wins"][ORDER[idx]]
        ph = cover(load(f"{idx+1:02d}"), int(ww), int(wh)).convert("RGBA")
        ph = Image.blend(Image.new("RGBA", ph.size, WARM + (255,)), ph, 0.80 + 0.2 * al)
        ph.putalpha(int(255 * al))
        if glow > 0:
            gl = Image.new("RGBA", (int(ww + 80), int(wh + 80)), (0, 0, 0, 0))
            ImageDraw.Draw(gl).rectangle([40, 40, 40 + ww, 40 + wh], fill=WARM + (int(150 * al * glow),))
            gl = gl.filter(ImageFilter.GaussianBlur(22))
            layer.alpha_composite(gl, (int(wx - 40), int(wy - 40)))
        layer.alpha_composite(ph, (int(wx), int(wy)))
        d.rectangle([wx, wy, wx + ww, wy + wh], outline=GOLD_L + (int(255 * al),), width=3)

# ---------------- villa Higgsfield ----------------
VILLA_DIR = os.path.join(HERE, "villa_frames")
_vf = sorted(os.listdir(VILLA_DIR)) if os.path.isdir(VILLA_DIR) else []
def villa_frame(lt):
    if not _vf:
        return fill_frame(load("04"), 1.05)
    i = min(len(_vf) - 1, int(lt * 24))
    im = Image.open(os.path.join(VILLA_DIR, _vf[i])).convert("RGB")
    return fill_frame(im, 1.0 + 0.04 * lt / 5, maxr=1.9)

LOGO = Image.open(os.path.join(ROOT, "brand", "logo-blanco-nuevo.png")).convert("RGBA")

# ---------------- escenas ----------------
def scene_hook(t):
    """0 – T_MON: antes/después con barrido dorado + «Gracias» de golpe."""
    za = 1.10 - 0.04 * t; zd = 1.04 + 0.03 * t
    a_im = fill_frame(load("hook_antes"), za, 0.5, 0.45)
    d_im = fill_frame(load("hook_despues"), zd, 0.5, 0.5)
    p = ease_io((t - T_WIPE0) / (T_WIPE1 - T_WIPE0))
    xw = int(W * p)
    fr = a_im.copy()
    if xw > 0:
        fr.paste(d_im.crop((0, 0, xw, H)), (0, 0))
    fr = vignette(fr)
    # oscurecer bajo «Gracias»
    if t > T_GR:
        fr = shade(fr, 0.5 * ease_out((t - T_GR) / 0.4))
    # transición a la fachada: la foto se va a negro azulado
    if t > T_MON - 0.35:
        fr = Image.blend(fr, NAVYBG, ease_io((t - (T_MON - 0.35)) / 0.35) * 0.0)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if 0 < xw < W:
        ImageDraw.Draw(L).rectangle([xw - 3, 0, xw + 3, H], fill=GOLD_L + (255,))
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).rectangle([xw - 18, 0, xw + 18, H], fill=WARM + (120,))
        L.alpha_composite(gl.filter(ImageFilter.GaussianBlur(16)))
    ty = SAFE_T + 70
    # etiqueta ANTES desde el fotograma 0 (sin fundido: engancha ya)
    a1 = 1 - ease_io((t - T_WIPE0 - 0.1) / 0.25)
    hf = 40 if FMT == "9x16" else 34
    pill(L, W / 2, ty, T["antes"], font(SANS_B, hf), a1, pad=34)
    a2, dy = reveal(t, T_WIPE1 - 0.15, T_GR + 0.25, 0.2)
    pill(L, W / 2, ty + dy, T["despues"], font(SANS_B, hf), a2, pad=34)
    # GRACIAS con «pop»
    if t >= T_GR:
        lt = t - T_GR
        sc = 0.6 + 0.4 * ease_back(lt / 0.45)
        a = clamp(lt / 0.15) * (1 - ease_io((t - (T_MON - 0.3)) / 0.3))
        big = 230 if not WIDE else 210
        if LANG == "en": big = int(big * 0.78)
        draw_text(L, T["gracias"], font(SERIF_I, big), W / 2, CY - 40, CREAM, a, scale=sc)
        a3, dy = reveal(t, T_GR + 0.35, T_MON - 0.05, 0.3)
        gold_line(L, W / 2, CY + big * 0.42, 340 * ease_out((t - T_GR - 0.3) / 0.5), a3 * a)
        draw_text(L, T["gracias_sub"], font(SANS_M, 32), W / 2, CY + big * 0.42 + 60 + dy, GOLD_L, a3 * a, track=5)
    snow(L, t, 0.6 * clamp((t - T_GR) / 0.5))
    fr = fr.convert("RGBA"); fr.alpha_composite(L)
    return fr.convert("RGB")

def montage_layer(t, L):
    """etiqueta superior + contador de ventanas mini"""
    a, _ = reveal(t, T_MON + 0.1, T_FAC + 0.2, 0.3)
    draw_text(L, T["montage"], font(SANS_B, 26), W / 2, SAFE_T + 40, GOLD_L, a, track=4)

def scene_montage(t):
    k = int((t - T_MON) // SHOT); k = min(k, N - 1)
    lt = t - T_MON - k * SHOT
    idx = k
    im = load(f"{idx+1:02d}")
    z = 1.12 - 0.08 * (lt / SHOT) if k % 2 else 1.04 + 0.08 * (lt / SHOT)
    fr = vignette(fill_frame(im, z))
    # flash dorado en el corte
    if lt < 0.12 and k > 0:
        fr = Image.blend(fr, Image.new("RGB", (W, H), WARM), 0.35 * (1 - lt / 0.12))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    montage_layer(t, L)
    # etiqueta de obra abajo + número
    a = clamp(lt / 0.12) * (1 - clamp((lt - SHOT + 0.08) / 0.08))
    yb = SAFE_B - 70
    pill(L, W / 2, yb, T["labels"][idx], font(SANS_M, 30), a, track=2, fg=CREAM)
    draw_text(L, f"{idx+1:02d} / 12", font(SERIF_I, 64), W / 2, yb - 95, GOLD_L, a)
    snow(L, t, 0.35)
    fr = fr.convert("RGBA"); fr.alpha_composite(L)
    return fr.convert("RGB")

def scene_facade(t):
    lt = t - T_FAC
    base = NAVYBG.copy().convert("RGBA")
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # la última foto se encoge hasta su ventana
    shrink = ease_io(lt / 0.6)
    draw_p = ease_out((lt - 0.05) / 1.0)
    lit = []
    for i in range(N):
        # ventanas se encienden en cascada; la 12 (última) llega encogiendo
        st = 0.25 + i * 0.07
        lit.append((i, ease_out((lt - st) / 0.25) if i != N - 1 else (1.0 if shrink >= 1 else 0)))
    snow(L, t, 0.7)
    draw_facade(L, t, draw_p, lit)
    if shrink < 1:
        wx, wy, ww, wh = FG["wins"][ORDER[N - 1]]
        x0 = lerp(0, wx, shrink); y0 = lerp(0, wy, shrink)
        w = lerp(W, ww, shrink); h = lerp(H, wh, shrink)
        ph = cover(load(f"{N:02d}"), int(w), int(h)).convert("RGBA")
        L.alpha_composite(ph, (int(x0), int(y0)))
    # textos
    a, dy = reveal(t, T_FAC + 0.9, T_FLIP + 0.1, 0.4)
    ytxt = FG["bottom"] + (110 if not WIDE else 70)
    if FMT == "1x1": ytxt = FG["bottom"] + 60
    draw_text(L, T["facade"], font(SERIF, 76), W / 2, ytxt + dy, CREAM, a)
    draw_text(L, T["facade_sub"], font(SANS_M, 26), W / 2, ytxt + 70 + dy, GOLD_L, a, track=4)
    ya = FG["top"] - (110 if not WIDE else 60)
    a2, dy2 = reveal(t, T_FAC + 0.7, T_FLIP + 0.1, 0.4)
    draw_text(L, "2026", font(SERIF_I, 110), W / 2, ya + dy2, GOLD_L, a2)
    base.alpha_composite(L)
    return base.convert("RGB")

BURSTS = None
def scene_flip(t):
    global BURSTS
    lt = t - T_FLIP
    if BURSTS is None:
        cs = [(W * 0.25, FG["top"] - 40), (W * 0.75, FG["top"] + 30), (W * 0.5, FG["top"] - 120),
              (W * 0.15, FG["roof"] + 120), (W * 0.85, FG["top"] - 90)]
        BURSTS = bursts_def(T_FLIP + 0.45, cs, 7)
    base = NAVYBG.copy().convert("RGBA")
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    snow(L, t, 0.7)
    draw_facade(L, t, 1.0, [(i, 1.0) for i in range(N)], glow=1.0 + 0.3 * math.sin(lt * 6))
    bursts(L, t, BURSTS, min(W, H) * 0.22)
    # 2026 → 2027: el 6 cae y entra el 7
    ya = FG["top"] - (110 if not WIDE else 60)
    f = font(SERIF_I, 110)
    p = ease_io((lt - 0.15) / 0.5)
    pre = "202"
    wpre = text_w(pre, f); w6 = f.getlength("6"); w7 = f.getlength("7")
    x_start = W / 2 - (wpre + lerp(w6, w7, p)) / 2
    lbl = T["bye"] if p < 0.5 else T["hello"]
    al = 1 - abs(p - 0.5) * 0 if True else 1
    draw_text(L, lbl, font(SERIF_I, 56), W / 2, ya - 95, CREAM, 1 - 0.8 * math.sin(p * math.pi))
    draw_text(L, pre, f, x_start + wpre / 2, ya, GOLD_L, 1.0)
    xd = x_start + wpre
    draw_text(L, "6", f, xd + w6 / 2, ya + 90 * p, GOLD_L, 1 - p)
    draw_text(L, "7", f, xd + w7 / 2, ya - 90 * (1 - p), GOLD_L, p)
    # transición al plano de villa
    a = ease_io((lt - (T_VILLA - T_FLIP - 0.4)) / 0.4)
    base.alpha_composite(L)
    fr = base.convert("RGB")
    if a > 0:
        fr = Image.blend(fr, vignette(villa_frame(0)), a)
    return fr

def scene_villa(t):
    lt = t - T_VILLA
    fr = vignette(villa_frame(lt))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a, dy = reveal(t, T_VILLA + 0.5, T_END + 0.3, 0.5)
    y = SAFE_T + (150 if not WIDE else 90)
    draw_text(L, T["villa"], font(SERIF_I, 76), W / 2, y + dy, CREAM, a)
    sc = 0.8 + 0.2 * ease_back((lt - 0.8) / 0.5)
    a2 = clamp((lt - 0.8) / 0.2) * (1 - ease_io((t - T_END) / 0.3))
    draw_text(L, T["villa_y"], font(SERIF_B, 190 if not WIDE else 150), W / 2, y + 150, GOLD_L, a2, scale=sc)
    snow(L, t, 0.4)
    fr = fr.convert("RGBA"); fr.alpha_composite(L)
    out = fr.convert("RGB")
    if t > T_END - 0.5:
        out = Image.blend(out, NAVYBG, ease_io((t - (T_END - 0.5)) / 0.5))
    return out

def scene_end(t):
    lt = t - T_END
    base = NAVYBG.copy().convert("RGBA")
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    snow(L, t, 0.55)
    cx = W / 2
    title, sub = T[FINAL]
    if not WIDE:
        top = SAFE_T + (40 if FMT == "9x16" else 0)
        span = SAFE_B - top
        y_logo = top + span * (0.12 if FMT == "9x16" else 0.12)
        y_t = top + span * (0.33 if FMT == "9x16" else 0.34)
        big = FMT == "9x16"
        y_s = y_t + (105 if big else 85)
        y_line = y_s + (70 if big else 55)
        y_cta = y_line + (120 if big else 85)
        y_cs = y_cta + (70 if big else 60)
        y_btn = y_cs + (150 if big else 110)
        y_url = y_btn + (140 if big else 115)
        logo_sc = 1.5 if big else 0.95
    else:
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
    a, dy = reveal(t, T_END + 0.4, TOTAL + 5, 0.5)
    tsize = (112 if len(title) < 14 else 96) * (1.25 if FMT == "9x16" else 1.0)
    draw_text(L, title, font(SERIF_I, tsize), cx, y_t + dy, CREAM, a)
    draw_text(L, sub, font(SANS_M, 28), cx, y_s + dy, GOLD_L, a, track=5)
    gold_line(L, cx, y_line, 420 * ease_out((lt - 0.8) / 0.7), 1.0, thick=2)
    a, dy = reveal(t, T_END + 1.1, TOTAL + 5, 0.5)
    draw_text(L, T["cta"], font(SERIF, 66 if FMT == "9x16" else 58), cx, y_cta + dy, CREAM, a)
    draw_text(L, T["cta_sub"], font(SANS_M, 24), cx, y_cs + dy, GOLD_L, a, track=3)
    a, dy = reveal(t, T_END + 1.6, TOTAL + 5, 0.5)
    if a:
        pulse = 1 + 0.025 * math.sin((lt - 1.6) * 5) if lt > 2.2 else 1
        bk = 1.15 if FMT == "9x16" else 1.0
        bw, bh = 560 * U * pulse * bk, 112 * U * pulse * bk; by = y_btn + dy
        ImageDraw.Draw(L).rounded_rectangle([cx - bw / 2, by - bh / 2, cx + bw / 2, by + bh / 2], radius=bh / 2,
                                            fill=GOLD + (int(255 * a),))
        draw_text(L, PHONE, font(SANS_B, 54), cx, by, (255, 255, 255), a, track=3, shadow=False)
    a, dy = reveal(t, T_END + 2.0, TOTAL + 5, 0.5)
    draw_text(L, T["url"], font(SANS, 36), cx, y_url + dy, CREAM, a, track=2)
    if lt > 0.3:
        if not hasattr(scene_end, "b"):
            scene_end.b = bursts_def(T_END + 0.5, [(W * 0.18, y_logo - 30), (W * 0.82, y_logo + 20),
                                                    (W * 0.3, y_t - 120), (W * 0.7, y_t - 160)], 11)
        bursts(L, t, scene_end.b, min(W, H) * 0.16)
    base.alpha_composite(L)
    return base.convert("RGB")

def render_frame(t):
    if t < T_MON: return scene_hook(t)
    if t < T_FAC: return scene_montage(t)
    if t < T_FLIP: return scene_facade(t)
    if t < T_VILLA: return scene_flip(t)
    if t < T_END: return scene_villa(t)
    return scene_end(t)

def main():
    out_dir = os.path.join(HERE, "out")
    os.makedirs(out_dir, exist_ok=True)
    name = f"felicitacion_{FINAL}_{FMT}_{LANG}"
    if len(sys.argv) > 4 and sys.argv[4] == "stills":
        sd = os.path.join(out_dir, "stills"); os.makedirs(sd, exist_ok=True)
        for ts in map(float, sys.argv[5].split(",")):
            render_frame(ts).save(os.path.join(sd, f"{name}_{ts:05.2f}.jpg"), quality=88)
        return
    out = os.path.join(out_dir, name + "_video.mp4")
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-level", "4.2", "-g", "60", "-maxrate", "25M", "-bufsize", "40M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                          out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(i / FPS).tobytes())
        if i % 90 == 0: print(f"{name} {i}/{n}", flush=True)
    p.stdin.close(); p.wait()
    print("OK", out, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
