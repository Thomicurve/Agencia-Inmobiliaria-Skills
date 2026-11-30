"""Pasada 4 · Exclusividad (marca personal, 1080×1920).
  python build_reel.py behind  -> index.html solo con las palabras gigantes «detrás de la cabeza» (fondo transparente)
  python build_reel.py final   -> index.html con base.mp4 + zooms + gráficos + destellos + subtítulos
Estilo: Marca/Marca.md + Estilos/Marca personal/estilo.md. Todo el JS con selectores literales.
"""
import html, json, sys

MODE = sys.argv[1] if len(sys.argv) > 1 else "final"
W_, H_ = 1080, 1920
DUR = json.load(open("../trabajo/words.json", encoding="utf-8"))["duration"]
caps = json.load(open("../trabajo/captions.json", encoding="utf-8"))
NL = "\n"
AZUL, ACENTO = "#172844", "#C9D1DE"


def js(line):
    return "        " + line + NL


def icon(name, cls="ic"):
    return f'<img class="{cls}" src="assets/iconos/{name}.svg" alt="">'


FONTS = """
        @font-face { font-family: "Gilroy"; src: url("assets/fonts/Gilroy-ExtraBold.otf") format("opentype"); font-weight: 800; }
        @font-face { font-family: "Poppins"; src: url("assets/fonts/Poppins-Regular.ttf") format("truetype"); font-weight: 400; }
        @font-face { font-family: "Cormorant"; src: url("assets/fonts/Cormorant-VariableFont_wght.ttf") format("truetype"); font-weight: 300 700; }"""

SPRING = """        const rb = (vel, fuerza, rebotes, frenado, t) => vel * fuerza * Math.sin(rebotes * t * 2 * Math.PI) / Math.exp(frenado * t);
        const VB = (fuerza = 0.12, llegada = 0.3) => (p) => { const tot = llegada + 0.8, t = p * tot; if (t < llegada) { const u = t / llegada; return u * u; } return 1 + rb(2 / llegada, fuerza, 2.5, 5, t - llegada); };
"""
IN = "duration: 1.1, ease: VB(0.05)"          # tarjetas: rebote suave
IN_SOFT = "duration: 1.1, ease: VB(0.035)"

# ───────────── Palabras gigantes DETRÁS de la cabeza (Gilroy ExtraBold blanco 90 %) ─────────────
import os, random
FUEGO = os.environ.get("FUEGO") == "1"   # PRUEBA: QUEMANDO se prende fuego (FUEGO=1 python build_reel.py behind)
BEHIND = [  # id, inicio, fin, texto, tamaño px
    ("bquem", 3.80 if FUEGO else 4.22, 4.80, "QUEMANDO", 150, 410),   # con fuego entra en «la estás…» para que se vea arder
    ("bnadie", 14.90, 15.84, "NADIE<br>INVIERTE", 150, 385),  # termina en el corte a «la carrera»
    ("bplata", 26.66, 27.80, "PERDIENDO<br>PLATA", 140, 380),  # termina en el corte a «Por eso»
]
bh = NL.join(f'        <div id="{i}" class="bh clip" style="top:{cy - 260}px" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="1"><div class="in"><div class="big" style="font-size:{fs}px">{t}</div></div></div>'
             for i, s, e, t, fs, cy in BEHIND)
BJS = ""
for i, s, e, t, fs, cy in BEHIND:
    BJS += js(f'btl.fromTo("#{i} .in", {{ opacity: 0, scale: 1.18, y: 30, filter: "blur(18px)" }}, {{ opacity: 1, scale: 1, y: 0, filter: "blur(0px)", duration: 0.35, ease: "power3.out" }}, {s});')
    BJS += js(f'btl.to("#{i} .in", {{ scale: 1.04, duration: {max(0.1, e - s - 0.5):.2f}, ease: "none" }}, {s + 0.35:.2f});')
    BJS += js(f'btl.to("#{i} .in", {{ opacity: 0, filter: "blur(12px)", duration: 0.15, ease: "power2.in" }}, {e - 0.15:.2f});')

FIRE_CSS = ""
if FUEGO:
    # Letras que se prenden en «quemando» (4,28 s): llamas con ruido que sube (SVG turbulence + displacement),
    # degradado de brasa en las letras, resplandor y chispas que suben. Todo detrás de la cabeza.
    random.seed(7)
    T0, T1 = 4.26, 4.80
    embers = "".join(f'<i id="em{k}" class="em" style="left:{random.uniform(4, 96):.1f}%;bottom:{random.uniform(10, 55):.0f}px;'
                     f'width:{random.uniform(4, 10):.0f}px;height:{random.uniform(4, 10):.0f}px"></i>' for k in range(34))
    NT = 30
    tongues = "".join(f'<i id="fl-t{k}" class="tg" style="left:{3 + k * 94 / NT + random.uniform(-1.2, 1.2):.1f}%;'
                      f'width:{random.uniform(46, 78):.0f}px;height:{random.uniform(130, 230):.0f}px"></i>' for k in range(NT))
    fire = ('<div class="fire">'
            '<svg class="defs" width="0" height="0" aria-hidden="true"><filter id="flame" x="-15%" y="-80%" width="130%" height="220%">'
            '<feTurbulence id="turb" type="fractalNoise" baseFrequency="0.018 0.030" numOctaves="3" seed="4" result="n"/>'
            '<feOffset id="noff" in="n" dx="0" dy="0" result="no"/>'
            '<feDisplacementMap in="SourceGraphic" in2="no" scale="34" xChannelSelector="R" yChannelSelector="G"/></filter></svg>'
            '<div class="big w">QUEMANDO</div>'
            f'<div class="flamerow">{tongues}</div>'
            '<div class="big burn">QUEMANDO</div>'
            f'<div class="embers">{embers}</div></div>')
    bh = bh.replace('<div class="big" style="font-size:150px">QUEMANDO</div>', fire)
    BJS += js(f'btl.set("#bquem .burn, #bquem .flamerow", {{ opacity: 0 }}, 0);')
    BJS += js(f'btl.to("#bquem .w", {{ opacity: 0, duration: 0.22, ease: "power1.in" }}, {T0 + 0.05:.2f});')
    BJS += js(f'btl.to("#bquem .burn", {{ opacity: 1, duration: 0.18, ease: "power1.out" }}, {T0:.2f});')
    BJS += js(f'btl.to("#bquem .flamerow", {{ opacity: 1, duration: 0.2, ease: "power1.out" }}, {T0:.2f});')
    for k in range(NT):   # cada lengua crece desde abajo y titila a su ritmo
        BJS += js(f'btl.fromTo("#fl-t{k}", {{ scaleY: 0.2, scaleX: 0.8 }}, {{ scaleY: 1, scaleX: 1, duration: {random.uniform(0.18, 0.3):.2f}, ease: "power2.out" }}, {T0 + random.uniform(0, 0.12):.2f});')
        BJS += js(f'btl.to("#fl-t{k}", {{ scaleY: {random.uniform(0.65, 1.3):.2f}, x: {random.uniform(-8, 8):.0f}, duration: {random.uniform(0.07, 0.12):.2f}, yoyo: true, repeat: 3, ease: "sine.inOut" }}, {T0 + 0.3:.2f});')
    BJS += js(f'btl.fromTo("#noff", {{ attr: {{ dy: 0 }} }}, {{ attr: {{ dy: -320 }}, duration: {T1 - 3.80:.2f}, ease: "none" }}, 3.80);')
    BJS += js(f'btl.fromTo("#bquem .burn", {{ backgroundPosition: "50% 100%" }}, {{ backgroundPosition: "50% 0%", duration: 0.12, yoyo: true, repeat: 4, ease: "sine.inOut" }}, {T0:.2f});')
    for k in range(34):
        t = T0 + random.uniform(0.0, 0.32)
        d = random.uniform(0.35, 0.55)
        BJS += js(f'btl.fromTo("#em{k}", {{ opacity: 0, y: 0, x: 0 }}, {{ opacity: 1, y: {-random.uniform(80, 240):.0f}, x: {random.uniform(-40, 40):.0f}, duration: {d:.2f}, ease: "power1.out" }}, {t:.2f});')
        BJS += js(f'btl.to("#em{k}", {{ opacity: 0, duration: 0.15 }}, {min(t + d - 0.1, T1 - 0.16):.2f});')
    FIRE_CSS = """
        #behind-root .fire { position: relative; display: grid; place-items: center; font-size: 150px; }
        #behind-root .fire > .big { grid-area: 1 / 1; }
        #behind-root .defs { position: absolute; }
        #behind-root .burn { color: transparent; text-shadow: none; background: linear-gradient(0deg, #fff3c2 0%, #ffd246 28%, #ff8a1e 55%, #ec3d10 80%, #7d1204 100%);
              background-size: 100% 160%; -webkit-background-clip: text; background-clip: text; filter: drop-shadow(0 0 18px rgba(255,120,20,.85)) drop-shadow(0 0 50px rgba(255,70,0,.55)); }
        #behind-root .flamerow { position: absolute; left: 4%; right: 4%; bottom: 44%; height: 240px; filter: url(#flame); pointer-events: none; }
        #behind-root .tg { position: absolute; bottom: 0; display: block; transform-origin: 50% 100%; margin-left: -30px; mix-blend-mode: screen; filter: blur(7px);
              border-radius: 50% 50% 45% 45% / 70% 70% 30% 30%;
              background: radial-gradient(ellipse 50% 60% at 50% 78%, rgba(255,246,196,.95) 0%, rgba(255,190,60,.9) 28%, rgba(255,105,20,.75) 55%, rgba(220,40,10,0) 78%); }
        #behind-root .embers { position: absolute; inset: 0; pointer-events: none; }
        #behind-root .em { position: absolute; display: block; border-radius: 50%; opacity: 0; background: #ffc35a; box-shadow: 0 0 10px 3px rgba(255,140,30,.9); }"""

behind = f"""<!doctype html>
<html lang="es"><head><meta charset="UTF-8" /></head>
  <body>
    <template>
      <style>{FONTS}
        #behind-root {{ position: absolute; inset: 0; }}
        #behind-root .bh {{ position: absolute; left: 0; right: 0; top: 180px; height: 520px; /* se pisa por elemento */ display: flex; align-items: center; justify-content: center; }}
        #behind-root .in {{ display: flex; align-items: center; justify-content: center; width: 100%; height: 100%; }}
        #behind-root .big {{ font-family: "Gilroy", sans-serif; font-weight: 800; line-height: .86; letter-spacing: -.01em; text-align: center; white-space: nowrap;
              color: rgba(255,255,255,.9); text-shadow: 0 10px 40px rgba(23,40,68,.55); }}{FIRE_CSS}
      </style>
      <div id="behind-root" data-composition-id="behind" data-width="{W_}" data-height="{H_}" data-duration="{DUR}">
{bh}
      </div>
      <script>
        const btl = gsap.timeline({{ paused: true }});
{BJS}        window.__timelines["behind"] = btl;
      </script>
    </template>
  </body>
</html>
"""
open("compositions/behind.html", "w", encoding="utf-8", newline="\n").write(behind)

# ───────────── Subtítulos (Poppins 46 px + palabra clave Cormorant italic 600, 124 px) ─────────────
# Se esconden las palabras clave que ya están detrás de la cabeza o en la tarjeta «en exclusiva».
ACCENT_KEYS = {"5 inmobiliarias,", "distintos precios.", "aguilera bienes raíces,", "escribime"}   # color llamativo (solo algunas)
SKIP_KEYS = {"quemando.", "nadie invierte.", "perdiendo plata", "exclusiva."}
MODES = ["words", "line", "chars", "line", "words", "line", "chars", "words", "line", "words", "chars",
         "line", "words", "line", "words", "chars", "line", "words", "line", "words", "chars"]
SOFT_W = '{ opacity: 0, y: 14, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.36, ease: "power3.out" }'
SOFT_C = '{ opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", stagger: 0.02 }'
SOFT_L = '{ opacity: 0, y: 18, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.4, ease: "power3.out" }'
KEY = '{ opacity: 0, y: 16, scale: 1.06, filter: "blur(10px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.42, ease: "power3.out" }'
clips, CJS = [], ""
for i, c in enumerate(caps):
    if c["key"] and c["text"].lower() in SKIP_KEYS:
        continue
    d = round(c["end"] - c["start"], 3)
    mode = "line" if c["key"] else MODES[c["phrase"] % len(MODES)]
    acc = c["key"] and c["text"].lower() in ACCENT_KEYS
    spans = ""
    for k, w in enumerate(c["words"]):
        wid = f"w{i}-{k}"
        txt = w["w"]
        if mode == "chars":
            inner = "".join(f'<span class="ch">{html.escape(ch)}</span>' if ch != " " else " " for ch in txt)
            CJS += js(f'ctl.fromTo("#{wid} .ch", {SOFT_C}, {w["t"]:.3f});')
        else:
            inner = html.escape(txt)
            if mode == "words":
                CJS += js(f'ctl.fromTo("#{wid}", {SOFT_W}, {w["t"]:.3f});')
        spans += f'<span id="{wid}" class="w">{inner}</span>'
    if mode == "line":
        CJS += js(f'ctl.fromTo("#cap-{i} .line", {KEY if c["key"] else SOFT_L}, {c["start"]:.3f});')
    clips.append(f'        <div id="cap-{i}" class="{"cap key acc" if acc else ("cap key" if c["key"] else "cap")} clip" data-start="{c["start"]:.3f}" data-duration="{d}" data-track-index="1"><div class="line">{spans}</div></div>')

captions = f"""<!doctype html>
<html lang="es"><head><meta charset="UTF-8" /></head>
  <body>
    <template>
      <style>{FONTS}
        #captions-root {{ position: absolute; inset: 0; }}
        #captions-root .cap {{ position: absolute; left: 130px; right: 140px; top: 1170px; height: 230px; /* centrado */ display: flex; align-items: center; justify-content: center; text-align: center; }}
        #captions-root .ch {{ display: inline-block; }}
        #captions-root .line {{ display: flex; flex-wrap: wrap; justify-content: center; align-items: baseline; gap: 0 14px; max-width: 100%; }}
        #captions-root .w {{ display: inline-block; font-family: "Poppins", sans-serif; font-weight: 400; font-size: 46px; line-height: 1.15; color: #fff;
              text-shadow: 0 3px 16px rgba(23,40,68,.85), 0 1px 3px rgba(23,40,68,.9); }}
        #captions-root .key .w {{ font-family: "Cormorant", serif; font-style: italic; font-weight: 600; font-size: 124px; line-height: .95; letter-spacing: -.01em;
              text-shadow: 0 6px 30px rgba(23,40,68,.8), 0 2px 4px rgba(23,40,68,.7); }}
        #captions-root .key .line {{ gap: 0 26px; }}
        #captions-root .acc .w {{ color: #7CC0FF; text-shadow: 0 0 34px rgba(124,192,255,.55), 0 6px 30px rgba(23,40,68,.85), 0 2px 4px rgba(23,40,68,.7); }}
      </style>
      <div id="captions-root" data-composition-id="captions" data-width="{W_}" data-height="{H_}" data-duration="{DUR}">
{NL.join(clips)}
      </div>
      <script>
        const ctl = gsap.timeline({{ paused: true }});
{CJS}        window.__timelines["captions"] = ctl;
      </script>
    </template>
  </body>
</html>
"""
open("compositions/captions.html", "w", encoding="utf-8", newline="\n").write(captions)

# ───────────── Gráficos (debajo de la barbilla, arriba de los subtítulos) ─────────────
G = []


def card(id_, s, e, inner, cls="g"):
    G.append((id_, s, e, f'        <div id="{id_}" class="{cls} clip" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="1"><div class="in">{inner}</div></div>'))


GJS = ""
# 1 · cinco casitas
card("g-casas", 1.15, 5.05, '<div class="row">' + "".join(f'<span id="casa{k}" class="cic">{icon("house-line")}</span>' for k in range(5)) + "</div>")
for k in range(5):
    GJS += js(f'gtl.fromTo("#casa{k}", {{ opacity: 0, y: 40, scale: .7 }}, {{ opacity: 1, y: 0, scale: 1, {IN_SOFT} }}, {1.19 + k * 0.17:.2f});')
GJS += js('gtl.to("#g-casas .cic", { opacity: .18, scale: .9, filter: "grayscale(1) blur(2px)", duration: 0.5, ease: "power2.inOut", stagger: 0.06 }, 4.30);')
GJS += js('gtl.to("#g-casas > .in", { opacity: 0, y: 30, duration: 0.25, ease: "power2.in" }, 4.80);')

# 2 · tres avisos de la misma casa con precios distintos (precios de ejemplo)
PRECIOS = ["180.000", "172.000", "189.000"]
avisos = "".join(f'<div id="av{k}" class="glass aviso"><span class="sweep"></span>{icon("house-line", "aic")}<span class="portal">Portal {k + 1}</span>'
                 f'<span id="pr{k}" class="precio"><small>USD</small> {p}</span></div>' for k, p in enumerate(PRECIOS))
card("g-avisos", 6.95, 12.30, f'<div class="row avisos">{avisos}</div>')
for k in range(3):
    GJS += js(f'gtl.fromTo("#av{k}", {{ opacity: 0, y: 70, scale: .9, filter: "blur(14px)" }}, {{ opacity: 1, y: 0, scale: 1, filter: "blur(0px)", {IN} }}, {6.99 + k * 0.16:.2f});')
    GJS += js(f'gtl.fromTo("#av{k} .sweep", {{ x: -160 }}, {{ x: 420, duration: 0.9, ease: "power2.inOut" }}, {7.3 + k * 0.16:.2f});')
    GJS += js(f'gtl.fromTo("#pr{k}", {{ opacity: 0, y: 14, filter: "blur(6px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.4, ease: "power3.out" }}, {9.87 + k * 0.2:.2f});')
GJS += js('gtl.fromTo("#av1", { rotation: 0 }, { rotation: -3, duration: 0.5, ease: "sine.inOut" }, 11.13);')
GJS += js('gtl.fromTo("#av2", { rotation: 0 }, { rotation: 3, duration: 0.5, ease: "sine.inOut" }, 11.13);')

# 3 · carrera: bandera y cronómetro
card("g-carrera", 16.85, 20.35, f'<div class="row"><span id="flag" class="glass circ">{icon("flag-checkered")}</span><span id="timer" class="glass circ">{icon("timer")}</span></div>')
GJS += js(f'gtl.fromTo("#flag", {{ opacity: 0, x: -60, rotation: -12 }}, {{ opacity: 1, x: 0, rotation: 0, {IN} }}, 16.89);')
GJS += js(f'gtl.fromTo("#timer", {{ opacity: 0, x: 60, scale: .7 }}, {{ opacity: 1, x: 0, scale: 1, {IN} }}, 18.46);')
GJS += js('gtl.fromTo("#timer img", { rotation: 0 }, { rotation: 14, duration: 0.12, yoyo: true, repeat: 5, ease: "sine.inOut" }, 18.9);')

# 4 · de inmobiliaria en inmobiliaria + precio que baja
card("g-inmo", 22.45, 26.55, '<div class="inmo">'
     + "".join(f'<span id="ed{k}" class="glass circ">{icon("buildings")}</span>' for k in range(3))
     + '<span id="dot" class="dot"></span>'
     + f'<span id="etq" class="glass etq">{icon("tag", "eic")}<span id="flecha" class="flecha">{icon("arrow-down", "fic")}</span></span></div>')
for k in range(3):
    GJS += js(f'gtl.fromTo("#ed{k}", {{ opacity: 0, y: 50 }}, {{ opacity: 1, y: 0, {IN} }}, {22.51 + k * 0.12:.2f});')
GJS += js('gtl.fromTo("#dot", { opacity: 0, x: 0 }, { opacity: 1, duration: 0.2 }, 23.10);')
for k, t in [(1, 23.45), (2, 24.05), (1, 24.65)]:
    GJS += js(f'gtl.to("#dot", {{ x: {k * 220}, duration: 0.45, ease: "power2.inOut" }}, {t});')
    GJS += js(f'gtl.to("#dot", {{ y: -70, duration: 0.225, ease: "power2.out", yoyo: true, repeat: 1 }}, {t});')
GJS += js('gtl.to(["#ed0", "#ed1", "#ed2", "#dot"], { opacity: .12, scale: .85, duration: 0.3, ease: "power2.inOut" }, 25.35);')
GJS += js(f'gtl.fromTo("#etq", {{ opacity: 0, scale: .5 }}, {{ opacity: 1, scale: 1, {IN_SOFT} }}, 25.45);')
GJS += js('gtl.fromTo("#flecha", { y: -20, opacity: 0 }, { y: 30, opacity: 1, duration: 0.6, ease: "power2.in" }, 25.75);')

# 5 · tarjeta de frase «Trabajamos en exclusiva»
card("g-exclu", 31.50, 33.30, '<div id="exclu" class="glass frase"><span class="sweep"></span><span class="f1">Trabajamos</span><span class="f2">en exclusiva</span></div>')
GJS += js('gtl.fromTo("#exclu .sweep", { x: -200 }, { x: 900, duration: 0.9, ease: "power2.inOut" }, 31.85);')

# 7 · logo AB al cierre
card("g-logo", 37.55, DUR, '<img id="logo" class="logo" src="assets/logo-AB-claro.svg" alt="Aguilera Bienes Raíces">')
GJS += js('gtl.fromTo("#logo", { opacity: 0, y: 30, filter: "blur(12px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.6, ease: "power3.out" }, 37.60);')

# entradas y salidas genéricas
for gid, gs, ge, _ in G:
    if gid not in ("g-casas", "g-logo"):
        if gid in ("g-exclu",):
            GJS += js(f'gtl.fromTo("#{gid} > .in", {{ opacity: 0, y: 60, scale: .92, filter: "blur(16px)" }}, {{ opacity: 1, y: 0, scale: 1, filter: "blur(0px)", {IN} }}, {gs});')
        if ge < DUR - 0.05:
            GJS += js(f'gtl.to("#{gid} > .in", {{ opacity: 0, y: -24, filter: "blur(10px)", duration: 0.22, ease: "power2.in" }}, {ge - 0.22:.2f});')

# destellos de luz (máx. 2, separados > 15 s; nunca sobre el CTA)
DESTELLOS = [4.83 - 0.30, 27.83 - 0.30]   # el pico de luz cae justo en el corte de toma
flares = NL.join(f'        <div id="fl{k}" class="flare clip" data-start="{t:.2f}" data-duration="0.66" data-track-index="2"><span class="beam"></span></div>' for k, t in enumerate(DESTELLOS))
for k, t in enumerate(DESTELLOS):
    GJS += js(f'gtl.fromTo("#fl{k} .beam", {{ x: -760 }}, {{ x: 1180, duration: 0.6, ease: "sine.inOut" }}, {t:.2f});')
    GJS += js(f'gtl.fromTo("#fl{k} .beam", {{ opacity: 0 }}, {{ opacity: .7, duration: 0.12, ease: "power1.out" }}, {t:.2f});')
    GJS += js(f'gtl.to("#fl{k} .beam", {{ opacity: 0, duration: 0.14, ease: "power1.in" }}, {t + 0.48:.2f});')

graphics = f"""<!doctype html>
<html lang="es"><head><meta charset="UTF-8" /></head>
  <body>
    <template>
      <style>{FONTS}
        #gfx-root {{ position: absolute; inset: 0; font-family: "Poppins", sans-serif; color: #fff; }}
        #gfx-root .g {{ position: absolute; left: 0; right: 0; top: 930px; display: flex; justify-content: center; }}
        #gfx-root .in {{ display: block; }}
        #g-logo {{ top: 285px; left: 0; right: 0; }}
        #gfx-root .glass {{ position: relative; overflow: hidden; border-radius: 30px;
              background: linear-gradient(160deg, rgba(23,40,68,.58), rgba(23,40,68,.74));
              border: 1.5px solid rgba(201,209,222,.42);
              backdrop-filter: blur(22px) saturate(1.3); -webkit-backdrop-filter: blur(22px) saturate(1.3);
              box-shadow: 0 34px 70px -26px rgba(23,40,68,.85), inset 0 1.5px 0 rgba(255,255,255,.2); }}
        #gfx-root .glass::before {{ content: ""; position: absolute; top: 0; left: 12%; right: 12%; height: 1.5px; background: linear-gradient(90deg, transparent, rgba(255,255,255,.85), transparent); }}
        #gfx-root .sweep {{ position: absolute; top: -10%; bottom: -10%; left: 0; width: 110px; transform: skewX(-18deg); background: linear-gradient(100deg, transparent, rgba(201,209,222,.28), transparent); }}
        #gfx-root .row {{ display: flex; gap: 22px; align-items: flex-end; justify-content: center; }}
        #gfx-root .cic {{ display: block; width: 120px; height: 120px; filter: drop-shadow(0 6px 18px rgba(23,40,68,.8)); }}
        #gfx-root .cic img {{ width: 100%; height: 100%; display: block; }}
        #gfx-root .avisos {{ gap: 18px; align-items: stretch; }}
        #gfx-root .aviso {{ width: 240px; padding: 22px 18px 20px; display: flex; flex-direction: column; align-items: center; gap: 8px; }}
        #gfx-root .aic {{ width: 92px; height: 92px; }}
        #gfx-root .portal {{ font-size: 28px; color: {ACENTO}; letter-spacing: .08em; text-transform: uppercase; }}
        #gfx-root .precio {{ font-family: "Gilroy", sans-serif; font-weight: 800; font-size: 40px; color: #fff; white-space: nowrap; opacity: 0; }}
        #gfx-root .precio small {{ font-size: 28px; color: {ACENTO}; font-weight: 800; }}
        #gfx-root .circ {{ width: 170px; height: 170px; border-radius: 50%; display: grid; place-items: center; }}
        #gfx-root .circ img {{ width: 96px; height: 96px; display: block; }}
        #gfx-root .circ.s {{ width: 128px; height: 128px; }}
        #gfx-root .circ.s img {{ width: 74px; height: 74px; }}
        #gfx-root .inmo {{ position: relative; display: flex; gap: 50px; align-items: center; }}
        #gfx-root .dot {{ position: absolute; left: 75px; top: -36px; width: 22px; height: 22px; border-radius: 50%; background: #fff; box-shadow: 0 0 22px rgba(201,209,222,.95); display: block; opacity: 0; }}
        #gfx-root .etq {{ position: absolute; left: 50%; top: 50%; width: 220px; height: 220px; margin: -110px 0 0 -110px; border-radius: 50%; display: grid; place-items: center; opacity: 0; }}
        #gfx-root .eic {{ width: 120px; height: 120px; }}
        #gfx-root .flecha {{ position: absolute; right: 8px; bottom: 6px; width: 76px; height: 76px; display: block; }}
        #gfx-root .fic {{ width: 76px; height: 76px; filter: drop-shadow(0 0 12px rgba(201,209,222,.9)); }}
        #gfx-root .frase {{ padding: 30px 64px 36px; display: flex; flex-direction: column; align-items: center; }}
        #gfx-root .frase .f1 {{ font-size: 40px; color: {ACENTO}; letter-spacing: .04em; }}
        #gfx-root .frase .f2 {{ font-family: "Cormorant", serif; font-style: italic; font-weight: 600; font-size: 116px; line-height: 1; color: #fff; white-space: nowrap; }}
        #gfx-root .inv {{ gap: 2px; align-items: flex-start; }}
        #gfx-root .item {{ display: flex; flex-direction: column; align-items: center; gap: 10px; width: 182px; }}
        #gfx-root .lab {{ font-size: 26px; line-height: 1.15; text-align: center; color: #fff; text-shadow: 0 2px 10px rgba(23,40,68,.9); }}
        #gfx-root .logo {{ display: block; height: 150px; width: auto; filter: drop-shadow(0 8px 26px rgba(23,40,68,.7)); }}
        #gfx-root .flare {{ position: absolute; inset: 0; overflow: hidden; mix-blend-mode: screen; pointer-events: none; }}
        #gfx-root .beam {{ position: absolute; top: -20%; left: 0; width: 760px; height: 140%; display: block; transform: skewX(-14deg); opacity: 0;
              background: linear-gradient(90deg, transparent 0%, rgba(60,95,160,.55) 16%, rgba(205,228,255,.95) 40%, #fff 50%, rgba(205,228,255,.95) 60%, rgba(60,95,160,.55) 84%, transparent 100%);
              filter: blur(16px); }}
      </style>
      <div id="gfx-root" data-composition-id="graphics" data-width="{W_}" data-height="{H_}" data-duration="{DUR}">
{NL.join(x[3] for x in G)}
{flares}
      </div>
      <script>
{SPRING}        const gtl = gsap.timeline({{ paused: true }});
{GJS}        window.__timelines["graphics"] = gtl;
      </script>
    </template>
  </body>
</html>
"""
open("compositions/graphics.html", "w", encoding="utf-8", newline="\n").write(graphics)


def host(cid, src, track, kind=""):
    return (f'      <div id="{cid}-host" class="layer" data-composition-id="{cid}" data-composition-src="compositions/{src}"{kind} '
            f'data-start="0" data-duration="{DUR}" data-track-index="{track}" data-width="{W_}" data-height="{H_}"></div>')


if MODE == "behind":
    body, bg, mjs = host("behind", "behind.html", 1), "transparent", ""
else:
    body = (f'      <div id="zoom"><video id="base" class="clip" src="assets/base.mp4" playsinline data-has-audio="true" data-start="0" data-duration="{DUR}" data-track-index="0"></video></div>' + NL
            + host("graphics", "graphics.html", 2) + NL + host("captions", "captions.html", 3, ' data-track-kind="captions"'))
    bg = AZUL
    # Zooms suaves (máx. 6 %), con curva, arrancando en cada corte de toma para disimularlo; alternan acercar / alejar.
    Z = [(0.00, 1.00, 1.09, 4.6, "sine.inOut"), (4.83, 1.09, 1.00, 0.9, "power2.out"),
         (6.90, 1.00, 1.05, 1.6, "power2.inOut"), (10.73, 1.05, 1.10, 1.0, "power2.inOut"), (13.27, 1.10, 1.04, 0.8, "power2.out"),
         (14.88, 1.04, 1.00, 0.95, "power2.inOut"), (15.87, 1.00, 1.08, 2.0, "power2.inOut"), (21.17, 1.08, 1.00, 0.9, "power2.out"),
         (25.30, 1.00, 1.10, 1.4, "power2.inOut"), (27.83, 1.10, 1.00, 0.9, "power2.out"), (29.20, 1.00, 1.06, 1.6, "power2.inOut"),
         (31.97, 1.06, 1.00, 0.9, "power2.out"), (32.90, 1.00, 1.07, 2.4, "sine.inOut"), (36.00, 1.07, 1.00, 0.9, "power2.out"),
         (36.90, 1.00, 1.08, 2.3, "sine.inOut")]
    mjs = (NL + "      ").join(f'tl.fromTo("#zoom", {{ scale: {a} }}, {{ scale: {b}, duration: {d}, ease: "{e}"{"" if t == 0 else ", immediateRender: false"} }}, {t});' for t, a, b, d, e in Z)
index = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W_}, height={H_}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W_}px; height: {H_}px; overflow: hidden; background: {bg}; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      #zoom {{ position: absolute; inset: 0; transform-origin: 50% 30%; }}
      #base {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
      .layer {{ position: absolute; inset: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W_}" data-height="{H_}">
{body}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {mjs}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open("index.html", "w", encoding="utf-8", newline="\n").write(index)
print("modo", MODE, "·", len(clips), "subtítulos ·", len(G), "gráficos ·", len(BEHIND), "detrás")
