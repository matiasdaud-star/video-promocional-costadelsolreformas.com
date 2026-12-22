#!/usr/bin/env python3
"""Anuncio Costa del Sol Reformas: render 9:16 frame a frame con PIL y ffmpeg."""
import math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
SEL = os.path.join(ROOT, "selects")
FONTS = os.path.join(ROOT, "fonts")
W, H, FPS = 1080, 1920, 30
NAVY, NAVY_D = (11, 37, 69), (6, 15, 30)
GOLD, GOLD_L = (184, 138, 46), (217, 180, 92)
CREAM = (246, 241, 232)

def font(name, size, _c={}):
    k = (name, size)
    if k not in _c:
        _c[k] = ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), size)
    return _c[k]
SERIF, SERIF_I, SERIF_B = "CormorantGaramond-500", "CormorantGaramond-500i", "CormorantGaramond-600"
SANS, SANS_L, SANS_M, SANS_B = "Montserrat-400", "Montserrat-300", "Montserrat-500", "Montserrat-600"

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 3 * x * x - 2 * x * x * x

# ---------- imágenes ----------
_img = {}
def load(name):
    if name not in _img:
        im = Image.open(os.path.join(SEL, name + ".jpg")).convert("RGB")
        # grade: algo más de contraste, saturación contenida, toque cálido
        im = ImageEnhance.Contrast(im).enhance(1.08)
        im = ImageEnhance.Color(im).enhance(0.95)
        r, g, b = im.split()
        r = r.point(lambda v: min(255, int(v * 1.03 + 2)))
        b = b.point(lambda v: int(v * 0.96))
        im = Image.merge("RGB", (r, g, b))
        _img[name] = im
    return _img[name]

def kenburns(name, p, z0=1.0, z1=1.1, fx0=0.5, fy0=0.5, fx1=0.5, fy1=0.5):
    """p en 0..1. Zoom de z0 a z1 y paso del punto focal (fx,fy en fracción de la imagen)."""
    im = load(name)
    iw, ih = im.size
    k = max(W / iw, H / ih)
    e = ease_io(p) * 0.85 + p * 0.15
    s = k * (z0 + (z1 - z0) * e)
    fx = fx0 + (fx1 - fx0) * e
    fy = fy0 + (fy1 - fy0) * e
    vw, vh = W / s, H / s                       # ventana visible en coords de origen
    cx = clamp(fx * iw, vw / 2, iw - vw / 2)
    cy = clamp(fy * ih, vh / 2, ih - vh / 2)
    a = 1 / s
    return im.transform((W, H), Image.AFFINE, (a, 0, cx - W / 2 * a, 0, a, cy - H / 2 * a),
                        resample=Image.BICUBIC)

# viñeta y degradados precalculados
def _vignette():
    small = Image.new("L", (108, 192))
    px = small.load()
    for y in range(192):
        for x in range(108):
            dx, dy = (x - 54) / 54, (y - 96) / 96
            d = math.sqrt(dx * dx * 0.9 + dy * dy * 0.6)
            px[x, y] = int(255 * clamp(1 - 0.55 * max(0, d - 0.45) ** 1.6))
    return small.resize((W, H), Image.BICUBIC)
VIG = _vignette()
BLACK = Image.new("RGB", (W, H), (0, 0, 0))

def grad_bottom(h0=0.55, strength=0.85):
    m = Image.new("L", (1, H))
    for y in range(H):
        t = clamp((y / H - h0) / (1 - h0))
        m.putpixel((0, y), int(255 * strength * t ** 1.4))
    return m.resize((W, H))
GRAD_B = grad_bottom()
GRAD_T = grad_bottom(0.6, 0.6).transpose(Image.FLIP_TOP_BOTTOM)
NAVY_IMG = Image.new("RGB", (W, H), NAVY_D)

def finish(frame):
    return Image.composite(frame, BLACK, VIG)

# ---------- texto ----------
def text_w(txt, f, track=0, feat=None):
    if not txt: return 0
    return sum(f.getlength(c, features=feat) for c in txt) + track * (len(txt) - 1)

def draw_text(layer, txt, f, cx, y, fill, alpha=1.0, track=0, anchor="mm", shadow=True, feat=None):
    """Texto centrado en cx con tracking; y es la línea media."""
    if alpha <= 0: return
    d = ImageDraw.Draw(layer)
    a = int(255 * clamp(alpha))
    tw = text_w(txt, f, track, feat)
    x = cx - tw / 2
    if shadow:
        sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        xx = x
        for c in txt:
            sd.text((xx, y + 3), c, font=f, fill=(0, 0, 0, int(a * 0.55)), anchor="lm", features=feat)
            xx += f.getlength(c, features=feat) + track
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        layer.alpha_composite(sh)
    for c in txt:
        d.text((x, y), c, font=f, fill=fill + (a,), anchor="lm", features=feat)
        x += f.getlength(c, features=feat) + track

def reveal(t, t0, t1, fade=0.45):
    """alpha y desplazamiento de un elemento visible entre t0 y t1."""
    if t < t0 or t > t1: return 0, 0
    a_in = ease_out((t - t0) / fade)
    a_out = 1 - ease_io((t - (t1 - fade * 0.8)) / (fade * 0.8))
    return min(a_in, a_out), (1 - a_in) * 34

def gold_line(layer, cx, y, w, alpha, thick=3):
    if alpha <= 0 or w <= 0: return
    d = ImageDraw.Draw(layer)
    d.rectangle([cx - w / 2, y - thick / 2, cx + w / 2, y + thick / 2], fill=GOLD_L + (int(255 * alpha),))

def star(layer, cx, cy, r, color, alpha):
    d = ImageDraw.Draw(layer)
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color + (int(255 * alpha),))

# ---------- timeline ----------
# (inicio, duración, nombre, params kenburns, fundido de entrada)
SHOTS = [
    (0.0, 3.4, "01_terraza_noche", dict(z0=1.02, z1=1.16, fx0=0.42, fy0=0.55, fx1=0.40, fy1=0.58), 0),
    (3.4, 1.8, "02_barbacoa_noche", dict(z0=1.12, z1=1.02, fx0=0.45, fy0=0.5, fx1=0.55, fy1=0.5), 0.45),
    # 5.2 – 9.6 antes/después (especial)
    (9.6, 1.15, "05_ducha_oro", dict(z0=1.05, z1=1.15, fy0=0.45, fy1=0.5), 0.3),
    (10.75, 1.15, "06_lavabo_oro", dict(z0=1.12, z1=1.03), 0.25),
    (11.9, 1.15, "09_bano_negro", dict(z0=1.03, z1=1.12, fy0=0.55, fy1=0.5), 0.25),
    (13.05, 1.15, "08_cocina_negra", dict(z0=1.1, z1=1.02, fy0=0.5, fy1=0.55), 0.25),
    (14.2, 1.15, "11_cocina_blanca", dict(z0=1.02, z1=1.1, fx0=0.35, fx1=0.45), 0.25),
    (15.35, 1.15, "07_armarios", dict(z0=1.03, z1=1.12, fx0=0.45, fx1=0.4), 0.25),
    (16.5, 1.15, "12_pasillo", dict(z0=1.12, z1=1.02), 0.25),
    (17.65, 1.75, "15_terraza", dict(z0=1.04, z1=1.14, fx0=0.45, fx1=0.5), 0.35),
    (19.4, 1.75, "17_salon_cocina", dict(z0=1.12, z1=1.03, fx0=0.5, fx1=0.42), 0.3),
    (21.15, 1.75, "16_jardin", dict(z0=1.03, z1=1.12, fx0=0.5, fx1=0.55), 0.3),
    (22.9, 1.75, "18_terraza_atardecer", dict(z0=1.1, z1=1.02, fx0=0.5, fx1=0.45), 0.3),
]
BA = (5.2, 4.4)          # antes/después
END = 24.65              # tarjeta final
TOTAL = 30.0

def shot_frame(i, t):
    s0, dur, name, kb, _ = SHOTS[i]
    p = clamp((t - s0) / dur)
    return kenburns(name, p, **kb)

def before_after(t):
    s0, dur = BA
    lt = t - s0
    p = clamp(lt / dur)
    a = kenburns("03_bano_antes", p, z0=1.04, z1=1.12, fy0=0.5, fy1=0.48)
    b = kenburns("04_bano_despues", p, z0=1.04, z1=1.12, fy0=0.5, fy1=0.48)
    w0, w1 = 1.35, 2.6
    wp = ease_io((lt - w0) / (w1 - w0))
    xcut = int(W * wp)
    frame = a.copy()
    if xcut > 0:
        frame.paste(b.crop((0, 0, xcut, H)), (0, 0))
    return frame, xcut, lt

def background(t):
    if BA[0] <= t < BA[0] + BA[1]:
        f, _, _ = before_after(t)
        return f
    # tramo de planos
    cur = None
    for i, s in enumerate(SHOTS):
        if s[0] <= t < s[0] + s[1] + 0.001:
            cur = i
    if cur is None:
        cur = len(SHOTS) - 1
    f = shot_frame(cur, t)
    s0, _, _, _, fade = SHOTS[cur]
    if fade and t < s0 + fade:
        # fundido desde el plano anterior (o desde antes/después)
        prev_t = t
        if cur > 0 and abs(SHOTS[cur - 1][0] + SHOTS[cur - 1][1] - s0) < 0.01:
            pf = shot_frame(cur - 1, prev_t)
        elif abs(BA[0] + BA[1] - s0) < 0.01:
            pf, _, _ = before_after(min(prev_t, BA[0] + BA[1] - 0.001))
        else:
            pf = None
        if pf is not None:
            f = Image.blend(pf, f, ease_io((t - s0) / fade))
    if s0 <= t and SHOTS[cur][2] == "02_barbacoa_noche" and t >= BA[0] - 0.4:
        nb, _, _ = before_after(BA[0])
        f = Image.blend(f, nb, ease_io((t - (BA[0] - 0.4)) / 0.4))
    return f

# ---------- capas de texto ----------
CAT = [(9.6, 13.05, "Baños"), (13.05, 15.35, "Cocinas"), (15.35, 17.65, "Reformas integrales")]
STATS = [
    (17.65, "2010", "REFORMANDO DESDE", None),
    (19.4, "4,7", "VALORACIÓN EN GOOGLE", "star"),
    (21.15, "2 años", "GARANTÍA DE OBRA POR ESCRITO", None),
    (22.9, "100%", "EQUIPO PROPIO · PRECIO CERRADO", None),
]

def overlay(t, frame):
    # oscurecimiento para legibilidad
    if t < BA[0]:
        frame = Image.composite(NAVY_IMG, frame, GRAD_B)
    elif 9.6 <= t < 17.65:
        frame = Image.composite(NAVY_IMG, frame, GRAD_B)
    elif 17.65 <= t < END:
        k = ease_out((t - 17.65) / 0.5) * 0.55
        frame = Image.blend(frame, NAVY_IMG, k)
    if BA[0] <= t < BA[0] + BA[1]:
        frame = Image.composite(NAVY_IMG, frame, GRAD_T)
        frame = Image.composite(NAVY_IMG, frame, GRAD_B)

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx = W / 2

    # Gancho
    a, dy = reveal(t, 0.45, 3.25)
    if a:
        draw_text(layer, "COSTA DEL SOL · LUXURY RENOVATIONS", font(SANS_M, 26), cx, 1335 + dy, GOLD_L, a, track=6)
        gold_line(layer, cx, 1385 + dy, 90 * ease_out((t - 0.6) / 0.8), a)
    a, dy = reveal(t, 0.75, 3.3)
    if a:
        draw_text(layer, "El hogar que", font(SERIF_I, 92), cx, 1480 + dy, CREAM, a)
    a, dy = reveal(t, 1.05, 3.3)
    if a:
        draw_text(layer, "siempre imaginaste", font(SERIF_I, 92), cx, 1580 + dy, CREAM, a)
    # Segundo plano
    a, dy = reveal(t, 3.6, 5.15)
    if a:
        draw_text(layer, "Reformas de lujo", font(SERIF, 96), cx, 1500 + dy, CREAM, a)
        draw_text(layer, "DISEÑO · OBRA · LLAVE EN MANO", font(SANS_M, 28), cx, 1600 + dy, GOLD_L, a, track=6)

    # Antes / después
    if BA[0] <= t < BA[0] + BA[1]:
        _, xcut, lt = before_after(t)
        if 0 < xcut < W:
            d = ImageDraw.Draw(layer)
            d.rectangle([xcut - 2, 0, xcut + 2, H], fill=GOLD_L + (255,))
            # tirador
            d.ellipse([xcut - 34, H / 2 - 34, xcut + 34, H / 2 + 34], fill=GOLD_L + (255,))
            d.polygon([(xcut - 18, H / 2), (xcut - 6, H / 2 - 11), (xcut - 6, H / 2 + 11)], fill=NAVY + (255,))
            d.polygon([(xcut + 18, H / 2), (xcut + 6, H / 2 - 11), (xcut + 6, H / 2 + 11)], fill=NAVY + (255,))
        a_ant = reveal(t, BA[0] + 0.15, BA[0] + 2.2)[0]
        a_des = reveal(t, BA[0] + 2.2, BA[0] + BA[1] + 0.2)[0]
        draw_text(layer, "ANTES", font(SANS_B, 40), cx, 210, CREAM, a_ant, track=14)
        draw_text(layer, "DESPUÉS", font(SANS_B, 40), cx, 210, GOLD_L, a_des, track=14)
        gold_line(layer, cx, 260, 70, max(a_ant, a_des))
        a, dy = reveal(t, BA[0] + 2.7, BA[0] + BA[1] + 0.3)
        if a:
            draw_text(layer, "Del proyecto a la entrega", font(SERIF_I, 70), cx, 1640 + dy, CREAM, a)

    # Categorías
    for t0, t1, label in CAT:
        a, dy = reveal(t, t0 + 0.15, t1 + 0.1, fade=0.35)
        if a:
            draw_text(layer, label, font(SERIF, 104), cx, 1580 + dy, CREAM, a)
            gold_line(layer, cx, 1665 + dy, 80 * ease_out((t - t0 - 0.2) / 0.5), a)
    a, _ = reveal(t, 9.75, 17.7, fade=0.4)
    if a:
        draw_text(layer, "MATERIALES PREMIUM · ACABADOS DE AUTOR", font(SANS_M, 24), cx, 1730, GOLD_L, a, track=5)

    # Datos de confianza
    for t0, big, small, extra in STATS:
        a, dy = reveal(t, t0 + 0.15, t0 + 1.75, fade=0.4)
        if not a: continue
        f = font(SERIF_B, 210)
        if extra == "star":
            bw = text_w(big, f)
            draw_text(layer, big, f, cx - 55, 900 + dy, CREAM, a)
            star(layer, cx + bw / 2 + 20, 900 + dy, 58, GOLD_L, a)
        else:
            draw_text(layer, big, f, cx, 900 + dy, CREAM, a)
        gold_line(layer, cx, 1050 + dy, 120 * ease_out((t - t0 - 0.3) / 0.5), a)
        draw_text(layer, small, font(SANS_M, 34), cx, 1120 + dy, GOLD_L, a, track=7)

    frame = frame.convert("RGBA")
    frame.alpha_composite(layer)
    return frame.convert("RGB")

# ---------- tarjeta final ----------
ENDTXT = dict(title="Presupuesto gratis", sub="RESPUESTA EN MENOS DE 24 H · SIN COMPROMISO", phone="612 286 273",
              phone_size=58, zones="Marbella · Benahavís · Estepona · Málaga · Mijas · Fuengirola",
              trust="Garantía 2 años  ·  Equipo propio  ·  Precio cerrado")
LOGO = Image.open(os.path.join(ROOT, "brand", "logo-blanco-nuevo.png")).convert("RGBA")
def _endbg():
    small = Image.new("RGB", (108, 192))
    px = small.load()
    for y in range(192):
        for x in range(108):
            d = clamp(math.hypot((x - 54) / 70, (y - 80) / 110))
            px[x, y] = tuple(int(NAVY[i] * (1 - d) + NAVY_D[i] * d) for i in range(3))
    return small.resize((W, H), Image.BICUBIC)
ENDBG = _endbg()

def endcard(t, under):
    lt = t - END
    base = Image.blend(under, ENDBG, ease_io(lt / 0.7)) if lt < 0.7 else ENDBG.copy()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx = W / 2
    # logo
    la = ease_out((lt - 0.35) / 0.9)
    if la > 0:
        sc = 1.55 * (0.94 + 0.06 * la)
        lg = LOGO.resize((int(LOGO.width * sc), int(LOGO.height * sc)), Image.LANCZOS)
        al = lg.getchannel("A").point(lambda v: int(v * la))
        lg.putalpha(al)
        layer.alpha_composite(lg, (int(cx - lg.width / 2), int(560 - lg.height / 2)))
    gold_line(layer, cx, 900, 520 * ease_out((lt - 1.0) / 0.9), 1.0, thick=2)
    a, dy = reveal(t, END + 1.3, TOTAL + 5)
    draw_text(layer, ENDTXT["title"], font(SERIF, 96), cx, 1020 + dy, CREAM, a)
    draw_text(layer, ENDTXT["sub"], font(SANS_M, 26), cx, 1105 + dy, GOLD_L, a, track=4)
    a, dy = reveal(t, END + 1.9, TOTAL + 5)
    if a:
        # botón teléfono
        d = ImageDraw.Draw(layer)
        bw, bh, by = 640, 128, 1300 + dy
        d.rounded_rectangle([cx - bw / 2, by - bh / 2, cx + bw / 2, by + bh / 2], radius=bh / 2,
                            fill=GOLD + (int(255 * a),))
        draw_text(layer, ENDTXT["phone"], font(SANS_B, ENDTXT["phone_size"]), cx, by, (255, 255, 255), a, track=3, shadow=False)
    a, dy = reveal(t, END + 2.4, TOTAL + 5)
    draw_text(layer, "costadelsolreformas.com", font(SANS, 40), cx, 1450 + dy, CREAM, a, track=2)
    a, dy = reveal(t, END + 2.9, TOTAL + 5)
    draw_text(layer, ENDTXT["zones"], font(SANS_L, 26), cx, 1640 + dy, CREAM, a * 0.8, track=1)
    draw_text(layer, ENDTXT["trust"], font(SANS_M, 26), cx, 1690 + dy, GOLD_L, a, track=1)
    base = base.convert("RGBA")
    base.alpha_composite(layer)
    return base.convert("RGB")

def render_frame(t):
    if t >= END:
        under = overlay(min(t, END + 0.7), finish(background(min(t, END + 0.7)))) if t < END + 0.7 else None
        return endcard(t, under if under is not None else ENDBG)
    return overlay(t, finish(background(t)))

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "out", "anuncio_9x16.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        for ts in map(float, sys.argv[3].split(",")):
            render_frame(ts).save(os.path.join(os.path.dirname(out), f"still_{ts:05.2f}.jpg"), quality=90)
        return
    n = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(i / FPS).tobytes())
        if i % 60 == 0: print(f"{i}/{n}", flush=True)
    p.stdin.close(); p.wait()
    print("OK", out)

if __name__ == "__main__":
    main()
