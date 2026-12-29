#!/usr/bin/env python3
"""Mezcla de audio de una obra (voz en off de Eduardo + música + whooshes) y mux con cada formato.

Uso: python3 mix_obra.py OBRA CORTE LANG [formatos]   Tiempos en obras/<obra>/tiempos.py.
Música: audio/musica_v3_vidiq.mp3 (126 BPM, 30 s); para cortes más largos se empalma por compases."""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tv"))
from mix_tv import load, fade, place, db, whoosh, env_from, SR

PROJ, CUT, LANG = sys.argv[1], sys.argv[2], sys.argv[3]
FMTS = sys.argv[4].split(",") if len(sys.argv) > 4 else ["9x16", "4x5", "1x1", "16x9"]
MUSIC = os.path.join(ROOT, "audio", "musica_v3_vidiq.mp3")
BAR = 4 * 60 / 126.05
ns = {}; exec(open(os.path.join(HERE, PROJ, "tiempos.py"), encoding="utf-8").read(), ns)
TM = ns["TIEMPOS"][CUT]

def xfade_concat(parts, xf=0.25):
    out = parts[0]
    n = int(xf * SR); w = np.linspace(0, 1, n)[:, None]
    for p in parts[1:]:
        out = np.concatenate([out[:-n], out[-n:] * np.cos(w * np.pi / 2) + p[:n] * np.sin(w * np.pi / 2), p[n:]])
    return out

def main():
    TOTAL, VO_AT, cuts = TM["TOTAL"], TM.get("VO_AT_" + LANG, TM["VO_AT"]), TM["CUTS"]
    if TOTAL > 30.0:            # alarga la música repitiendo compases del medio
        A_END = 20.0; B0 = A_END - 4 * BAR
        parts = [load(MUSIC, 0, A_END + 0.25)]
        need = TOTAL - 30.0
        while need > 0:
            seg = min(4 * BAR, need + 0.5)
            parts.append(load(MUSIC, B0 - 0.25, 4 * BAR + 0.5)); need -= 4 * BAR
        parts.append(load(MUSIC, A_END - 0.25))
        music = xfade_concat(parts)
        mg = db(-3)
    else:
        music = load(MUSIC, 0, TOTAL); mg = db(-1)
    music = fade(music[:int(TOTAL * SR)], 0.05, 2.0)
    bus = np.zeros((int(TOTAL * SR), 2), np.float32)
    segs = []
    for i, t in enumerate(VO_AT):
        v = load(os.path.join(HERE, PROJ, f"vo_{LANG}", f"l{i + 1}.mp3"), af="highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=7")
        place(bus, v, t, 1.0)
        segs.append((t, t + len(v) / SR, db(-11)))
    duck = env_from(segs, TOTAL, None)
    n = min(len(music), len(bus))
    bus[:n] += music[:n] * duck[:n] * mg
    for k, t in enumerate(cuts):
        place(bus, whoosh(0.9, k), max(0, t - 0.45), db(-28))
    if np.max(np.abs(bus)) > 0.9: bus = np.tanh(bus * 1.1) / np.tanh(1.1)
    ad = os.path.join(HERE, PROJ, "audio"); os.makedirs(ad, exist_ok=True)
    wav = os.path.join(ad, f"mix_{CUT}_{LANG}.wav"); raw = wav + ".raw.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw],
                   input=bus.astype(np.float32).tobytes(), check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af", ln, "-ar", str(SR), wav], check=True)
    os.remove(raw)
    for fmt in FMTS:
        vid = os.path.join(HERE, PROJ, "out", f"{PROJ}_{CUT}_{fmt}_{LANG}_video.mp4")
        if not os.path.exists(vid): print("falta", vid); continue
        out = os.path.join(HERE, PROJ, "out", f"{PROJ}_{'reel30_' if CUT == 'reel' else ''}{fmt}_{LANG}.mp4")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
        print("OK", out)

if __name__ == "__main__":
    main()
