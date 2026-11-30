# Ajusta cada tramo a la voz real (energía cada 20 ms) y quita pausas internas largas.
import json, sys, subprocess, numpy as np
sr = 16000  # se lee del mismo audio que usa el corte (audio48k.wav)
a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","audio48k.wav","-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True,check=True).stdout, dtype=np.float32).astype(float)
H = int(0.02 * sr)
def rms_db(s, e):
    x = a[int(s*sr):int(e*sr)]; n = len(x)//H
    f = x[:n*H].reshape(n, H); return 20*np.log10(np.sqrt((f**2).mean(1))+1e-9)
def refinar(s, e, gap_max=0.35, pad_in=0.10, pad_out=0.14, verbose=False):
    ctx0, ctx1 = s-1.0, e+1.0
    d = rms_db(ctx0, ctx1); floor = np.percentile(d, 10); peak = np.percentile(d, 95)
    thr = max(floor + 8, peak - 40)
    t = ctx0 + np.arange(len(d))*0.02
    m = (d > thr) & (t >= s-0.25) & (t <= e+0.25)
    runs = []; i = 0
    while i < len(m):
        if m[i]:
            j = i
            while j < len(m) and m[j]: j += 1
            runs.append([t[i], t[j-1]+0.02]); i = j
        else: i += 1
    runs = [r for r in runs if r[1]-r[0] > 0.06]
    merged = []
    for r in runs:
        if merged and r[0]-merged[-1][1] < gap_max: merged[-1][1] = r[1]
        else: merged.append(r)
    out = [[round(r[0]-pad_in, 2), round(r[1]+pad_out, 2)] for r in merged]
    for k in range(len(out)-1):  # sin solapes
        if out[k][1] > out[k+1][0]: out[k][1] = out[k+1][0] = round((out[k][1]+out[k+1][0])/2, 2)
    if verbose: print(f"  {s:.2f}-{e:.2f} piso {floor:.0f} umbral {thr:.0f} → {out}")
    return out
if __name__ == "__main__":
    for arg in sys.argv[1:]:
        s, e = map(float, arg.split(":")); refinar(s, e, verbose=True)
