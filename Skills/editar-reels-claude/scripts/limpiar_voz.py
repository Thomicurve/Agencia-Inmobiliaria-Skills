"""Pasada 5A · Voz limpia con IA (DeepFilterNet) para micrófonos o celulares que suenan apagados o con ruido.

  python limpiar_voz.py --work trabajo            → trabajo/voz-limpia.wav (ya cortada, en la línea de tiempo del reel)
  python mix.py --work trabajo --voice trabajo/voz-limpia.wav ...

1) Corta la voz de audio48k.wav con los tramos de keep.json.
2) Iguala el volumen de cada toma (si keep.json tiene "elegidas": [{"parte", "tramos"}], toma por toma; si no, tramo por tramo
   solo cuando duran más de 1,5 s).
3) DeepFilterNet saca ruido y artefactos sin cambiar el timbre (atten_lim_db=18: deja algo de aire, no la vacía).
4) Ecualización SUAVE + de-esser + compresión leve. Sin limitador: el máster lo hace mix.py.

Aprendido en el reel «exclusividad» (marca personal, nov 2026): subir 15-20 dB de agudos con ecualizador a un audio AAC
comprimido del celular suena saturado y con «micro ruido». Mejor limpiar con IA y ecualizar poco.
Instalar (una vez, pedir permiso): pip install deepfilternet torchaudio   (~300 MB; la primera vez baja el modelo:
si falla el certificado SSL en Mac, correr con SSL_CERT_FILE=$(python -m certifi)).
"""
import argparse, json, os, subprocess, sys, types
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--work", default="trabajo")
ap.add_argument("--out", default="voz-limpia.wav")
ap.add_argument("--atten", type=float, default=18, help="dB máximos que quita DeepFilterNet (más alto = más agresivo)")
ap.add_argument("--eq", default="highpass=f=80:poles=2,equalizer=f=250:t=o:w=1.2:g=-2.5,equalizer=f=3200:t=o:w=1.5:g=2,"
                                "deesser=i=0.25:m=0.5:f=0.5,acompressor=threshold=-20dB:ratio=2:attack=10:release=150:makeup=1.5")
a = ap.parse_args()
P = lambda f: os.path.join(a.work, f)
SR = 48000

# torchaudio nuevo ya no trae torchaudio.backend.common, que DeepFilterNet 0.5.6 importa: se lo damos de mentira.
try:
    import torchaudio.backend.common  # noqa: F401
except Exception:
    m = types.ModuleType("torchaudio.backend.common"); m.AudioMetaData = object
    sys.modules.setdefault("torchaudio.backend", types.ModuleType("torchaudio.backend"))
    sys.modules["torchaudio.backend.common"] = m
try:
    import torch
    from df.enhance import init_df, enhance
except ImportError:
    sys.exit("Falta DeepFilterNet. Instalar (con permiso): pip install deepfilternet torchaudio")


def leer(path):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, np.float32).copy()


def gated_db(x):
    f = x[:len(x) // 960 * 960].reshape(-1, 960)
    r = np.sqrt((f ** 2).mean(1)); r = r[r > 10 ** (-45 / 20)]
    return 20 * np.log10(np.sqrt((r ** 2).mean()) + 1e-9) if len(r) else -99


src = leer(P("audio48k.wav"))
k = json.load(open(P("keep.json"), encoding="utf-8"))
grupos = [t["tramos"] for t in k["elegidas"]] if k.get("elegidas") else [[s] for s in k["segments"]]
tomas = [[src[int(s * SR):int(e * SR)] for s, e in g] for g in grupos]
niv = [gated_db(np.concatenate(t)) for t in tomas]
largas = [n for n, t in zip(niv, tomas) if sum(len(x) for x in t) > 1.5 * SR] or niv
obj = float(np.median(largas))
out = []
for t, n in zip(tomas, niv):
    g = 10 ** ((obj - n) / 20) if sum(len(x) for x in t) > 1.5 * SR or k.get("elegidas") else 1.0
    for x in t:
        x = x * g; f = int(0.012 * SR)
        x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        out.append(x)
voz = np.concatenate(out)

model, st, _ = init_df()
voz = enhance(model, st, torch.from_numpy(voz)[None], atten_lim_db=a.atten).squeeze(0).numpy()
voz.astype(np.float32).tofile(P("_voz.f32"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", P("_voz.f32"),
                "-af", a.eq + ",aformat=channel_layouts=stereo", "-c:a", "pcm_f32le", P(a.out)], check=True)
os.remove(P("_voz.f32"))
print(f"ok → {P(a.out)} · {len(voz) / SR:.2f} s · tomas igualadas a {obj:.1f} dB")
