#!/usr/bin/env python3
"""Mezcla de audio para el vídeo de la pared de TV (main/short, es/en) y mux con el vídeo."""
import os, sys, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SR = 48000
LANG = os.environ.get("AD_LANG", "es")
CUT = os.environ.get("AD_CUT", "main")
UP = "/root/.claude/uploads/ef4f3eb4-a3b0-5ea8-8808-42d8f4101ba0"

def load(path, ss=None, t=None, af=None):
    cmd = ["ffmpeg", "-loglevel", "error"]
    if ss is not None: cmd += ["-ss", str(ss)]
    if t is not None: cmd += ["-t", str(t)]
    cmd += ["-i", path]
    if af: cmd += ["-af", af]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return a.reshape(-1, 2).copy()

def fade(a, fi=0.0, fo=0.0):
    n = len(a)
    if fi > 0:
        k = min(n, int(fi * SR)); a[:k] *= np.linspace(0, 1, k)[:, None]
    if fo > 0:
        k = min(n, int(fo * SR)); a[n - k:] *= np.linspace(1, 0, k)[:, None]
    return a

def place(bus, a, t, g=1.0):
    i = int(t * SR); j = min(len(bus), i + len(a))
    bus[i:j] += a[:j - i] * g

def db(x): return 10 ** (x / 20)

def whoosh(dur=0.9, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    x = rng.standard_normal(n)
    # paso bajo móvil: cortes más altos en el centro (sweep)
    out = np.zeros(n)
    t = np.linspace(0, 1, n)
    env = np.where(t < 0.45, (t / 0.45) ** 2, ((1 - t) / 0.55) ** 1.6)
    lo = np.convolve(x, np.ones(40) / 40, "same")
    mid = np.convolve(x, np.ones(8) / 8, "same")
    mixk = np.sin(np.pi * t) ** 2
    out = (lo * (1 - mixk) + mid * mixk) * env
    out /= np.max(np.abs(out)) + 1e-9
    pan = t
    return np.stack([out * np.cos(pan * np.pi / 2), out * np.sin(pan * np.pi / 2)], 1).astype(np.float32)

def env_from(segs, total, depth, att=0.12, rel=0.5):
    """Ganancia de ducking (1 = sin ducking) a partir de tramos (t0, t1)."""
    fr = 100
    g = np.ones(int(total * fr) + 1)
    for t0, t1, dpt in segs:
        g[int(t0 * fr):int(t1 * fr)] = np.minimum(g[int(t0 * fr):int(t1 * fr)], dpt)
    # suavizado asimétrico
    out = g.copy()
    a_up, a_dn = 1 / (rel * fr), 1 / (att * fr)
    for i in range(1, len(out)):
        d = g[i] - out[i - 1]
        out[i] = out[i - 1] + (min(d, a_up) if d > 0 else max(d, -a_dn))
    # adelantar el ducking para que baje antes de la voz
    sh = int(att * fr)
    out = np.concatenate([out[sh:], np.full(sh, out[-1])])
    xs = np.arange(int(total * SR)) / SR
    return np.interp(xs, np.arange(len(out)) / fr, out).astype(np.float32)[:, None]

def main():
    music_src = os.path.join(HERE, "audio", "musica_tv.mp3")
    if CUT == "main":
        TOTAL = 87.5
        SPL, SHIFT = 60.0, 3 * 60 / 92 * 4    # empalme: repite 3 compases (92 BPM)
        a = load(music_src, 0, SPL + 0.4)
        b = load(music_src, SPL - SHIFT)
        xf = int(0.4 * SR)
        w = np.linspace(0, 1, xf)[:, None]
        music = np.concatenate([a[:-xf], a[-xf:] * np.cos(w * np.pi / 2) + b[:xf] * np.sin(w * np.pi / 2), b[xf:]])
        music = fade(music[:int(TOTAL * SR)], 0.05, 2.0)
        VO_AT = [25.8, 31.5, 39.5, 50.2, 62.5, 71.1, 81.4]
        vo_len = {"es": [4.99, 6.43, 9.40, 7.31, 3.40, 6.43, 4.44], "en": [5.25, 7.39, 9.48, 8.12, 3.00, 6.61, 3.87]}[LANG]
        bus = np.zeros((int(TOTAL * SR), 2), np.float32)
        segs = []
        for i, t in enumerate(VO_AT):
            v = load(os.path.join(HERE, f"vo_{LANG}", f"l{i + 1}.mp3"), af="highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=7")
            place(bus, v, t, 1.0)
            segs.append((t, t + len(v) / SR, db(-11)))
        pres_f = "presenter_en.wav" if LANG == "en" else "presenter.wav"
        pres = fade(load(os.path.join(HERE, "audio", pres_f), 0, 14.4), 0.03, 0.5)
        place(bus, pres, 11.1, 1.0); segs.append((11.1, 25.5, db(-17)))
        tele = fade(load(os.path.join(HERE, "audio", "tele.wav"), 1.0, 3.2), 0.2, 0.4)
        if LANG == "en":   # versión inglesa: sin voces en español
            place(bus, tele, 59.1, db(-16)); segs.append((59.1, 62.3, db(-4)))
            v8 = load(os.path.join(HERE, "vo_en", "l8.mp3"), af="highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=7")
            place(bus, v8, 66.5, 1.0); segs.append((66.5, 66.5 + len(v8) / SR, db(-11)))
        else:
            place(bus, tele, 59.1, db(-1)); segs.append((59.1, 62.3, db(-12)))
            paco = fade(load(os.path.join(HERE, "audio", "paco.wav"), 5.5, 4.4), 0.15, 0.4)
            place(bus, paco, 66.1, 1.0); segs.append((66.1, 70.5, db(-15)))
        WH = [1.2, 2.75, 7.35, 10.85, 25.25, 30.85, 39.05, 49.65, 71.1, 80.45]
        mg = db(-2.5)
    elif CUT == "c60":
        TOTAL = 60.0
        music = fade(load(music_src, 0, TOTAL), 0.05, 2.2)
        VO_AT = [None, 21.4, 29.1, 37.6, 46.2, 50.4, 56.3]
        bus = np.zeros((int(TOTAL * SR), 2), np.float32)
        segs = []
        for i, t in enumerate(VO_AT):
            if t is None: continue
            v = load(os.path.join(HERE, f"vo_{LANG}", f"l{i + 1}.mp3"), af="highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=7")
            place(bus, v, t, 1.0)
            segs.append((t, t + len(v) / SR, db(-11)))
        pres_f = "presenter_en.wav" if LANG == "en" else "presenter.wav"
        pres = fade(load(os.path.join(HERE, "audio", pres_f), 0, 13.8), 0.03, 0.4)
        place(bus, pres, 7.4, 1.0); segs.append((7.4, 21.2, db(-17)))
        WH = [1.2, 2.75, 7.15, 20.95, 28.65, 37.05, 50.5, 55.65]
        mg = db(-2.5)
    else:
        TOTAL = 30.0
        music = fade(load(music_src, 45.0, TOTAL), 0.4, 1.6)
        bus = np.zeros((int(TOTAL * SR), 2), np.float32)
        segs = []
        WH = [1.1, 2.55, 4.35, 8.55, 12.75, 20.85, 25.35]
        mg = db(-1)
    duck = env_from(segs, TOTAL, None)
    n = min(len(music), len(bus))
    bus[:n] += music[:n] * duck[:n] * mg
    for k, t in enumerate(WH):
        place(bus, whoosh(0.9, k), t, db(-27))
    # limitador suave
    peak = np.max(np.abs(bus))
    bus = np.tanh(bus * 1.1) / np.tanh(1.1) if peak > 0.9 else bus
    wav = os.path.join(HERE, "audio", f"mix_{CUT}_{LANG}.wav")
    raw = wav + ".raw.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw],
                   input=bus.astype(np.float32).tobytes(), check=True)
    import json, re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af", ln, "-ar", str(SR), wav], check=True)
    os.remove(raw)
    print("measured", m["input_i"], "->", m["output_i"] if "output_i" in m else "")
    vid = os.path.join(ROOT, "out", f"tv_{CUT}_{LANG}_video.mp4")
    names = {"main": "pared_tv_completo", "short": "pared_tv_reel30", "c60": "pared_tv_60s"}
    out = os.path.join(ROOT, "out", f"{names[CUT]}_{LANG}.mp4")
    if os.path.exists(vid):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
        print("OK", out)
    else:
        print("mix only", wav)

if __name__ == "__main__":
    main()
