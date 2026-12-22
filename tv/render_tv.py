#!/usr/bin/env python3
"""Pared de TV a medida: vídeo principal (~84 s) y corto (30 s), ES/EN.
Mismo sistema visual que los anuncios anteriores (render.py).
Uso:  AD_LANG=es|en AD_CUT=main|short python3 render_tv.py [stills t1,t2,...]"""
import os, sys, glob, json, math, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import render as R
from render import (W, H, FPS, CREAM, GOLD, GOLD_L, NAVY, NAVY_D, clamp, ease_out, ease_io, font,
                    draw_text, reveal, gold_line, text_w, finish, NAVY_IMG, GRAD_B, GRAD_T, ENDBG,
                    SERIF, SERIF_I, SERIF_B, SANS, SANS_L, SANS_M, SANS_B)
from render2 import cover
import story_safe
story_safe.apply(globals())

LANG = os.environ.get("AD_LANG", "es")
CUT = os.environ.get("AD_CUT", "main")
UP = "/root/.claude/uploads/ef4f3eb4-a3b0-5ea8-8808-42d8f4101ba0"
ASSETS = os.path.join(HERE, "assets")
CLIPS = os.path.join(ROOT, "clips")
NUMF = ["lnum"]
WHITE = (255, 255, 255)

# ====================================================================== textos
TX = {
 "es": dict(
   hook1="De una pared vacía…", hook2="…a esto.", hook_k="SALÓN A MEDIDA",
   map_k="DISEÑO E INTERIORISMO", map_t="Costa del Sol",
   lt_name="Eduardo Belmonte", lt_sub="PROJECT MANAGER · COSTA DEL SOL REFORMAS",
   chapters=["MEDIR", "DISEÑAR", "CONSTRUIR", "RESULTADO"],
   wall_k="EL PUNTO DE PARTIDA", wall_t="Tomamos medidas",
   dim_w="4,40 m", dim_h="2,80 m", dim_big="4,40 × 2,80 m", dim_sub="MEDIDO AL CENTÍMETRO",
   el_k="EL DISEÑO", el_t="Pared a medida", el_w="4,20 m", el_h="2,40 m",
   el_slab="3,20 × 1,25 m", el_fire="1,20 × 0,40 m", el_tv="centro TV · 1,10 m",
   legend=["Nogal ranurado", "Losa de travertino", "Base de piedra oscura", "Chimenea integrada", "LED cálido 3000 K"],
   rd_k="RENDER DEL DISEÑO", rd_note="Imagen ilustrativa del proyecto",
   steps=[("01", "Base de piedra"), ("02", "Nogal ranurado"), ("03", "Losa de travertino"), ("04", "La televisión")],
   step_k="EN OBRA", before="ANTES", after="DESPUÉS",
   light_k="ILUMINACIÓN INTEGRADA", light_t="Luz que viste la pared",
   villa_k="BENAHAVÍS · COSTA DEL SOL", villa_t="Finca Jazmine",
   real1="Del plano", real2="a la realidad.", real_k="HECHO A MEDIDA",
   short_k="PASO A PASO",
 ),
 "en": dict(
   hook1="From a bare wall…", hook2="…to this.", hook_k="A BESPOKE LIVING ROOM",
   map_k="INTERIOR DESIGN", map_t="Costa del Sol",
   lt_name="Eduardo Belmonte", lt_sub="PROJECT MANAGER · COSTA DEL SOL RENOVATIONS",
   chapters=["MEASURE", "DESIGN", "BUILD", "RESULT"],
   wall_k="THE STARTING POINT", wall_t="Taking measurements",
   dim_w="4.40 m", dim_h="2.80 m", dim_big="4.40 × 2.80 m", dim_sub="MEASURED TO THE CENTIMETRE",
   el_k="THE DESIGN", el_t="A bespoke feature wall", el_w="4.20 m", el_h="2.40 m",
   el_slab="3.20 × 1.25 m", el_fire="1.20 × 0.40 m", el_tv="TV centre · 1.10 m",
   legend=["Slatted walnut", "Travertine slab", "Dark stone plinth", "Integrated fireplace", "Warm LED 3000 K"],
   rd_k="DESIGN RENDER", rd_note="Illustrative image of the project",
   steps=[("01", "Stone plinth"), ("02", "Slatted walnut"), ("03", "Travertine slab"), ("04", "The TV")],
   step_k="ON SITE", before="BEFORE", after="AFTER",
   light_k="INTEGRATED LIGHTING", light_t="Light that dresses the wall",
   villa_k="BENAHAVÍS · COSTA DEL SOL", villa_t="Finca Jazmine",
   real1="From plan", real2="to reality.", real_k="MADE TO MEASURE",
   short_k="STEP BY STEP",
 )}
T = TX[LANG]
DEC = "," if LANG == "es" else "."
if LANG == "en":
    R.ENDTXT.update(title="Free quote", sub="RESPONSE WITHIN 24 HOURS · NO COMMITMENT",
                    phone="+34 612 286 273", phone_size=52,
                    trust="2-year guarantee  ·  In-house team  ·  Fixed price")

# subtítulos: (desfase dentro de la frase, texto)
VO_CH = {
 "es": {
  1: [(0.0, "En la Costa del Sol,"), (1.16, "nuestro cliente quería que el salón"), (2.6, "fuera el corazón de la casa.")],
  2: [(0.0, "Partimos de una pared vacía"), (1.64, "de 4,40 × 2,80 metros."), (4.62, "Medimos cada centímetro.")],
  3: [(0.0, "Diseñamos una pared a medida:"), (1.92, "nogal ranurado,"), (3.04, "una losa de travertino de 3,20 m,"),
      (5.24, "chimenea integrada"), (6.2, "y luz LED cálida.")],
  4: [(0.0, "En obra, nuestro equipo propio"), (1.66, "monta la base de piedra,"), (3.44, "reviste la pared de nogal"),
      (4.8, "y coloca el travertino.")],
  5: [(0.0, "Y la televisión,"), (0.98, "a la altura exacta del diseño.")],
  6: [(0.0, "El resultado:"), (0.98, "un salón cálido, elegante"), (2.74, "y hecho a medida."), (4.02, "Del plano a la realidad.")],
 },
 "en": {
  1: [(0.0, "On the Costa del Sol,"), (1.1, "our client wanted the living room"), (2.5, "to be the heart of the home.")],
  2: [(0.0, "We started with a bare wall,"), (2.0, "4.4 metres wide and 2.8 high."), (5.76, "Every centimetre measured.")],
  3: [(0.0, "We designed a bespoke feature wall:"), (2.24, "slatted walnut,"), (3.42, "a 3-metre travertine slab,"),
      (5.32, "an integrated fireplace"), (6.4, "and warm LED light.")],
  4: [(0.0, "On site, our in-house team"), (1.74, "builds the stone base,"), (3.28, "covers the wall in walnut"),
      (4.2, "and sets the travertine slab.")],
  5: [(0.0, "And the TV,"), (0.72, "at exactly the height of the design.")],
  6: [(0.0, "The result:"), (1.04, "a warm, elegant,"), (2.16, "made-to-measure living room."), (3.68, "From plan to reality.")],
 }}
VO_LEN = {"es": [4.16, 6.80, 7.44, 6.16, 2.88, 5.76, 3.52], "en": [4.08, 7.44, 8.24, 5.84, 3.68, 5.44, 3.60]}

# presentador (tiempos del clip original) — habla en español; en EN se traduce
PRES_CH = {
 "es": [(0.0, "Hoy estamos aquí,"), (0.82, "en Finca Jazmine, en Benahavís,"), (3.0, "en la famosa Costa del Sol,"),
        (4.82, "presentando nuestro último proyecto"), (6.36, "de diseño e interiorismo"),
        (8.0, "desarrollado exclusivamente"), (9.46, "por Costa del Sol Reformas."),
        (11.3, "¿Quieres ver cómo queda?"), (12.3, "Ven, acompáñame.")],
 "en": [(0.0, "Today we're here"), (0.74, "at Finca Jazmine, in Benahavís,"), (2.74, "on the famous Costa del Sol,"),
        (4.82, "presenting our latest"), (6.17, "interior design project,"),
        (8.05, "developed exclusively"), (9.34, "by Costa del Sol Renovations."),
        (11.4, "Want to see the result?"), (12.76, "Come with me.")]}
PRES_END = [4.2, 11.1, 12.1, 13.3] if LANG == "es" else [4.45, 11.2, 12.4, 13.5]   # pausas: fin de frase antes de la siguiente
NAT_TELE = {"es": "¡Venga, dale!", "en": "Come on, go!"}
NAT_PACO = {"es": [(0.2, "Todo es de piedra travertina,"), (2.2, "con una base de mármol, madera noble.")],
            "en": [(0.0, "Every surface is natural travertine,"), (2.54, "set against fine walnut.")]}

# ====================================================================== imágenes
def grade(im, warm=1.0):
    im = ImageEnhance.Contrast(im).enhance(1.07)
    im = ImageEnhance.Color(im).enhance(0.97)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * (1 + 0.03 * warm) + 2)))
    b = b.point(lambda v: int(v * (1 - 0.035 * warm)))
    return Image.merge("RGB", (r, g, b))

PHOTOS = {"empty": os.path.join(ASSETS, "pared_vacia.jpg"), "before": os.path.join(ASSETS, "antes_alineado.jpg"),
          "day": os.path.join(UP, "462cc633-image.jpg"), "night": os.path.join(UP, "da1add67-image.jpg"),
          "night2": os.path.join(UP, "e5dbe57d-image.jpg"), "render": os.path.join(ASSETS, "render_diseno.jpg")}

@lru_cache(None)
def photo(name):
    im = Image.open(PHOTOS[name]).convert("RGB")
    im = grade(im, 0.6 if name in ("empty", "before") else 1.0)
    return im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=50, threshold=2))

_cf = {}
def clip_n(name):
    if name not in _cf:
        _cf[name] = sorted(glob.glob(os.path.join(CLIPS, name, "*.jpg")) + glob.glob(os.path.join(CLIPS, name, "*.png")))
    return _cf[name]

@lru_cache(maxsize=48)
def clip_frame(name, i, raw=False):
    fr = clip_n(name)
    im = Image.open(fr[max(0, min(len(fr) - 1, i))]).convert("RGB")
    if raw: return im
    im = grade(im)
    return im.filter(ImageFilter.UnsharpMask(radius=1.3, percent=65, threshold=2))

def clip_at(name, sec, raw=False):
    return clip_frame(name, int(round(sec * FPS)), raw)

@lru_cache(None)
def blur_bg(name):
    b = cover(photo(name), 0, 1.0, 1.0).filter(ImageFilter.GaussianBlur(38))
    return Image.blend(b, NAVY_IMG, 0.55)

@lru_cache(None)
def feather_mask(bh, f=60):
    m = Image.new("L", (1, bh), 255)
    for y in range(bh):
        m.putpixel((0, y), int(255 * clamp(min(y, bh - 1 - y) / f)))
    return m.resize((W, bh))

def card(name, s, fx, fy, bh, cy, bg=None, im=None):
    """Imagen a escala s (px pantalla / px imagen) centrada en el punto focal (fx,fy) de la imagen,
    recortada en una banda de alto bh centrada en cy. Devuelve frame y función img->pantalla."""
    im = im or photo(name)
    out = (bg or blur_bg(name)).copy()
    bh = int(min(H, bh))
    a = 1 / s
    band = im.transform((W, bh), Image.AFFINE, (a, 0, fx - W / 2 * a, 0, a, fy - bh / 2 * a), resample=Image.BICUBIC)
    top = int(cy - bh / 2)
    if bh >= H - 2:
        out.paste(band, (0, top))
    else:
        out.paste(band, (0, top), feather_mask(bh, 40))
    def m(x, y): return ((x - fx) * s + W / 2, (y - fy) * s + cy)
    return out, m

def shade(frame, top=1, bottom=1):
    for _ in range(top): frame = Image.composite(NAVY_IMG, frame, GRAD_T)
    for _ in range(bottom): frame = Image.composite(NAVY_IMG, frame, GRAD_B)
    return frame

def rgba(frame): return frame.convert("RGBA")
def flat(fr, layer):
    fr = fr.convert("RGBA"); fr.alpha_composite(layer); return fr.convert("RGB")
def new_layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))

def title(layer, kicker, big, y, a, dy=0, italic=False, size=92, tline=None):
    if a <= 0: return
    if kicker:
        draw_text(layer, kicker, font(SANS_M, 27), W / 2, y + dy, GOLD_L, a, track=7)
        gold_line(layer, W / 2, y + 44 + dy, 80 * (ease_out(tline) if tline is not None else 1), a)
    if big:
        draw_text(layer, big, font(SERIF_I if italic else SERIF, size), W / 2, y + 120 + dy, CREAM, a, feat=NUMF)

# ====================================================================== escenas
def sc_hook(lt, d):
    cut = 1.45 * d / 3.0
    xcut = int(W * ease_io((lt - cut) / 0.45)) if lt >= cut else 0
    if lt < cut or xcut < W:
        a = cover(photo("empty"), clamp(lt / (cut + 0.45)), 1.0, 1.06, 0.54, 0.47, 0.54, 0.48)
    if lt >= cut:
        b = cover(photo("night"), clamp((lt - cut) / (d - cut)), 1.16, 1.0, 0.5, 0.52, 0.5, 0.52)
    if lt < cut: fr = a
    elif xcut >= W: fr = b
    else:
        fr = a.copy(); fr.paste(b.crop((0, 0, xcut, H)), (0, 0))
    fr = finish(shade(fr, 2, 0))
    L = new_layer()
    if 0 < xcut < W:
        ImageDraw.Draw(L).rectangle([xcut - 3, 0, xcut + 3, H], fill=GOLD_L + (255,))
    a1, dy1 = reveal(lt, 0.15, cut + 0.25, 0.4)
    draw_text(L, T["hook_k"], font(SANS_M, 27), W / 2, 250 + dy1, GOLD_L, a1, track=8)
    draw_text(L, T["hook1"], font(SERIF_I, 104), W / 2, 370 + dy1, CREAM, a1)
    a2, dy2 = reveal(lt, cut + 0.35, d + 1, 0.45)
    draw_text(L, T["hook_k"], font(SANS_M, 27), W / 2, 250, GOLD_L, a2, track=8)
    draw_text(L, T["hook2"], font(SERIF_I, 120), W / 2, 380 + dy2, CREAM, a2)
    return flat(fr, L)

def sc_map(lt, d):
    n = len(clip_n(MAP_CLIP))
    i = min(n - 1, int(lt * FPS))
    fr = clip_frame(MAP_CLIP, i, True)
    if lt * FPS > n - 1:                         # sostener último fotograma con zoom lento
        z = 1 + 0.04 * clamp((lt - (n - 1) / FPS) / 2.0)
        fr = cover(fr, 1, z, z)
    fr = shade(fr, 1, 0)
    L = new_layer()
    a, dy = reveal(lt, 2.2, d + 1, 0.5)
    title(L, T["map_k"], T["map_t"], 230, a, dy, italic=True, size=100, tline=(lt - 2.4) / 0.6)
    return flat(fr, L)

PRES_T0 = 0.0
def sc_presenter(lt, d):
    fr = cover(clip_at("hd_presenter_en" if LANG == "en" else "hd_presenter", PRES_T0 + lt), clamp(lt / d), 1.0, 1.07, 0.5, 0.42, 0.5, 0.40)
    fr = finish(shade(fr, 0, 2))
    L = new_layer()
    a, dy = reveal(lt, 0.6, 4.6, 0.5)
    if a:
        x0 = 80
        dl = ImageDraw.Draw(L)
        dl.rectangle([x0, 1290 + dy, x0 + 6, 1390 + dy], fill=GOLD_L + (int(255 * a),))
        f1, f2 = font(SERIF, 70), font(SANS_M, 23)
        draw_text(L, T["lt_name"], f1, x0 + 30 + text_w(T["lt_name"], f1) / 2, 1322 + dy, CREAM, a)
        draw_text(L, T["lt_sub"], f2, x0 + 30 + text_w(T["lt_sub"], f2, 6) / 2, 1374 + dy, GOLD_L, a, track=6)
    return flat(fr, L)

# --- pared vacía + medidas
WALL = dict(TL=(480, 215), TR=(1250, 190), BR=(1250, 700), BL=(487, 690))
def lerp(p, q, u): return (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u)

def dim_line(L, p, q, prog, a, label, label_side=(0, -46), tick=16, size=44):
    if prog <= 0 or a <= 0: return
    d = ImageDraw.Draw(L)
    col = GOLD_L + (int(255 * a),)
    e = lerp(p, q, prog)
    ang = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = -math.sin(ang), math.cos(ang)
    d.line([p, e], fill=col, width=4)
    for c in (p, e) if prog >= 1 else (p,):
        d.line([(c[0] - nx * tick, c[1] - ny * tick), (c[0] + nx * tick, c[1] + ny * tick)], fill=col, width=4)
    if prog < 1:
        d.ellipse([e[0] - 7, e[1] - 7, e[0] + 7, e[1] + 7], fill=col)
    m = lerp(p, q, 0.5)
    f = font(SANS_B, size)
    tw = text_w(label, f, 2, NUMF)
    bx, by = m[0] + label_side[0], m[1] + label_side[1]
    pa = a * ease_out((prog - 0.3) / 0.5)
    if pa > 0:
        d.rounded_rectangle([bx - tw / 2 - 22, by - 34, bx + tw / 2 + 22, by + 34], radius=34, fill=NAVY + (int(230 * pa),),
                            outline=GOLD_L + (int(255 * pa),), width=2)
        draw_text(L, label, f, bx, by, WHITE, pa, track=2, shadow=False, feat=NUMF)

def crosshair(L, c, a, r=22):
    if a <= 0: return
    d = ImageDraw.Draw(L); col = GOLD_L + (int(255 * a),)
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=col, width=3)
    d.line([(c[0] - r - 10, c[1]), (c[0] + r + 10, c[1])], fill=col, width=2)
    d.line([(c[0], c[1] - r - 10), (c[0], c[1] + r + 10)], fill=col, width=2)

def num_count(label, prog):
    """'4,40 m' -> cuenta progresiva del número."""
    v = float(label.split()[0].replace(",", "."))
    return f"{v * ease_out(prog):.2f}".replace(".", DEC) + " m"

WALL_MEAS = 6.0     # momento (local) en que empiezan las medidas
def sc_wall(lt, d, intro=2.2, meas=None):
    meas = WALL_MEAS if meas is None else meas
    k = ease_io((lt - 0.2) / intro)
    s0, s1 = H / 900, (W / 1060) * (1 + 0.04 * clamp(lt / d))
    s = s0 + (s1 - s0) * k
    bh = H + (720 - H) * k
    cy = 960 + (870 - 960) * k
    fx, fy = 865 + (860 - 865) * k, 455
    fr, m = card("empty", s, fx, fy, bh, cy)
    fr = finish(fr)
    L = new_layer()
    a, dy = reveal(lt, 0.5, d + 1, 0.5)
    title(L, T["wall_k"], T["wall_t"], 250, a, dy, italic=True, size=96, tline=(lt - 0.7) / 0.6)
    lm = lt - meas
    if lm > -0.4:
        P = {k_: m(*v) for k_, v in WALL.items()}
        ca = ease_out((lm + 0.4) / 0.4)
        for kk in ("TL", "TR", "BR", "BL"): crosshair(L, P[kk], ca * 0.9)
        # barrido láser
        sw = clamp((lm - 0.1) / 1.1)
        if 0 < sw < 1:
            x = P["TL"][0] + (P["TR"][0] - P["TL"][0]) * ease_io(sw)
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.rectangle([x - 14, P["TR"][1], x + 14, P["BR"][1]], fill=GOLD_L + (90,))
            g = g.filter(ImageFilter.GaussianBlur(10)); L.alpha_composite(g)
            ImageDraw.Draw(L).line([(x, P["TR"][1]), (x, P["BR"][1])], fill=GOLD_L + (230,), width=2)
        ph = clamp((lm - 0.9) / 1.3)
        p, q = lerp(P["TL"], P["BL"], 0.56), lerp(P["TR"], P["BR"], 0.56)
        dim_line(L, p, q, ease_io(ph), 1.0, num_count(T["dim_w"], ph), label_side=(140, 52))
        pv = clamp((lm - 2.4) / 1.1)
        p, q = lerp(P["TL"], P["TR"], 0.27), lerp(P["BL"], P["BR"], 0.27)
        dim_line(L, p, q, ease_io(pv), 1.0, num_count(T["dim_h"], pv), label_side=(0, -125))
        a2, dy2 = reveal(lt, min(meas + 4.4, d - 1.6), d + 1, 0.5)
        draw_text(L, T["dim_big"], font(SERIF, 104), W / 2, 1350 + dy2, CREAM, a2, feat=NUMF)
        draw_text(L, T["dim_sub"], font(SANS_M, 27), W / 2, 1440 + dy2, GOLD_L, a2, track=7)
    return flat(fr, L)

# --- alzado animado
ELS = 880 / 4200
ELX, ELY = 100, 640
def EP(x, y): return (ELX + x * ELS, ELY + (2400 - y) * ELS)
def ER(x0, y0, x1, y1):
    a, b = EP(x0, y1), EP(x1, y0)
    return [int(round(a[0])), int(round(a[1])), int(round(b[0])), int(round(b[1]))]

def tile(sw, size, scale):
    t = sw.resize((int(sw.width * scale), int(sw.height * scale)), Image.LANCZOS)
    tw, th = t.size
    m2 = Image.new("RGB", (tw * 2, th * 2))
    m2.paste(t, (0, 0)); m2.paste(t.transpose(Image.FLIP_LEFT_RIGHT), (tw, 0))
    m2.paste(t.transpose(Image.FLIP_TOP_BOTTOM), (0, th)); m2.paste(t.transpose(Image.ROTATE_180), (tw, th))
    out = Image.new("RGB", size)
    for y in range(0, size[1], th * 2):
        for x in range(0, size[0], tw * 2):
            out.paste(m2, (x, y))
    return out

@lru_cache(None)
def swatch(n): return Image.open(os.path.join(ASSETS, f"sw_{n}.png")).convert("RGB")

@lru_cache(None)
def el_layers():
    Ls = {}
    def layer_from(box, img, radius=0):
        Lr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        Lr.paste(img.convert("RGBA"), (box[0], box[1]))
        return Lr
    # listones de nogal
    b = ER(0, 100, 2950, 2400); w_, h_ = b[2] - b[0], b[3] - b[1]
    sl = Image.new("RGB", (w_, h_), (58, 36, 24)); d = ImageDraw.Draw(sl)
    pitch = 9
    for x in range(0, w_, pitch):
        for k in range(pitch - 2):
            sh_ = 0.55 + 0.45 * math.sin(math.pi * (k + 0.5) / (pitch - 2))
            d.line([(x + k, 0), (x + k, h_)], fill=(int(96 * sh_), int(62 * sh_), int(40 * sh_)))
    tex = tile(swatch("nogal_liso"), (w_, h_), 1.6)
    sl = Image.blend(sl, tex, 0.25)
    Ls["slats"] = layer_from(b, sl)
    b = ER(2950, 100, 4200, 2400)
    Ls["flat"] = layer_from(b, ImageEnhance.Brightness(tile(swatch("nogal_liso"), (b[2] - b[0], b[3] - b[1]), 2.2)).enhance(0.85))
    b = ER(0, 0, 4200, 100)
    Ls["plinth"] = layer_from(b, tile(swatch("piedra"), (b[2] - b[0], b[3] - b[1]), 1.0))
    b = ER(60, 560, 3260, 1810)
    Ls["slab"] = layer_from(b, ImageEnhance.Brightness(tile(swatch("travertino"), (b[2] - b[0], b[3] - b[1]), 2.4)).enhance(1.04))
    # chimenea
    b = ER(60, 100, 1260, 500); w_, h_ = b[2] - b[0], b[3] - b[1]
    fi = Image.new("RGB", (w_, h_), (14, 12, 12))
    fl = Image.new("L", (w_, h_), 0); fd = ImageDraw.Draw(fl)
    for i in range(18):
        x = 10 + i * (w_ - 20) / 17
        hh = h_ * (0.35 + 0.3 * abs(math.sin(i * 1.7)))
        fd.polygon([(x - 9, h_ - 6), (x, h_ - 6 - hh), (x + 9, h_ - 6)], fill=255)
    fl = fl.filter(ImageFilter.GaussianBlur(4))
    fi.paste(Image.new("RGB", (w_, h_), (255, 150, 50)), (0, 0), fl)
    Ls["fire"] = layer_from(b, fi)
    b = ER(1200, 620, 2900, 1580); w_, h_ = b[2] - b[0], b[3] - b[1]
    tv = Image.new("RGB", (w_, h_), (10, 11, 14)); td = ImageDraw.Draw(tv)
    for y in range(h_):
        td.line([(0, y), (w_, y)], fill=(int(14 + 16 * (1 - y / h_)), int(16 + 18 * (1 - y / h_)), int(22 + 22 * (1 - y / h_))))
    td.rectangle([0, 0, w_ - 1, h_ - 1], outline=(70, 70, 72), width=2)
    Ls["tv"] = layer_from(b, tv)
    # LED: halo cálido por arriba y a la derecha de la losa
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    sb = ER(60, 560, 3260, 1810)
    gd.line([(sb[0] + 6, sb[1]), (sb[2], sb[1]), (sb[2], sb[3])], fill=(255, 170, 84, 255), width=18)
    g = g.filter(ImageFilter.GaussianBlur(16))
    g.alpha_composite(g.copy())
    g2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g2).line([(sb[0] + 6, sb[1] - 1), (sb[2] + 1, sb[1] - 1), (sb[2] + 1, sb[3])], fill=(255, 214, 150, 255), width=2)
    g.alpha_composite(g2)
    Ls["led"] = g
    # fondo plano: azul con retícula
    bg = Image.new("RGB", (W, H), NAVY_D); bd = ImageDraw.Draw(bg)
    for x in range(0, W, 36): bd.line([(x, 0), (x, H)], fill=(16, 32, 56))
    for y in range(0, H, 36): bd.line([(0, y), (W, y)], fill=(16, 32, 56))
    for x in range(0, W, 180): bd.line([(x, 0), (x, H)], fill=(22, 44, 74))
    for y in range(0, H, 180): bd.line([(0, y), (W, y)], fill=(22, 44, 74))
    Ls["grid"] = Image.composite(NAVY_IMG, bg, R.VIG.point(lambda v: 255 - v))
    return Ls

ELBOX = {"slats": ER(0, 100, 2950, 2400), "flat": ER(2950, 100, 4200, 2400), "plinth": ER(0, 0, 4200, 100),
         "slab": ER(60, 560, 3260, 1810), "fire": ER(60, 100, 1260, 500), "tv": ER(1200, 620, 2900, 1580)}

def wipe(L, layer, box, prog, direction="lr"):
    if prog <= 0: return
    x0, y0, x1, y1 = box
    if direction == "lr": cb = (x0, y0, int(x0 + (x1 - x0) * prog), y1)
    elif direction == "bt": cb = (x0, int(y1 - (y1 - y0) * prog), x1, y1)
    else: cb = (x0, y0, x1, int(y0 + (y1 - y0) * prog))
    if cb[2] <= cb[0] or cb[3] <= cb[1]: return
    L.alpha_composite(layer.crop(cb), (cb[0], cb[1]), )

# tiempos (s) del alzado para d = 8.8; se escalan con d
EL_T = dict(outline=(0.2, 1.3), dims=(1.0, 1.8), slats=(1.9, 2.8), flat=(2.3, 3.0), slab=(3.3, 4.3), plinth=(4.6, 5.4),
            fire=(6.1, 6.9), tv=(6.7, 7.4), led=(7.6, 8.6))
LEG = [("slats", "nogal_ranurado"), ("slab", "travertino"), ("plinth", "piedra"), ("fire", None), ("led", "led")]

def sc_elev(lt, d, kicker=None):
    k = d / 8.8
    def pr(key):
        a, b = EL_T[key]; return ease_io((lt - a * k) / ((b - a) * k))
    Ls = el_layers()
    fr = Image.blend(NAVY_IMG, Ls["grid"], ease_out(lt / 0.5)).convert("RGBA")
    L = new_layer()
    wipe(L, Ls["slats"], ELBOX["slats"], pr("slats"), "lr")
    wipe(L, Ls["flat"], ELBOX["flat"], pr("flat"), "tb")
    wipe(L, Ls["plinth"], ELBOX["plinth"], pr("plinth"), "lr")
    led = pr("led")
    if led > 0:
        g = Ls["led"].copy()
        fl = 0.85 + 0.15 * math.sin(lt * 5)
        g.putalpha(g.getchannel("A").point(lambda v: int(v * led * fl)))
        L.alpha_composite(g)
    wipe(L, Ls["slab"], ELBOX["slab"], pr("slab"), "lr")
    f = pr("fire")
    if f > 0:
        fl = Ls["fire"].copy(); fl.putalpha(fl.getchannel("A").point(lambda v: int(v * f)))
        L.alpha_composite(fl)
    t_ = pr("tv")
    if t_ > 0:
        tv = Ls["tv"].copy(); tv.putalpha(tv.getchannel("A").point(lambda v: int(v * t_)))
        L.alpha_composite(tv)
    fr.alpha_composite(L)
    D = new_layer(); dd = ImageDraw.Draw(D)
    # contorno dorado progresivo
    o = pr("outline")
    if o > 0:
        x0, y0, x1, y1 = ER(0, 0, 4200, 2400)
        per = [(x0, y1), (x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        segs = [(per[i], per[i + 1]) for i in range(4)]
        lens = [math.dist(a, b) for a, b in segs]; tot = sum(lens) * o
        for (a, b), ln in zip(segs, lens):
            if tot <= 0: break
            u = min(1, tot / ln); dd.line([a, lerp(a, b, u)], fill=GOLD_L + (255,), width=3); tot -= ln
    dm = pr("dims")
    if dm > 0:
        x0, y0, x1, y1 = ER(0, 0, 4200, 2400)
        dim_small(D, (x0, y0 - 40), (x1, y0 - 40), dm, T["el_w"], (0, -30))
        dim_small(D, (x0 - 44, y1), (x0 - 44, y0), dm, T["el_h"], (0, 0), vertical=True)
    sp = pr("slab")
    if sp >= 1:
        a_ = ease_out((lt - EL_T["slab"][1] * k) / 0.5)
        b = ELBOX["slab"]
        tag(D, T["el_slab"], (b[0] + b[2]) / 2 - 150, b[1] + 40, a_)
    fp = pr("fire")
    if fp >= 1:
        a_ = ease_out((lt - EL_T["fire"][1] * k) / 0.5)
        b = ELBOX["fire"]; tag(D, T["el_fire"], (b[0] + b[2]) / 2, b[3] + 46, a_, small=True)
    tp = pr("tv")
    if tp >= 1:
        a_ = ease_out((lt - EL_T["tv"][1] * k) / 0.5)
        c = EP(2050, 1100)
        crosshair(D, c, a_, r=14)
        yb = EP(0, 0)[1]
        dd.line([(c[0], c[1] + 20), (c[0], yb)], fill=GOLD_L + (int(200 * a_),), width=2)
        tag(D, T["el_tv"], c[0], c[1] - 40, a_, small=True)
    fr.alpha_composite(D)
    # títulos y leyenda
    a, dy = reveal(lt, 0.2, d + 1, 0.5)
    title(fr, kicker if kicker is not None else T["el_k"], T["el_t"], 250, a, dy, italic=True, size=88, tline=(lt - 0.4) / 0.6)
    for i, ((key, sw), txt) in enumerate(zip(LEG, T["legend"])):
        t0 = EL_T[key][0] * k
        a_, dy_ = reveal(lt, t0, d + 1, 0.45)
        if a_ <= 0: continue
        y = 1250 + i * 66 + dy_
        chip(fr, 300, y, sw, a_)
        f_ = font(SANS, 34)
        draw_text(fr, txt, f_, 340 + text_w(txt, f_, 1) / 2, y, CREAM, a_, track=1, shadow=False)
    return fr.convert("RGB")

def dim_small(L, p, q, prog, label, off, vertical=False):
    d = ImageDraw.Draw(L); col = GOLD_L + (230,)
    e = lerp(p, q, prog)
    d.line([p, e], fill=col, width=2)
    if vertical:
        for c in (p, e): d.line([(c[0] - 10, c[1]), (c[0] + 10, c[1])], fill=col, width=2)
    else:
        for c in (p, e): d.line([(c[0], c[1] - 10), (c[0], c[1] + 10)], fill=col, width=2)
    a = ease_out((prog - 0.5) / 0.5)
    if a > 0:
        m = lerp(p, q, 0.5)
        f = font(SANS_M, 26)
        if vertical:
            tw = text_w(label, f, 2, NUMF)
            t = Image.new("RGBA", (int(tw + 30), 44), (0, 0, 0, 0))
            draw_text(t, label, f, t.width / 2, 22, GOLD_L, a, track=2, shadow=False, feat=NUMF)
            t = t.rotate(90, expand=True, resample=Image.BICUBIC)
            ImageDraw.Draw(L).rectangle([m[0] - 18, m[1] - t.height / 2, m[0] + 18, m[1] + t.height / 2], fill=NAVY_D + (255,))
            L.alpha_composite(t, (int(m[0] - t.width / 2), int(m[1] - t.height / 2)))
        else:
            tw = text_w(label, f, 2, NUMF)
            ImageDraw.Draw(L).rectangle([m[0] - tw / 2 - 14, m[1] - 18, m[0] + tw / 2 + 14, m[1] + 18], fill=NAVY_D + (255,))
            draw_text(L, label, f, m[0], m[1], GOLD_L, a, track=2, shadow=False, feat=NUMF)

def tag(L, txt, cx, cy, a, small=False):
    if a <= 0: return
    f = font(SANS_M, 22 if small else 26)
    tw = text_w(txt, f, 2, NUMF)
    ImageDraw.Draw(L).rounded_rectangle([cx - tw / 2 - 16, cy - 20, cx + tw / 2 + 16, cy + 20], radius=20,
                                        fill=NAVY_D + (int(215 * a),), outline=GOLD_L + (int(255 * a),), width=2)
    draw_text(L, txt, f, cx, cy, WHITE, a, track=2, shadow=False, feat=NUMF)

@lru_cache(None)
def chip_img(sw):
    r = 24
    if sw is None:
        im = Image.new("RGB", (2 * r, 2 * r), (16, 12, 10)); d = ImageDraw.Draw(im)
        for i in range(5):
            x = 8 + i * 8; d.polygon([(x - 4, 40), (x, 18 + (i % 2) * 6), (x + 4, 40)], fill=(255, 150, 50))
    else:
        im = swatch(sw).resize((2 * r, 2 * r), Image.LANCZOS)
    m = Image.new("L", (8 * r, 8 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 8 * r - 1, 8 * r - 1], fill=255)
    m = m.resize((2 * r, 2 * r), Image.LANCZOS)
    out = Image.new("RGBA", (2 * r + 6, 2 * r + 6), (0, 0, 0, 0))
    ring = Image.new("L", (8 * r + 24, 8 * r + 24), 0); ImageDraw.Draw(ring).ellipse([0, 0, 8 * r + 23, 8 * r + 23], fill=255)
    ring = ring.resize((2 * r + 6, 2 * r + 6), Image.LANCZOS)
    out.paste(Image.new("RGBA", out.size, GOLD_L + (255,)), (0, 0), ring)
    im = im.convert("RGBA"); im.putalpha(m)
    out.alpha_composite(im, (3, 3))
    return out

def chip(L, cx, cy, sw, a):
    c = chip_img(sw).copy()
    c.putalpha(c.getchannel("A").point(lambda v: int(v * a)))
    L.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))

def sc_render(lt, d):
    im = photo("render")
    s = (W / im.width) * (1.0 + 0.08 * ease_io(lt / d))
    fr, _ = card("render", s, im.width * (0.5 + 0.04 * ease_io(lt / d)), im.height * 0.48, im.height * W / im.width, 900)
    fr = finish(fr)
    L = new_layer()
    a, dy = reveal(lt, 0.0, d + 1, 0.4)
    title(L, T["rd_k"], T["el_t"], 250, a, dy, italic=True, size=88)
    draw_text(L, T["rd_note"], font(SANS_L, 24), W / 2, 1290, CREAM, a * 0.75, track=3)
    return flat(fr, L)

def sc_clip(lt, d, n, t0, kb=(1.0, 1.06, 0.5, 0.5, 0.5, 0.5), step=None, speed=1.0, kicker=None):
    fr = cover(clip_at(n, t0 + lt * speed), clamp(lt / d), *kb)
    fr = finish(shade(fr, 2 if step else 1, 2))
    if not step: return fr
    L = new_layer()
    num, txt = step
    a, dy = reveal(lt, 0.1, d + 0.3, 0.35)
    draw_text(L, (kicker or T["step_k"]) + "  ·  " + num, font(SANS_M, 27), W / 2, 250 + dy, GOLD_L, a, track=7, feat=NUMF)
    gold_line(L, W / 2, 294 + dy, 80 * ease_out((lt - 0.2) / 0.5), a)
    draw_text(L, txt, font(SERIF, 90), W / 2, 380 + dy, CREAM, a)
    return flat(fr, L)

def sc_ba(lt, d):
    im = photo("day")
    s = W / 1400
    def frame_of(name):
        return card(name, s, 812, 600, 1200 * s * 0.92, 900, bg=blur_bg("day"))[0]
    a_, b_ = frame_of("before"), frame_of("day")
    w0, w1 = 0.9 * d / 4.0, 2.2 * d / 4.0
    xcut = int(W * ease_io((lt - w0) / (w1 - w0)))
    fr = a_.copy()
    if xcut > 0: fr.paste(b_.crop((0, 0, xcut, H)), (0, 0))
    fr = finish(fr)
    L = new_layer(); dl = ImageDraw.Draw(L)
    top, bot = 900 - 1200 * s * 0.46, 900 + 1200 * s * 0.46
    if 0 < xcut < W:
        dl.rectangle([xcut - 3, top, xcut + 3, bot], fill=GOLD_L + (255,))
        dl.ellipse([xcut - 34, 900 - 34, xcut + 34, 900 + 34], fill=GOLD_L + (255,))
        dl.polygon([(xcut - 18, 900), (xcut - 6, 889), (xcut - 6, 911)], fill=NAVY + (255,))
        dl.polygon([(xcut + 18, 900), (xcut + 6, 889), (xcut + 6, 911)], fill=NAVY + (255,))
    a1 = reveal(lt, 0.05, w0 + (w1 - w0) * 0.5)[0]
    a2 = reveal(lt, w0 + (w1 - w0) * 0.5, d + 1)[0]
    draw_text(L, T["before"], font(SANS_B, 44), W / 2, 330, CREAM, a1, track=16)
    draw_text(L, T["after"], font(SANS_B, 44), W / 2, 330, GOLD_L, a2, track=16)
    gold_line(L, W / 2, 385, 80, max(a1, a2))
    return flat(fr, L)

def sc_pan(lt, d, t0=0.0, speed=0.9, txt=True):
    fr = cover(clip_at("hd_pan", t0 + lt * speed), clamp(lt / d), 1.02, 1.08, 0.5, 0.5, 0.5, 0.48)
    fr = finish(shade(fr, 2, 2))
    if not txt: return fr
    L = new_layer()
    a, dy = reveal(lt, 0.2, d + 0.3, 0.45)
    title(L, T["light_k"], T["light_t"], 230, a, dy, italic=True, size=84, tline=(lt - 0.4) / 0.6)
    return flat(fr, L)

def sc_villa(lt, d, t0=0.0, speed=1.0):
    fr = cover(clip_at("hd_villa", t0 + lt * speed), clamp(lt / d), 1.0, 1.06, 0.5, 0.5, 0.5, 0.5)
    fr = finish(shade(fr, 2, 1))
    L = new_layer()
    a, dy = reveal(lt, 0.25, d + 1, 0.5)
    title(L, T["villa_k"], T["villa_t"], 230, a, dy, italic=True, size=110, tline=(lt - 0.45) / 0.6)
    return flat(fr, L)

def sc_real(lt, d, name="night"):
    fr = cover(photo(name), clamp(lt / d), 1.14, 1.0, 0.49, 0.56, 0.49, 0.52)
    fr = finish(shade(fr, 2, 2))
    L = new_layer()
    a, dy = reveal(lt, 0.3, d + 1, 0.5)
    draw_text(L, T["real_k"], font(SANS_M, 27), W / 2, 230 + dy, GOLD_L, a, track=8)
    gold_line(L, W / 2, 274 + dy, 80 * ease_out((lt - 0.5) / 0.6), a)
    draw_text(L, T["real1"], font(SERIF_I, 112), W / 2, 370 + dy, CREAM, a)
    a2, dy2 = reveal(lt, 0.8, d + 1, 0.5)
    draw_text(L, T["real2"], font(SERIF_I, 112), W / 2, 485 + dy2, CREAM, a2)
    return flat(fr, L)

# ====================================================================== timelines
MAP_CLIP = "tv_mapa_" + LANG
S = lambda t, d, fn, fade=0.0, **kw: dict(t=t, d=d, fn=fn, fade=fade, kw=kw)
ST = T["steps"]

if CUT == "main":
    SHOTS = [
        S(0.0, 3.0, sc_hook),
        S(3.0, 4.6, sc_map, 0.45),
        S(7.6, 3.5, sc_villa, 0.45, t0=0.3, speed=1.0),
        S(11.1, 14.4, sc_presenter, 0.35),
        S(25.5, 5.6, sc_clip, 0.45, n="hd_villa", t0=3.6, speed=0.88, kb=(1.0, 1.08, 0.5, 0.5, 0.5, 0.5)),
        S(31.1, 8.2, sc_wall, 0.4, intro=1.4, meas=1.6),
        S(39.3, 8.8, sc_elev, 0.45),
        S(48.1, 1.8, sc_render, 0.45),
        S(49.9, 2.7, sc_clip, 0.35, n="hd_base", t0=0.3, kb=(1.05, 1.0, 0.5, 0.5, 0.5, 0.5), step=ST[0]),
        S(52.6, 1.8, sc_clip, 0.3, n="hd_base", t0=3.0, kb=(1.12, 1.2, 0.45, 0.55, 0.45, 0.6)),
        S(54.4, 1.8, sc_clip, 0.3, n="hd_fija", t0=0.0, speed=0.8, kb=(1.8, 1.9, 0.45, 0.1, 0.47, 0.12), step=ST[1]),
        S(56.2, 1.5, sc_clip, 0.3, n="hd_losa", t0=0.5, kb=(1.0, 1.06, 0.5, 0.5, 0.5, 0.5), step=ST[2]),
        S(57.7, 1.4, sc_clip, 0.3, n="hd_fija", t0=0.3, kb=(1.06, 1.0, 0.5, 0.45, 0.5, 0.5)),
        S(59.1, 3.2, sc_clip, 0.3, n="hd_tele", t0=0.5, kb=(1.0, 1.05, 0.5, 0.45, 0.5, 0.45), step=ST[3]),
        S(62.3, 3.8, sc_clip, 0.3, n="hd_tele", t0=12.5, kb=(1.05, 1.0, 0.5, 0.4, 0.5, 0.4)),
        S(66.1, 4.4, sc_clip, 0.3, n="hd_paco", t0=0.5, kb=(1.0, 1.05, 0.5, 0.45, 0.5, 0.45)),
        S(70.5, 3.4, sc_ba, 0.35),
        S(73.9, 3.2, sc_pan, 0.35),
        S(77.1, 3.6, sc_real, 0.4),
    ]
    END, TOTAL = 80.7, 87.5
    VO_AT = [25.8, 31.5, 39.5, 50.2, 62.5, 71.1, 81.4]
    PRES_AT = 11.1
    CHAPTERS = [(31.1, 39.3), (39.3, 49.9), (49.9, 70.5), (70.5, END)]
    COVER_T = 2.7
elif CUT == "c60":  # 60 s: versión completa recortada (historias / reels)
    SHOTS = [
        S(0.0, 3.0, sc_hook),
        S(3.0, 4.4, sc_map, 0.45),
        S(7.4, 13.8, sc_presenter, 0.35),
        S(21.2, 7.7, sc_wall, 0.4, intro=1.4, meas=1.6),
        S(28.9, 8.4, sc_elev, 0.45),
        S(37.3, 2.7, sc_clip, 0.35, n="hd_base", t0=0.3, kb=(1.05, 1.0, 0.5, 0.5, 0.5, 0.5), step=ST[0]),
        S(40.0, 1.6, sc_clip, 0.3, n="hd_base", t0=3.0, kb=(1.12, 1.2, 0.45, 0.55, 0.45, 0.6)),
        S(41.6, 1.8, sc_clip, 0.3, n="hd_fija", t0=0.0, speed=0.8, kb=(1.8, 1.9, 0.45, 0.1, 0.47, 0.12), step=ST[1]),
        S(43.4, 1.5, sc_clip, 0.3, n="hd_losa", t0=0.5, kb=(1.0, 1.06, 0.5, 0.5, 0.5, 0.5), step=ST[2]),
        S(44.9, 1.1, sc_clip, 0.3, n="hd_fija", t0=0.3, kb=(1.06, 1.0, 0.5, 0.45, 0.5, 0.5)),
        S(46.0, 3.9, sc_clip, 0.3, n="hd_tele", t0=12.5, kb=(1.05, 1.0, 0.5, 0.4, 0.5, 0.4), step=ST[3]),
        S(49.9, 3.3, sc_ba, 0.35),
        S(53.2, 2.7, sc_real, 0.4),
    ]
    END, TOTAL = 55.9, 60.0
    VO_AT = [None, 21.4, 29.1, 37.6, 46.2, 50.4, 56.3]
    PRES_AT = 7.4
    CHAPTERS = [(21.2, 28.9), (28.9, 37.3), (37.3, 49.9), (49.9, END)]
    COVER_T = 2.7
else:  # corto 30 s: música + rótulos
    WALL_MEAS = 0.7
    SHOTS = [
        S(0.0, 2.8, sc_hook),
        S(2.8, 1.8, sc_villa, 0.3, t0=0.5, speed=1.6),
        S(4.6, 4.2, sc_wall, 0.3, intro=1.0, meas=0.7),
        S(8.8, 4.2, sc_elev, 0.4, kicker=T["el_k"]),
        S(13.0, 1.5, sc_clip, 0.3, n="hd_base", t0=0.6, kb=(1.05, 1.0, 0.5, 0.5, 0.5, 0.5), step=ST[0], speed=1.2),
        S(14.5, 1.4, sc_clip, 0.25, n="hd_fija", t0=0.0, speed=0.8, kb=(1.8, 1.9, 0.45, 0.1, 0.47, 0.12), step=ST[1]),
        S(15.9, 1.5, sc_clip, 0.25, n="hd_losa", t0=0.7, step=ST[2]),
        S(17.4, 1.4, sc_clip, 0.25, n="hd_fija", t0=0.3, kb=(1.06, 1.0, 0.5, 0.45, 0.5, 0.5), speed=1.2),
        S(18.8, 1.6, sc_clip, 0.25, n="hd_tele", t0=12.5, kb=(1.05, 1.0, 0.5, 0.4, 0.5, 0.4), step=ST[3], speed=1.4),
        S(20.4, 2.8, sc_ba, 0.3),
        S(23.2, 2.4, sc_real, 0.35),
    ]
    END, TOTAL = 25.6, 30.0
    VO_AT, PRES_AT = [], None
    CHAPTERS = [(4.6, 8.8), (8.8, 13.0), (13.0, 20.4), (20.4, END)]
    COVER_T = 2.5

def shot_frame(s, t):
    lt = clamp(t - s["t"], 0, s["d"] - 1e-3)
    return s["fn"](lt, s["d"], **s["kw"])

def cur(t):
    idx = 0
    for i, s in enumerate(SHOTS):
        if t >= s["t"]: idx = i
    return idx

def background(t):
    i = cur(t); s = SHOTS[i]
    f = shot_frame(s, t)
    if s["fade"] and i > 0 and t < s["t"] + s["fade"]:
        p = SHOTS[i - 1]
        f = Image.blend(shot_frame(p, min(t, p["t"] + p["d"] - 1e-3)), f, ease_io((t - s["t"]) / s["fade"]))
    return f

# ---------------------------------------------------------------- subtítulos
def build_caps():
    caps = []
    def add(chunks, t0, end):
        for j, (o, txt) in enumerate(chunks):
            a = t0 + o
            b = t0 + (chunks[j + 1][0] if j + 1 < len(chunks) else end)
            caps.append((a, b, txt))
    for i, at in enumerate(VO_AT[:6]):
        if at is None: continue
        add(VO_CH[LANG][i + 1], at, VO_LEN[LANG][i] + 0.25)
    if PRES_AT is not None:
        ch = PRES_CH[LANG]
        for j, (o, txt) in enumerate(ch):
            nxt = ch[j + 1][0] if j + 1 < len(ch) else (13.4 if LANG == "es" else 13.6)
            end = min([nxt] + [e for e in PRES_END if e > o])
            caps.append((PRES_AT + o, PRES_AT + end, txt))
    if CUT == "main":
        TT, PT = 59.1, 66.1
        pc = NAT_PACO[LANG]
        if LANG == "es":
            caps.append((TT + 1.6, TT + 3.1, NAT_TELE[LANG]))
            caps.append((PT + pc[0][0], PT + pc[1][0], pc[0][1]))
            caps.append((PT + pc[1][0], PT + 4.3, pc[1][1]))
        else:   # en inglés lo dice el narrador (vo_en/l8) a los 66,4 s
            caps.append((66.5, 66.5 + pc[1][0], pc[0][1]))
            caps.append((66.5 + pc[1][0], 66.5 + 4.4, pc[1][1]))
    return sorted(caps)
CAPS = build_caps()
CAP_Y = 1560 if story_safe.ON else 1640

def wrap(words, f, maxw):
    lines, cur_ = [], []
    for w in words:
        if cur_ and text_w(" ".join(cur_ + [w]), f) > maxw:
            lines.append(cur_); cur_ = [w]
        else: cur_.append(w)
    if cur_: lines.append(cur_)
    return lines

def draw_caps(L, t):
    f = font(SANS_B, 44)
    for a, b, txt in CAPS:
        if not (a <= t < b): continue
        words = txt.split()
        lt, dur = t - a, max(0.3, b - a - 0.2)
        al = ease_out(lt / 0.15) * (1 - ease_io((t - (b - 0.1)) / 0.1))
        wts = [len(w) + 1 for w in words]; tot = sum(wts)
        acc, cur_i = 0, len(words) - 1
        for i, wt in enumerate(wts):
            acc += wt
            if lt < dur * 0.9 * acc / tot: cur_i = i; break
        lines = wrap(words, f, 990)
        sp = f.getlength(" ")
        k = 0
        for li, ln in enumerate(lines):
            y = CAP_Y + li * 64 - (len(lines) - 1) * 32 + (1 - ease_out(lt / 0.2)) * 14
            lw = text_w(" ".join(ln), f)
            x = W / 2 - lw / 2
            for w in ln:
                ww = text_w(w, f)
                col = GOLD_L if k == cur_i else WHITE
                draw_text(L, w, f, x + ww / 2, y, col, al, feat=NUMF)
                x += ww + sp; k += 1

def draw_chapters(L, t):
    t0, t1 = CHAPTERS[0][0], CHAPTERS[-1][1]
    a = ease_out((t - t0) / 0.5) * (1 - ease_io((t - (t1 - 0.4)) / 0.4))
    if a <= 0: return
    f = font(SANS_M, 22)
    names = T["chapters"]
    act = max(i for i, (c0, _) in enumerate(CHAPTERS) if t >= c0)
    ws = [text_w(n, f, 4) for n in names]
    gap = 54
    x = W / 2 - (sum(ws) + gap * (len(names) - 1)) / 2
    d = ImageDraw.Draw(L)
    y = 118
    for i, (n, w) in enumerate(zip(names, ws)):
        on = i == act
        col = GOLD_L if on else CREAM
        draw_text(L, n, f, x + w / 2, y, col, a * (1.0 if on else 0.5), track=4, shadow=True)
        if on:
            c0, c1 = CHAPTERS[i]
            pg = clamp((t - c0) / (c1 - c0))
            d.rectangle([x, y + 22, x + w * pg, y + 25], fill=GOLD_L + (int(255 * a),))
        if i < len(names) - 1:
            d.ellipse([x + w + gap / 2 - 3, y - 3, x + w + gap / 2 + 3, y + 3], fill=CREAM + (int(110 * a),))
        x += w + gap

def overlay(t, fr):
    L = new_layer()
    if not story_safe.ON: draw_chapters(L, t)
    draw_caps(L, t)
    return flat(fr, L)

_cov = None
def cover_frame():
    global _cov
    if _cov is None: _cov = render_frame(COVER_T, False)
    return _cov

def render_frame(t, with_cover=True):
    R.END, R.TOTAL = END, TOTAL
    if with_cover and t < 0.4:
        return Image.blend(cover_frame(), render_frame(t, False), ease_io(t / 0.4))
    if t >= END:
        under = overlay(t, background(t)) if t < END + 0.7 else ENDBG
        return R.endcard(t, under)
    return overlay(t, background(t))

def out_path():
    return os.path.join(ROOT, "out", f"tv_{CUT}_{LANG}{'_story' if story_safe.ON else ''}_video.mp4")

def main():
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[1] == "stills":
        d = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "out")
        for ts in map(float, sys.argv[2].split(",")):
            render_frame(ts).save(os.path.join(d, f"tv{CUT}{LANG}_{ts:05.2f}.jpg"), quality=88)
        return
    a0 = float(os.environ.get("T0", 0)); a1 = float(os.environ.get("T1", TOTAL))
    out = os.environ.get("OUT", out_path())
    n0, n1 = int(a0 * FPS), int(a1 * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n0, n1):
        p.stdin.write(render_frame(i / FPS).tobytes())
        if i % 150 == 0: print(f"{i}/{n1}", flush=True)
    p.stdin.close(); p.wait()
    print("OK", out)

if __name__ == "__main__":
    main()
