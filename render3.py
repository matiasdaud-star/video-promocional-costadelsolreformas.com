#!/usr/bin/env python3
"""Anuncio v3: villa en Los Pinos de Nagüeles (Marbella). Techo de pladur aislado + ventanas nuevas.
Mismo sistema visual que v1/v2 (render.py)."""
import os, sys, glob, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import render as R
from render import (W, H, FPS, CREAM, GOLD, GOLD_L, NAVY, clamp, ease_out, ease_io, font, draw_text,
                    reveal, gold_line, star, text_w, finish, NAVY_IMG, GRAD_B, GRAD_T, ENDBG,
                    SERIF, SERIF_I, SERIF_B, SANS, SANS_L, SANS_M, SANS_B)
from render2 import cover
import story_safe
story_safe.apply(globals(), bottom=(1480, 200))

ROOT = R.ROOT
CLIPS = os.path.join(ROOT, "clips")

LANG = os.environ.get("AD_LANG", "es")
TEXTS = {"es": {'loc_top': 'MARBELLA', 'loc_name': 'Los Pinos de Nagüeles', 'hook_k': 'UN ÁTICO EN LA COSTA DEL SOL', 'hook1': 'donde el calor', 'hook2': 'no daba tregua', 'ceil': 'Nuevo techo de pladur', 'ceil_k': 'CÁMARA DE AIRE · LANA DE ROCA', 'ceil_s': 'Aislamiento térmico bajo cubierta', 'before': 'ANTES', 'after': 'DESPUÉS', 'win1': 'Todas las ventanas', 'win2': 'y puertas, nuevas', 'win_k': 'ROTURA DE PUENTE TÉRMICO · DOBLE ACRISTALAMIENTO', 'team1': 'Aislamiento térmico', 'team2': 'y acústico', 'team_k': 'EQUIPO 100% PROPIO · SIN SUBCONTRATAS', 'res1': 'Menos calor.', 'res2': 'Menos ruido.', 'res_k': 'CONFORT TODO EL AÑO', 'st1': 'REFORMANDO DESDE', 'st2_big': '4,7', 'st2': 'VALORACIÓN EN GOOGLE'},
         "en": {'loc_top': 'MARBELLA', 'loc_name': 'Los Pinos de Nagüeles', 'hook_k': 'A TOP-FLOOR HOME ON THE COSTA DEL SOL', 'hook1': 'where the heat', 'hook2': 'never let up', 'ceil': 'New plasterboard ceiling', 'ceil_k': 'AIR CAVITY · ROCK WOOL', 'ceil_s': 'Thermal insulation under the roof', 'before': 'BEFORE', 'after': 'AFTER', 'win1': 'Every window', 'win2': 'and door, replaced', 'win_k': 'THERMAL BREAK FRAMES · DOUBLE GLAZING', 'team1': 'Keeps out heat', 'team2': 'and noise', 'team_k': '100% IN-HOUSE TEAM · NO SUBCONTRACTORS', 'res1': 'Less heat.', 'res2': 'Less noise.', 'res_k': 'COMFORT ALL YEAR ROUND', 'st1': 'RENOVATING SINCE', 'st2_big': '4.7', 'st2': 'GOOGLE RATING'}}
T = TEXTS[LANG]
NUMFEAT = ["lnum"] if LANG == "en" else None
MAP_CLIP = "n_mapa" if LANG == "es" else "n_mapa_" + LANG
if LANG == "en":
    R.ENDTXT.update(title="Free quote", sub="RESPONSE WITHIN 24 HOURS · NO COMMITMENT",
                    phone="+34 612 286 273", phone_size=52,
                    trust="2-year guarantee  ·  In-house team  ·  Fixed price")

def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.07)
    im = ImageEnhance.Color(im).enhance(0.96)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * 1.03 + 2)))
    b = b.point(lambda v: int(v * 0.965))
    return Image.merge("RGB", (r, g, b))

_files = {}
def clip_files(name):
    if name not in _files:
        _files[name] = sorted(glob.glob(os.path.join(CLIPS, name, "*.jpg")) +
                              glob.glob(os.path.join(CLIPS, name, "*.png")))
    return _files[name]

@lru_cache(maxsize=24)
def clip_frame(name, i, raw):
    im = Image.open(clip_files(name)[i]).convert("RGB")
    if raw: return im
    im = grade(im)
    return im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=55, threshold=2))

# ---------- timeline ----------
# k: raw (mapa sin tratar), img (foto), vid (clip), ba (antes/después)
SHOTS = [
    dict(t=0.0,  d=4.6, k="raw", n=MAP_CLIP),
    dict(t=4.6,  d=1.8, k="vid", n="n_terraza", o=20, kb=dict(z0=1.08, z1=1.0), fade=0.6),
    # gancho: el calor
    dict(t=6.4,  d=1.7, k="img", n="n07_techo_atardecer", kb=dict(z0=1.0, z1=1.1, fx0=0.6, fx1=0.72, fy0=0.55, fy1=0.62), fade=0.35),
    dict(t=8.1,  d=1.4, k="vid", n="n_atardecer", kb=dict(z0=1.04, z1=1.1), fade=0.3),
    # techo
    dict(t=9.5,  d=1.3, k="img", n="n06_techo_lana", kb=dict(z0=1.1, z1=1.02, fy0=0.4, fy1=0.45), fade=0.3),
    dict(t=10.8, d=1.5, k="vid", n="n_estructura", o=8, kb=dict(z0=1.0, z1=1.06), fade=0.25),
    dict(t=12.3, d=1.0, k="img", n="n09_pladur_andamio", kb=dict(z0=1.0, z1=1.08, fx0=0.5, fx1=0.56), fade=0.25),
    dict(t=13.3, d=0.9, k="img", n="n10_pladur_juntas", kb=dict(z0=1.08, z1=1.0, fx0=0.45, fx1=0.5), fade=0.25),
    # ventanas
    dict(t=14.2, d=4.3, k="ba", fade=0.35),
    dict(t=18.5, d=2.0, k="vid", n="n_puerta", kb=dict(z0=1.02, z1=1.08, fy0=0.5, fy1=0.46), fade=0.3),
    # resultado
    dict(t=20.5, d=1.6, k="vid", n="n_recorrido", o=20, kb=dict(z0=1.0, z1=1.05), fade=0.35),
    dict(t=22.1, d=1.1, k="img", n="n11_terminado", kb=dict(z0=1.02, z1=1.1, fy0=0.55, fy1=0.5), fade=0.3),
    # datos
    dict(t=23.2, d=1.2, k="vid", n="n_terraza", o=70, kb=dict(z0=1.04, z1=1.1), fade=0.3),
    dict(t=24.4, d=1.2, k="vid", n="n_ventanas", o=60, kb=dict(z0=1.1, z1=1.03), fade=0.25),
]
END = 25.6
TOTAL = 30.0
BA_T, BA_D = 14.2, 4.3

BA_AFTER = ("n_ventanas", 28)

def before_after(lt):
    p = clamp(lt / BA_D)
    a = cover(R.load("n03_ventana_vieja"), p, 1.04, 1.12, 0.5, 0.48, 0.5, 0.46)
    b = cover(clip_frame(BA_AFTER[0], BA_AFTER[1], False), p, 1.04, 1.12, 0.5, 0.48, 0.5, 0.46)
    xcut = int(W * ease_io((lt - 1.2) / 1.3))
    f = a.copy()
    if xcut > 0:
        f.paste(b.crop((0, 0, xcut, H)), (0, 0))
    return f, xcut

def shot_img(s, t):
    lt = t - s["t"]
    p = clamp(lt / s["d"])
    k = s["k"]
    if k == "raw":
        fr = clip_files(s["n"])
        return clip_frame(s["n"], min(len(fr) - 1, max(0, int(lt * FPS))), True)
    if k == "img":
        return cover(R.load(s["n"]), p, **s["kb"])
    if k == "vid":
        fr = clip_files(s["n"])
        i = min(len(fr) - 1, max(0, s.get("o", 0) + int(lt * FPS)))
        return cover(clip_frame(s["n"], i, False), p, **s["kb"])
    if k == "ba":
        return before_after(min(lt, s["d"] - 0.001))[0]

def cur_idx(t):
    idx = 0
    for i, s in enumerate(SHOTS):
        if t >= s["t"]: idx = i
    return idx

def background(t):
    idx = cur_idx(t)
    s = SHOTS[idx]
    f = shot_img(s, t)
    fade = s.get("fade", 0)
    if fade and idx > 0 and t < s["t"] + fade:
        prev = SHOTS[idx - 1]
        pf = shot_img(prev, min(t, prev["t"] + prev["d"] - 0.001))
        f = Image.blend(pf, f, ease_io((t - s["t"]) / fade))
    return f

STATS = [
    (23.2, "2010", T["st1"], None),
    (24.4, T["st2_big"], T["st2"], "star"),
]

def overlay(t, frame):
    cx = W / 2
    if 9.5 <= t < 23.2:
        frame = Image.composite(NAVY_IMG, frame, GRAD_B)
        frame = Image.composite(NAVY_IMG, frame, GRAD_B)
    if 6.4 <= t < 9.5:
        frame = Image.composite(NAVY_IMG, frame, GRAD_T)
        frame = Image.composite(NAVY_IMG, frame, GRAD_T)
    if 3.2 <= t < 6.4:                     # título arriba sobre mapa / terraza
        frame = Image.composite(NAVY_IMG, frame, GRAD_T)
    if 14.2 <= t < 18.5:
        frame = Image.composite(NAVY_IMG, frame, GRAD_T)
        frame = Image.composite(NAVY_IMG, frame, GRAD_B)
    if 23.2 <= t < END:
        frame = Image.blend(frame, NAVY_IMG, ease_out((t - 23.2) / 0.4) * 0.58)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Localización
    a, dy = reveal(t, 3.35, 6.3, fade=0.45)
    if a:
        draw_text(layer, T["loc_top"], font(SANS_M, 30), cx, 250 + dy, GOLD_L, a, track=12)
        gold_line(layer, cx, 300 + dy, 90 * ease_out((t - 3.5) / 0.6), a)
        draw_text(layer, T["loc_name"], font(SERIF_I, 84), cx, 385 + dy, CREAM, a)

    # Gancho
    a, dy = reveal(t, 6.6, 9.45, fade=0.4)
    if a:
        draw_text(layer, T["hook_k"], font(SANS_M, 26), cx, 250 + dy, GOLD_L, a, track=6)
        gold_line(layer, cx, 298 + dy, 90 * ease_out((t - 6.75) / 0.6), a)
        draw_text(layer, T["hook1"], font(SERIF_I, 96), cx, 395 + dy, CREAM, a)
    a, dy = reveal(t, 7.2, 9.45, fade=0.4)
    if a:
        draw_text(layer, T["hook2"], font(SERIF_I, 96), cx, 500 + dy, CREAM, a)

    # Techo
    a, dy = reveal(t, 9.7, 14.15, fade=0.4)
    if a:
        draw_text(layer, T["ceil"], font(SERIF, 92), cx, 1520 + dy, CREAM, a)
        draw_text(layer, T["ceil_k"], font(SANS_M, 28), cx, 1615 + dy, GOLD_L, a, track=5)
    a, dy = reveal(t, 11.0, 14.15, fade=0.4)
    if a:
        draw_text(layer, T["ceil_s"], font(SANS_L, 30), cx, 1680 + dy, CREAM, a * 0.9, track=2)

    # Ventanas: antes / después
    if BA_T <= t < BA_T + BA_D:
        lt = t - BA_T
        _, xcut = before_after(lt)
        if 0 < xcut < W:
            d = ImageDraw.Draw(layer)
            d.rectangle([xcut - 2, 0, xcut + 2, H], fill=GOLD_L + (255,))
            d.ellipse([xcut - 34, H / 2 - 34, xcut + 34, H / 2 + 34], fill=GOLD_L + (255,))
            d.polygon([(xcut - 18, H / 2), (xcut - 6, H / 2 - 11), (xcut - 6, H / 2 + 11)], fill=NAVY + (255,))
            d.polygon([(xcut + 18, H / 2), (xcut + 6, H / 2 - 11), (xcut + 6, H / 2 + 11)], fill=NAVY + (255,))
        a1 = reveal(t, BA_T + 0.15, BA_T + 2.1)[0]
        a2 = reveal(t, BA_T + 2.1, BA_T + BA_D + 0.2)[0]
        draw_text(layer, T["before"], font(SANS_B, 40), cx, 210, CREAM, a1, track=14)
        draw_text(layer, T["after"], font(SANS_B, 40), cx, 210, GOLD_L, a2, track=14)
        gold_line(layer, cx, 260, 70, max(a1, a2))
        a, dy = reveal(t, BA_T + 2.4, BA_T + BA_D + 0.2)
        if a:
            draw_text(layer, T["win1"], font(SERIF, 84), cx, 1500 + dy, CREAM, a)
            draw_text(layer, T["win2"], font(SERIF, 84), cx, 1590 + dy, CREAM, a)
            draw_text(layer, T["win_k"], font(SANS_M, 23), cx, 1680 + dy, GOLD_L, a, track=3)

    # Equipo
    a, dy = reveal(t, 18.7, 20.45, fade=0.35)
    if a:
        draw_text(layer, T["team1"], font(SERIF_I, 80), cx, 1500 + dy, CREAM, a)
        draw_text(layer, T["team2"], font(SERIF_I, 80), cx, 1590 + dy, CREAM, a)
        draw_text(layer, T["team_k"], font(SANS_M, 26), cx, 1680 + dy, GOLD_L, a, track=5)

    # Resultado
    a, dy = reveal(t, 20.7, 23.15, fade=0.4)
    if a:
        draw_text(layer, T["res1"], font(SERIF, 100), cx, 1500 + dy, CREAM, a)
    a, dy = reveal(t, 21.2, 23.15, fade=0.4)
    if a:
        draw_text(layer, T["res2"], font(SERIF, 100), cx, 1605 + dy, CREAM, a)
        gold_line(layer, cx, 1690 + dy, 80 * ease_out((t - 21.4) / 0.5), a)
        draw_text(layer, T["res_k"], font(SANS_M, 27), cx, 1745 + dy, GOLD_L, a, track=7)

    # Datos
    for t0, big, small, extra in STATS:
        a, dy = reveal(t, t0 + 0.1, t0 + 1.25, fade=0.3)
        if not a: continue
        f = font(SERIF_B, 210)
        if extra == "star":
            bw = text_w(big, f, 0, NUMFEAT)
            draw_text(layer, big, f, cx - 55, 900 + dy, CREAM, a, feat=NUMFEAT)
            star(layer, cx + bw / 2 + 20, 900 + dy, 58, GOLD_L, a)
        else:
            draw_text(layer, big, f, cx, 900 + dy, CREAM, a, feat=NUMFEAT)
        gold_line(layer, cx, 1050 + dy, 120 * ease_out((t - t0 - 0.2) / 0.4), a)
        draw_text(layer, small, font(SANS_M, 34), cx, 1120 + dy, GOLD_L, a, track=7)

    frame = frame.convert("RGBA")
    frame.alpha_composite(layer)
    return frame.convert("RGB")

COVER_T = 8.0          # fotograma real que hace de portada (miniatura) en el primer frame
COVER_FADE = 0.4
_cover = None
def cover_frame():
    global _cover
    if _cover is None:
        _cover = render_frame(COVER_T, False)
    return _cover

def render_frame(t, with_cover=True):
    R.END, R.TOTAL = END, TOTAL
    if with_cover and t < COVER_FADE:
        return Image.blend(cover_frame(), render_frame(t, False), ease_io(t / COVER_FADE))
    if t >= END:
        under = overlay(t, finish(background(t))) if t < END + 0.7 else ENDBG
        return R.endcard(t, under)
    return overlay(t, finish(background(t)))

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "out", "anuncio_v3_nagueles_9x16%s.mp4" % ("" if LANG == "es" else "_" + LANG))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        for ts in map(float, sys.argv[3].split(",")):
            render_frame(ts).save(os.path.join(os.path.dirname(out), f"v3{LANG}_{ts:05.2f}.jpg"), quality=90)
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
