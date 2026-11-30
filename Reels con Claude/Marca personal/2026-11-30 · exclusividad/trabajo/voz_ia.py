"""Voz con IA: 3 versiones para comparar (de la voz cortada con el volumen ya igualado por toma).
  A · DeepFilterNet (saca ruido y artefactos)            → voz-A-deepfilter.wav
  B · VoiceFixer (reconstruye la voz «de estudio»)        → voz-B-voicefixer.wav
  C · DeepFilterNet y después VoiceFixer                  → voz-C-ambas.wav
Después, a cada una: ecualización SUAVE + de-esser + compresión leve (sin limitador: el máster lo hace mix.py).
Correr con SSL_CERT_FILE=$(python -m certifi) la primera vez (baja los modelos).
"""
import json, subprocess, numpy as np, torch

SR = 48000
SUAVE = ("highpass=f=80:poles=2,equalizer=f=250:t=o:w=1.2:g=-2.5,equalizer=f=3200:t=o:w=1.5:g=2,"
         "deesser=i=0.25:m=0.5:f=0.5,acompressor=threshold=-20dB:ratio=2:attack=10:release=150:makeup=1.5")


def leer(path, sr=SR):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, np.float32).copy()


def escribir(x, path, sr=SR, af=None):
    x.astype(np.float32).tofile("_t.f32")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "_t.f32"]
                   + (["-af", af] if af else []) + ["-ar", str(SR), "-c:a", "pcm_f32le", path], check=True)
    subprocess.run(["rm", "_t.f32"])


# 0 · voz cortada con el volumen igualado por toma (sin ecualizar)
src = leer("audio48k.wav")
k = json.load(open("keep.json", encoding="utf-8"))


def gated_db(x):
    f = x[:len(x) // 960 * 960].reshape(-1, 960)
    r = np.sqrt((f ** 2).mean(1)); r = r[r > 10 ** (-45 / 20)]
    return 20 * np.log10(np.sqrt((r ** 2).mean()) + 1e-9)


tomas = [[src[int(s * SR):int(e * SR)] for s, e in t["tramos"]] for t in k["elegidas"]]
niv = [gated_db(np.concatenate(t)) for t in tomas]
obj = float(np.median(niv))
out = []
for t, n in zip(tomas, niv):
    for x in t:
        x = x * 10 ** ((obj - n) / 20); f = int(0.012 * SR)
        x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        out.append(x)
base = np.concatenate(out)
escribir(base, "voz-0-nivelada.wav")

# A · DeepFilterNet
from df.enhance import init_df, enhance
model, st, _ = init_df()
a = enhance(model, st, torch.from_numpy(base)[None], atten_lim_db=18).squeeze(0).numpy()  # deja algo de «aire», no lo vacía
escribir(a, "_A.wav")

# B y C · VoiceFixer (trabaja a 44,1 kHz)
from voicefixer import VoiceFixer
vf = VoiceFixer()
for nombre, entrada in (("_B.wav", "voz-0-nivelada.wav"), ("_C.wav", "_A.wav")):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", entrada, "-ar", "44100", "-ac", "1", "_in44.wav"], check=True)
    vf.restore(input="_in44.wav", output="_out44.wav", cuda=False, mode=0)
    y = leer("_out44.wav")
    escribir(y, nombre)
subprocess.run(["rm", "_in44.wav", "_out44.wav"])

for tmp, final in (("_A.wav", "voz-A-deepfilter.wav"), ("_B.wav", "voz-B-voicefixer.wav"), ("_C.wav", "voz-C-ambas.wav")):
    escribir(leer(tmp), final, af=SUAVE)
    subprocess.run(["rm", tmp])
print("ok → voz-A-deepfilter.wav, voz-B-voicefixer.wav, voz-C-ambas.wav")
