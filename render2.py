#!/usr/bin/env python3
"""Anuncio v2: mezcla fotos/vídeos del cliente con obras de la web. Reutiliza helpers de render.py."""
import os, sys, glob, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import render as R
from render import (W, H, FPS, CREAM, GOLD, GOLD_L, NAVY, clamp, ease_out, ease_io, font, draw_text,
                    reveal, gold_line, star, text_w, finish, NAVY_IMG, GRAD_B, GRAD_T, ENDBG,
                    SERIF, SERIF_I, SERIF_B, SANS, SANS_L, SANS_M, SANS_B)

ROOT = R.ROOT
CLIPS = os.path.join(ROOT, "clips")

# ---------- fuentes de imagen ----------
_clip = {}
def clip_frames(name):
    if name not in _clip:
        fr = []
        for p in sorted(glob.glob(os.path.join(CLIPS, name, "*.jpg"))):
            im = Image.open(p).convert("RGB")
            im = ImageEnhance.Contrast(im).enhance(1.06)
            im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
            fr.append(im)
        _clip[name] = fr
    return _clip[name]

def cover(im, p, z0=1.0, z1=1.1, fx0=0.5, fy0=0.5, fx1=0.5, fy1=0.5):
    iw, ih = im.size
    k = max(W / iw, H / ih)
    e = ease_io(p) * 0.85 + p * 0.15
    s = k * (z0 + (z1 - z0) * e)
    fx, fy = fx0 + (fx1 - fx0) * e, fy0 + (fy1 - fy0) * e
    vw, vh = W / s, H / s
    cx = clamp(fx * iw, vw / 2, iw - vw / 2)
    cy = clamp(fy * ih, vh / 2, ih - vh / 2)
    a = 1 / s
    return im.transform((W, H), Image.AFFINE, (a, 0, cx - W / 2 * a, 0, a, cy - H / 2 * a),
                        resample=Image.BICUBIC)

_bg = {}
def fit(name, p, z0=1.0, z1=1.06):
    """Imagen horizontal: encajada a lo ancho sobre fondo desenfocado de sí misma."""
    im = R.load(name)
    if name not in _bg:
        b = cover(im, 0, 1.0, 1.0).filter(ImageFilter.GaussianBlur(40))
        _bg[name] = Image.blend(b, NAVY_IMG, 0.45)
    out = _bg[name].copy()
    e = ease_io(p)
    z = z0 + (z1 - z0) * e
    tw = int(W * 0.94 * z)
    th = int(im.height * tw / im.width)
    fg = im.resize((tw, th), Image.BICUBIC)
    # recorte a 94% de ancho visible para que el zoom quede "dentro del marco"
    vw = int(W * 0.94)
    vh = int(im.height * vw / im.width)
    ox, oy = (tw - vw) // 2, (th - vh) // 2
    fg = fg.crop((ox, oy, ox + vw, oy + vh))
    x, y = (W - vw) // 2, int(H * 0.40 - vh / 2)
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rectangle([x + 10, y + 24, x + vw + 10, y + vh + 24], fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    out = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), out, sh)
    out.paste(fg, (x, y))
    d = ImageDraw.Draw(out)
    d.rectangle([x - 1, y - 1, x + vw, y + vh], outline=GOLD_L, width=2)
    return out

# ---------- timeline ----------
# tipo: img (cover), fit, vid, ba
SHOTS = [
    dict(t=0.0, d=1.7, k="img", n="c09_demolicion_operario", kb=dict(z0=1.0, z1=1.14, fy0=0.45, fy1=0.42)),
    dict(t=1.7, d=1.7, k="img", n="c08_bano_demolido", kb=dict(z0=1.12, z1=1.02), fade=0.3),
    dict(t=3.4, d=1.6, k="img", n="c01_techo_led_redondo", kb=dict(z0=1.02, z1=1.12, fy0=0.4, fy1=0.36), fade=0.35),
    dict(t=5.0, d=1.6, k="vid", n="v_techo_redondo", kb=dict(z0=1.0, z1=1.06), fade=0.25),
    dict(t=6.6, d=1.7, k="img", n="c02_techo_led_recto", kb=dict(z0=1.1, z1=1.02, fy0=0.38, fy1=0.4), fade=0.25),
    dict(t=8.3, d=4.4, k="ba", fade=0.35),
    dict(t=12.7, d=1.25, k="img", n="c07_cocina_salon", kb=dict(z0=1.02, z1=1.1, fx0=0.42, fx1=0.46), fade=0.35, tag=True),
    dict(t=13.95, d=1.25, k="img", n="c06_cocina_isla", kb=dict(z0=1.1, z1=1.02, fx0=0.4, fx1=0.45), fade=0.25, tag=True),
    dict(t=15.2, d=1.25, k="img", n="05_ducha_oro", kb=dict(z0=1.04, z1=1.14), fade=0.25),
    dict(t=16.45, d=1.25, k="fit", n="c03_bano_banera", fade=0.25, tag=True),
    dict(t=17.7, d=1.25, k="img", n="c05_cocina_exterior", kb=dict(z0=1.02, z1=1.1, fx0=0.5, fx1=0.55), fade=0.25),
    dict(t=18.95, d=1.25, k="img", n="01_terraza_noche", kb=dict(z0=1.1, z1=1.02, fx0=0.42, fx1=0.4), fade=0.25),
    dict(t=20.2, d=1.2, k="img", n="15_terraza", kb=dict(z0=1.04, z1=1.12), fade=0.3),
    dict(t=21.4, d=1.2, k="img", n="17_salon_cocina", kb=dict(z0=1.1, z1=1.03), fade=0.25),
    dict(t=22.6, d=1.2, k="img", n="16_jardin", kb=dict(z0=1.03, z1=1.1), fade=0.25),
    dict(t=23.8, d=1.3, k="img", n="18_terraza_atardecer", kb=dict(z0=1.08, z1=1.02), fade=0.25),
]
END = 25.1
TOTAL = 30.0
BA_T = 8.3

def before_after(lt):
    p = clamp(lt / 4.4)
    a = cover(R.load("03_bano_antes"), p, 1.04, 1.12, 0.5, 0.5, 0.5, 0.48)
    b = cover(R.load("04_bano_despues"), p, 1.04, 1.12, 0.5, 0.5, 0.5, 0.48)
    xcut = int(W * ease_io((lt - 1.3) / 1.3))
    f = a.copy()
    if xcut > 0:
        f.paste(b.crop((0, 0, xcut, H)), (0, 0))
    return f, xcut

def shot_img(s, t):
    lt = t - s["t"]
    p = clamp(lt / s["d"])
    k = s["k"]
    if k == "img":
        return cover(R.load(s["n"]), p, **s["kb"])
    if k == "fit":
        return fit(s["n"], p)
    if k == "vid":
        fr = clip_frames(s["n"])
        i = min(len(fr) - 1, int(lt * FPS))
        return cover(fr[max(0, i)], p, **s["kb"])
    if k == "ba":
        return before_after(min(lt, s["d"] - 0.001))[0]

def background(t):
    idx = 0
    for i, s in enumerate(SHOTS):
        if t >= s["t"]:
            idx = i
    s = SHOTS[idx]
    f = shot_img(s, t)
    fade = s.get("fade", 0)
    if fade and idx > 0 and t < s["t"] + fade:
        prev = SHOTS[idx - 1]
        pf = shot_img(prev, min(t, prev["t"] + prev["d"] - 0.001))
        f = Image.blend(pf, f, ease_io((t - s["t"]) / fade))
    return f

def cur_shot(t):
    idx = 0
    for i, s in enumerate(SHOTS):
        if t >= s["t"]:
            idx = i
    return SHOTS[idx]

CAT = [(12.7, 15.2, "Cocinas"), (15.2, 17.7, "Baños"), (17.7, 20.2, "Exteriores")]
STATS = [
    (20.2, "2010", "REFORMANDO DESDE", None),
    (21.4, "4,7", "VALORACIÓN EN GOOGLE", "star"),
    (22.6, "2 años", "GARANTÍA DE OBRA POR ESCRITO", None),
    (23.8, "100%", "EQUIPO PROPIO · PRECIO CERRADO", None),
]

def overlay(t, frame):
    cx = W / 2
    if t < 3.4:
        frame = Image.blend(frame, NAVY_IMG, 0.18)
    if t < 8.3 or 12.7 <= t < 20.2:
        frame = Image.composite(NAVY_IMG, frame, GRAD_B)
        frame = Image.composite(NAVY_IMG, frame, GRAD_B) if t < 8.3 else frame
    if 8.3 <= t < 12.7:
        frame = Image.composite(NAVY_IMG, frame, GRAD_T)
        frame = Image.composite(NAVY_IMG, frame, GRAD_B)
    if 20.2 <= t < END:
        frame = Image.blend(frame, NAVY_IMG, ease_out((t - 20.2) / 0.4) * 0.55)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Gancho
    a, dy = reveal(t, 0.25, 3.35, fade=0.4)
    if a:
        draw_text(layer, "COSTA DEL SOL · LUXURY RENOVATIONS", font(SANS_M, 26), cx, 1335 + dy, GOLD_L, a, track=6)
        gold_line(layer, cx, 1385 + dy, 90 * ease_out((t - 0.4) / 0.7), a)
        draw_text(layer, "Cada gran reforma", font(SERIF_I, 92), cx, 1480 + dy, CREAM, a)
    a, dy = reveal(t, 1.0, 3.35, fade=0.4)
    if a:
        draw_text(layer, "empieza así", font(SERIF_I, 92), cx, 1580 + dy, CREAM, a)
    # En obra
    a, dy = reveal(t, 3.55, 8.3, fade=0.4)
    if a:
        draw_text(layer, "Obra con oficio", font(SERIF, 100), cx, 1500 + dy, CREAM, a)
        draw_text(layer, "EQUIPO 100% PROPIO · SIN SUBCONTRATAS", font(SANS_M, 27), cx, 1600 + dy, GOLD_L, a, track=5)
    a, dy = reveal(t, 5.2, 8.3, fade=0.4)
    if a:
        draw_text(layer, "Iluminación · Pladur · Instalaciones", font(SANS_L, 30), cx, 1665 + dy, CREAM, a * 0.9, track=2)

    # Antes / después
    if 8.3 <= t < 12.7:
        lt = t - BA_T
        _, xcut = before_after(lt)
        if 0 < xcut < W:
            d = ImageDraw.Draw(layer)
            d.rectangle([xcut - 2, 0, xcut + 2, H], fill=GOLD_L + (255,))
            d.ellipse([xcut - 34, H / 2 - 34, xcut + 34, H / 2 + 34], fill=GOLD_L + (255,))
            d.polygon([(xcut - 18, H / 2), (xcut - 6, H / 2 - 11), (xcut - 6, H / 2 + 11)], fill=NAVY + (255,))
            d.polygon([(xcut + 18, H / 2), (xcut + 6, H / 2 - 11), (xcut + 6, H / 2 + 11)], fill=NAVY + (255,))
        a1 = reveal(t, BA_T + 0.15, BA_T + 2.2)[0]
        a2 = reveal(t, BA_T + 2.2, BA_T + 4.6)[0]
        draw_text(layer, "ANTES", font(SANS_B, 40), cx, 210, CREAM, a1, track=14)
        draw_text(layer, "DESPUÉS", font(SANS_B, 40), cx, 210, GOLD_L, a2, track=14)
        gold_line(layer, cx, 260, 70, max(a1, a2))
        a, dy = reveal(t, BA_T + 2.7, BA_T + 4.7)
        if a:
            draw_text(layer, "Del proyecto a la entrega", font(SERIF_I, 70), cx, 1640 + dy, CREAM, a)

    # Categorías
    for t0, t1, label in CAT:
        a, dy = reveal(t, t0 + 0.15, t1 + 0.1, fade=0.35)
        if a:
            draw_text(layer, label, font(SERIF, 104), cx, 1580 + dy, CREAM, a)
            gold_line(layer, cx, 1665 + dy, 80 * ease_out((t - t0 - 0.2) / 0.5), a)
    a, _ = reveal(t, 12.85, 20.25, fade=0.4)
    if a:
        draw_text(layer, "MATERIALES PREMIUM · ACABADOS DE AUTOR", font(SANS_M, 24), cx, 1730, GOLD_L, a, track=5)

    # etiqueta honesta en imágenes de diseño
    s = cur_shot(t)
    if s.get("tag") and t < END:
        ta = clamp((t - s["t"]) / 0.25) * clamp((s["t"] + s["d"] - t) / 0.2)
        draw_text(layer, "Imagen ilustrativa", font(SANS_L, 20), W - 140, 1860, CREAM, ta * 0.75, track=1, shadow=True)

    # Datos
    for t0, big, small, extra in STATS:
        a, dy = reveal(t, t0 + 0.1, t0 + 1.25, fade=0.3)
        if not a: continue
        f = font(SERIF_B, 210)
        if extra == "star":
            bw = text_w(big, f)
            draw_text(layer, big, f, cx - 55, 900 + dy, CREAM, a)
            star(layer, cx + bw / 2 + 20, 900 + dy, 58, GOLD_L, a)
        else:
            draw_text(layer, big, f, cx, 900 + dy, CREAM, a)
        gold_line(layer, cx, 1050 + dy, 120 * ease_out((t - t0 - 0.2) / 0.4), a)
        draw_text(layer, small, font(SANS_M, 34), cx, 1120 + dy, GOLD_L, a, track=7)

    frame = frame.convert("RGBA")
    frame.alpha_composite(layer)
    return frame.convert("RGB")

def render_frame(t):
    R.END, R.TOTAL = END, TOTAL      # la tarjeta final de render.py usa estos tiempos
    if t >= END:
        under = overlay(t, finish(background(t))) if t < END + 0.7 else ENDBG
        return R.endcard(t, under)
    return overlay(t, finish(background(t)))

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "out", "anuncio_v2_9x16.mp4")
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
        if i % 90 == 0: print(f"{i}/{n}", flush=True)
    p.stdin.close(); p.wait()
    print("OK", out)

if __name__ == "__main__":
    main()
