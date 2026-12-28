#!/usr/bin/env python3
"""Mezcla de audio de la caseta (voz en off + música + whooshes) y mux con cada formato.

Uso: python3 mix_caseta.py CORTE LANG      (CORTE: main | reel)
La música (audio/musica_v3_vidiq.mp3, 126 BPM) dura 30 s: para el corte largo se empalma por compases."""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tv"))
from mix_tv import load, fade, place, db, whoosh, env_from, SR   # mismas utilidades que la pared de TV

CUT = sys.argv[1] if len(sys.argv) > 1 else "main"
LANG = sys.argv[2] if len(sys.argv) > 2 else "es"
MUSIC = os.path.join(ROOT, "audio", "musica_v3_vidiq.mp3")
BAR = 4 * 60 / 126.05

def xfade_concat(parts, xf=0.25):
    out = parts[0]
    n = int(xf * SR); w = np.linspace(0, 1, n)[:, None]
    for p in parts[1:]:
        out = np.concatenate([out[:-n], out[-n:] * np.cos(w * np.pi / 2) + p[:n] * np.sin(w * np.pi / 2), p[n:]])
    return out

def main():
    if CUT == "main":
        TOTAL = 47.5
        VO_AT = [3.85, 11.0, 17.0, 24.8, 32.25, 37.0, 41.95]
        A_END = 20.0; B0 = A_END - 4 * BAR; B_END = 27.6; C0 = B_END - 8 * BAR
        music = xfade_concat([load(MUSIC, 0, A_END + 0.25), load(MUSIC, B0 - 0.25, B_END - B0 + 0.5),
                              load(MUSIC, C0 - 0.25)])
        music = fade(music[:int(TOTAL * SR)], 0.05, 2.2)
        cuts = [3.6, 8.2, 10.8, 12.8, 15.2, 16.8, 24.6, 27.0, 29.4, 32.0, 34.4, 36.8, 38.8, 41.6]
        mg = db(-3)
    else:
        TOTAL = 30.0
        VO_AT = []
        music = fade(load(MUSIC, 0, TOTAL), 0.05, 1.6)
        cuts = [3.2, 6.2, 9.8, 14.4, 17.8, 19.8, 24.4, 26.8]
        mg = db(-1)
    bus = np.zeros((int(TOTAL * SR), 2), np.float32)
    segs = []
    for i, t in enumerate(VO_AT):
        v = load(os.path.join(HERE, f"vo_{LANG}", f"l{i + 1}.mp3"), af="highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=7")
        place(bus, v, t, 1.0)
        segs.append((t, t + len(v) / SR, db(-11)))
    duck = env_from(segs, TOTAL, None)
    n = min(len(music), len(bus))
    bus[:n] += music[:n] * duck[:n] * mg
    for k, t in enumerate(cuts):                 # whoosh suave en cada corte
        place(bus, whoosh(0.9, k), max(0, t - 0.45), db(-28))
    peak = np.max(np.abs(bus))
    if peak > 0.9: bus = np.tanh(bus * 1.1) / np.tanh(1.1)
    os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)
    wav = os.path.join(HERE, "audio", f"mix_{CUT}_{LANG}.wav")
    raw = wav + ".raw.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw],
                   input=bus.astype(np.float32).tobytes(), check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af", ln, "-ar", str(SR), wav], check=True)
    os.remove(raw)
    names = {"main": "caseta_gym_terraza", "reel": "caseta_gym_terraza_reel30"}
    for fmt in ("9x16", "4x5", "1x1", "16x9"):
        vid = os.path.join(HERE, "out", f"caseta_{CUT}_{fmt}_{LANG}_video.mp4")
        if not os.path.exists(vid): print("falta", vid); continue
        out = os.path.join(HERE, "out", f"{names[CUT]}_{fmt}_{LANG}.mp4")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
        print("OK", out)

if __name__ == "__main__":
    main()
