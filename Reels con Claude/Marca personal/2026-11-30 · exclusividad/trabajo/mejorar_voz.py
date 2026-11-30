"""Voz mejorada para este reel (micrófono de mano: voz apagada, con «bombo» y tomas a distinto volumen).
  python mejorar_voz.py [--eq "<cadena ffmpeg>"]  → voz-mejorada.wav (ya cortada, en la línea de tiempo del reel)
1) iguala el volumen de cada toma (RMS solo donde hay voz), 2) EQ + de-esser + compresor.
"""
import argparse, json, subprocess, numpy as np

SR = 48000
EQ_DEF = ("highpass=f=90:poles=2,"
          "equalizer=f=130:t=o:w=1.0:g=-3,equalizer=f=250:t=o:w=1.0:g=-6,"       # quita el «bombo» (efecto de proximidad)
          "equalizer=f=480:t=o:w=1.0:g=-2.5,"       # quita lo «encajonado»
          "equalizer=f=2600:t=o:w=1.4:g=10,"         # presencia: que se entienda
          "equalizer=f=5000:t=o:w=1.2:g=10,"         # claridad
          "highshelf=f=7500:g=6,"                    # aire
          "afftdn=nf=-60:nr=6,"
          "deesser=i=0.35:m=0.5:f=0.5,"
          "acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=3,"
          "alimiter=limit=0.89:attack=3:release=60")
ap = argparse.ArgumentParser()
ap.add_argument("--eq", default=EQ_DEF)
a = ap.parse_args()

src = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "audio48k.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                   capture_output=True, check=True).stdout, np.float32)
k = json.load(open("keep.json", encoding="utf-8"))


def gated_db(x):
    f = x[:len(x) // 960 * 960].reshape(-1, 960)
    r = np.sqrt((f ** 2).mean(1)); r = r[r > 10 ** (-45 / 20)]
    return 20 * np.log10(np.sqrt((r ** 2).mean()) + 1e-9)


tomas = [[src[int(s * SR):int(e * SR)] for s, e in t["tramos"]] for t in k["elegidas"]]
nivel = [gated_db(np.concatenate(t)) for t in tomas]
obj = float(np.median(nivel))
out = []
for t, n, info in zip(tomas, nivel, k["elegidas"]):
    g = 10 ** ((obj - n) / 20)
    print(f"  {info['parte']:<45} {n:6.1f} dB → {obj - n:+5.1f} dB")
    for x in t:
        x = x * g; f = int(0.012 * SR)
        x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        out.append(x)
v = np.concatenate(out).astype(np.float32)
v.tofile("_voz.f32")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "_voz.f32", "-af", a.eq + ",aformat=channel_layouts=stereo",
                "-c:a", "pcm_f32le", "voz-mejorada.wav"], check=True)
subprocess.run(["rm", "_voz.f32"])
print("ok → voz-mejorada.wav", round(len(v) / SR, 3), "s")
