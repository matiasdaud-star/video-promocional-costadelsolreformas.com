#!/usr/bin/env python3
"""Zoom de la Tierra a Los Pinos de Nagüeles (Marbella) en estilo de marca.
Datos: Natural Earth (dominio público). Genera clips/n_mapa/0001.png ..."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R
from render import FPS, GOLD, GOLD_L, CREAM, NAVY, NAVY_D, clamp, ease_io, ease_out, font, draw_text, SANS_M, SANS_L, SANS_B

ROOT = R.ROOT
W = int(os.environ.get("MAP_W", R.W)); H = int(os.environ.get("MAP_H", R.H))
LANG = os.environ.get("AD_LANG", "es")
OUT = os.environ.get("MAP_OUT") or os.path.join(ROOT, "clips", "n_mapa" if LANG == "es" else "n_mapa_" + LANG)
LBL = {"es": dict(spain="ESPAÑA", sea="Mar Mediterráneo"), "en": dict(spain="SPAIN", sea="Mediterranean Sea")}[LANG]
SS = 2                                   # supermuestreo
WW, HH = W * SS, H * SS
DUR = 4.6
EARTH_KM = 6371.0
PIN = (36.5195, -4.9285)                 # Los Pinos de Nagüeles (aprox., junto a la AP-7)
if os.environ.get("MAP_PIN"): PIN = tuple(map(float, os.environ["MAP_PIN"].split(",")))
PIN_LABEL = os.environ.get("MAP_PINLABEL", "")
LAND_C = (20, 52, 92)
SPAIN_C = (28, 66, 112)
OCEAN_C = NAVY_D

def load_polys(path, filt=None):
    gj = json.load(open(path))
    polys = []
    for f in gj["features"]:
        if filt and not filt(f["properties"]): continue
        g = f["geometry"]
        rings = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in rings:
            ring = np.radians(np.array(poly[0], dtype=np.float64))  # lon, lat
            lon, lat = ring[:, 0], ring[:, 1]
            xyz = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], 1)
            c = xyz.mean(0); c /= np.linalg.norm(c) + 1e-12
            rad = float(np.arccos(np.clip(xyz @ c, -1, 1)).max())
            polys.append((lat, lon, c, rad))
    return polys

GEO = os.path.join(ROOT, "geo")
LAND50 = load_polys(os.path.join(GEO, "ne_50m_land.geojson"))
LAND10 = load_polys(os.path.join(GEO, "ne_10m_land.geojson"))
SPAIN = load_polys(os.path.join(GEO, "ne_10m_admin_0_countries.geojson"),
                   lambda p: p.get("ADM0_A3") == "ESP")

def project(lat, lon, lat0, lon0, Rpx):
    cosc = math.sin(lat0) * np.sin(lat) + math.cos(lat0) * np.cos(lat) * np.cos(lon - lon0)
    x = Rpx * np.cos(lat) * np.sin(lon - lon0)
    y = Rpx * (math.cos(lat0) * np.sin(lat) - math.sin(lat0) * np.cos(lat) * np.cos(lon - lon0))
    back = cosc < 0
    if back.any():                       # lado oculto: al horizonte
        n = np.hypot(x[back], y[back]) + 1e-9
        x[back] *= Rpx / n; y[back] *= Rpx / n
    return WW / 2 + x, HH * 0.46 - y

def draw_polys(d, polys, lat0, lon0, Rpx, fill, outline=None, width=1):
    c0 = np.array([math.cos(lat0) * math.cos(lon0), math.cos(lat0) * math.sin(lon0), math.sin(lat0)])
    view = min(math.pi / 2, math.asin(min(1.0, math.hypot(WW, HH) / 2 / Rpx)) + 0.02)
    for lat, lon, c, rad in polys:
        if math.acos(max(-1, min(1, float(c @ c0)))) - rad > view: continue
        x, y = project(lat, lon, lat0, lon0, Rpx)
        if x.max() < -50 or x.min() > WW + 50 or y.max() < -50 or y.min() > HH + 50: continue
        pts = list(zip(x.tolist(), y.tolist()))
        if len(pts) < 3: continue
        d.polygon(pts, fill=fill)
        if outline: d.line(pts + [pts[0]], fill=outline, width=width)

def graticule(d, lat0, lon0, Rpx, alpha):
    if alpha <= 0: return
    col = (255, 255, 255, int(28 * alpha))
    for lo in range(-180, 180, 15):
        lat = np.radians(np.linspace(-85, 85, 120)); lon = np.full_like(lat, math.radians(lo))
        cosc = math.sin(lat0) * np.sin(lat) + math.cos(lat0) * np.cos(lat) * np.cos(lon - lon0)
        x, y = project(lat, lon, lat0, lon0, Rpx)
        seg = [(a, b) for a, b, v in zip(x, y, cosc) if v > 0]
        if len(seg) > 1: d.line(seg, fill=col, width=SS)
    for la in range(-75, 90, 15):
        lon = np.radians(np.linspace(-180, 180, 240)); lat = np.full_like(lon, math.radians(la))
        cosc = math.sin(lat0) * np.sin(lat) + math.cos(lat0) * np.cos(lat) * np.cos(lon - lon0)
        x, y = project(lat, lon, lat0, lon0, Rpx)
        pts = []
        for a, b, v in zip(x, y, cosc):
            if v > 0: pts.append((a, b))
            elif len(pts) > 1: d.line(pts, fill=col, width=SS); pts = []
            else: pts = []
        if len(pts) > 1: d.line(pts, fill=col, width=SS)

# cámara
R0 = 0.36 * min(W, H * 0.75) * SS                         # globo entero
R1 = EARTH_KM * WW / 62.0                  # ~62 km de ancho al final
C0 = (math.radians(22), math.radians(-28))
C1 = (math.radians(PIN[0]), math.radians(PIN[1]))
Z_T0, Z_T1 = 0.25, 3.55

def camera(t):
    z = ease_io((t - Z_T0) / (Z_T1 - Z_T0))
    Rpx = R0 * (R1 / R0) ** z
    m = ease_io(clamp((t - 0.05) / 1.75))
    lat0 = C0[0] + (C1[0] - C0[0]) * m
    lon0 = C0[1] + (C1[1] - C0[1]) * m
    return lat0, lon0, Rpx

CITIES = [("Estepona", 36.426, -5.146), ("Marbella", 36.510, -4.885), ("Fuengirola", 36.540, -4.625)]
if os.environ.get("MAP_CITIES") == "benalmadena":
    CITIES = [("Fuengirola", 36.540, -4.625), ("Málaga", 36.721, -4.421)]
elif os.environ.get("MAP_CITIES") == "estepona":
    CITIES = [("Marbella", 36.510, -4.885), ("Málaga", 36.721, -4.421)]

_glow = None
def frame(t):
    global _glow
    lat0, lon0, Rpx = camera(t)
    img = Image.new("RGB", (WW, HH), OCEAN_C)
    d = ImageDraw.Draw(img, "RGBA")
    km_w = EARTH_KM * WW / Rpx              # km visibles a lo ancho
    globe = Rpx < HH * 1.2
    if globe:                               # halo y disco del océano
        cx, cy = WW / 2, HH * 0.46
        halo = Image.new("L", (WW // 8, HH // 8), 0)
        hd = ImageDraw.Draw(halo)
        r8 = Rpx / 8
        hd.ellipse([cx / 8 - r8 * 1.08, cy / 8 - r8 * 1.08, cx / 8 + r8 * 1.08, cy / 8 + r8 * 1.08], fill=140)
        halo = halo.filter(ImageFilter.GaussianBlur(14)).resize((WW, HH), Image.BILINEAR)
        img = Image.composite(Image.new("RGB", (WW, HH), (60, 84, 120)), img, halo)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([cx - Rpx, cy - Rpx, cx + Rpx, cy + Rpx], fill=(10, 30, 58))
    polys = LAND50 if km_w > 2500 else LAND10
    lw = SS * (2 if km_w > 600 else 3)
    draw_polys(d, polys, lat0, lon0, Rpx, LAND_C)
    sa = clamp((6000 - km_w) / 3000) * clamp((km_w - 120) / 200)
    if sa > 0:                              # España resaltada
        col = tuple(int(LAND_C[i] + (SPAIN_C[i] - LAND_C[i]) * sa) for i in range(3))
        draw_polys(d, SPAIN, lat0, lon0, Rpx, col)
    draw_polys(d, polys, lat0, lon0, Rpx, None, outline=GOLD_L + (int(255 * 0.85),), width=lw)
    graticule(d, lat0, lon0, Rpx, clamp((4000 - km_w) / -2000 + 1) if km_w > 4000 else clamp((km_w - 800) / 3000))
    if globe:
        cx, cy = WW / 2, HH * 0.46
        d.ellipse([cx - Rpx, cy - Rpx, cx + Rpx, cy + Rpx], outline=GOLD_L + (110,), width=SS * 2)
    img = img.resize((W, H), Image.LANCZOS).convert("RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    def P(lat, lon):
        x, y = project(np.array([math.radians(lat)]), np.array([math.radians(lon)]), lat0, lon0, Rpx)
        return x[0] / SS, y[0] / SS
    # etiquetas
    ea = clamp((km_w - 900) / 400) * clamp((5200 - km_w) / 800)
    if ea > 0:
        x, y = P(39.6, -4.2)
        draw_text(layer, LBL["spain"], font(SANS_M, 30), x, y, CREAM, ea * 0.9, track=10)
    ca = clamp((900 - km_w) / 300) * clamp((km_w - 260) / 120)
    if ca > 0:
        x, y = P(36.62, -4.6)
        draw_text(layer, "COSTA DEL SOL", font(SANS_M, 28), x, y - 90, GOLD_L, ca, track=9)
        x, y = P(36.0, -4.6)
        draw_text(layer, LBL["sea"], font(R.SERIF_I, 40), x, y + 80, CREAM, ca * 0.7)
    la = clamp((260 - km_w) / 120)
    if la > 0:
        dd = ImageDraw.Draw(layer)
        for name, lat, lon in CITIES:
            if name in ("Puerto Banús", "San Pedro") and km_w > 120: continue
            x, y = P(lat, lon)
            dd.ellipse([x - 5, y - 5, x + 5, y + 5], fill=CREAM + (int(200 * la),))
            draw_text(layer, name, font(SANS_L, 26), x, y + 30, CREAM, la * 0.8, track=2)
        x, y = P(36.48, -4.80)
        draw_text(layer, LBL["sea"], font(R.SERIF_I, 38), x, y + 140, CREAM, la * 0.55)
    # pin
    pa = ease_out((t - 3.15) / 0.45)
    if pa > 0:
        x, y = P(*PIN)
        dd = ImageDraw.Draw(layer)
        for k in range(2):                  # pulsos
            q = ((t - 3.3 - k * 0.45) % 1.0)
            if t > 3.3 + k * 0.45:
                rr = 14 + 70 * q
                dd.ellipse([x - rr, y - rr, x + rr, y + rr], outline=GOLD_L + (int(200 * (1 - q) * pa),), width=3)
        drop = (1 - pa) * 60
        top = y - 74 - drop
        dd.ellipse([x - 26, top - 26, x + 26, top + 26], fill=GOLD + (int(255 * pa),))
        dd.polygon([(x - 22, top + 12), (x + 22, top + 12), (x, y - drop)], fill=GOLD + (int(255 * pa),))
        dd.ellipse([x - 10, top - 10, x + 10, top + 10], fill=NAVY_D + (int(255 * pa),))
        dd.ellipse([x - 7, y - 4, x + 7, y + 4], fill=(0, 0, 0, int(90 * pa)))
        if PIN_LABEL:
            draw_text(layer, PIN_LABEL, font(SANS_B, 34), x, top - 62, CREAM, pa, track=4)
    img.alpha_composite(layer)
    fade = ease_out(t / 0.35)
    out = img.convert("RGB")
    if fade < 1: out = Image.blend(Image.new("RGB", (W, H), NAVY_D), out, fade)
    return out

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 1:
        for ts in map(float, sys.argv[1].split(",")):
            frame(ts).save(os.path.join(ROOT, "out", f"map_{ts:04.2f}.jpg"), quality=88)
        sys.exit()
    n = int(DUR * FPS)
    for i in range(n):
        frame(i / FPS).save(os.path.join(OUT, f"{i + 1:04d}.png"))
        if i % 20 == 0: print(i, n, flush=True)
    print("OK")
