# -*- coding: utf-8 -*-
"""
Arma las portadas de la agencia como archivos de PowerPoint EDITABLES, para
importarlos en Canva y usarlos como plantillas del equipo.

Tres diseños:
  reel     -> portada vertical de reel (1080x1920): logo + título grande + tarjeta abajo.
  fotos    -> portada horizontal del carrusel de fotos (1440x1080): foto de la casa a la
              izquierda y columna de datos a la derecha (precio, tarjetitas y etiquetas).
  vertical -> portada vertical con el precio grande (1080x1920): píldora "CASA EN VENTA ·
              LOCALIDAD", precio, dirección, foto de la casa y tarjeta con datos, rasgos y
              etiquetas con tilde; logo abajo.

Cada cosa queda como pieza suelta: foto de fondo, sombra, logo, textos y tarjetas.
En Canva se cambia la foto arrastrando otra encima y los textos con doble clic.

Uso (desde la carpeta "Reels con Claude"):
  python Formatos/portada-canva/armar_portada_canva.py [--formato reel|fotos|vertical|todos]
      -> plantillas genéricas en Formatos/portada-canva/

  python Formatos/portada-canva/armar_portada_canva.py --formato fotos
         --propiedad "Propiedades/<Localidad> - <Dirección>" [--foto foto.jpg] [--encuadre 0..1]
         [--titulo "Pileta y quincho"] [--linea2 "DOS PLANTAS · 4 AÑOS"] [--rasgos "Pileta · Quincho"]
      -> ejemplo con los datos de propiedad.json, guardado en la carpeta de la propiedad.

Además deja una vista previa .png al lado de cada .pptx (cómo debería verse en Canva).
"""
import argparse, json, math, os, shutil, subprocess, sys, tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent                      # "Reels con Claude"
FUENTES = RAIZ / "Marca" / "tipografias"
LOGO_SVG = RAIZ / "Marca" / "logos" / "logo-AB-claro.svg"
EMU_PX = 9525                                  # 1 px a 96 ppp

AZUL, AZUL_OSC, CLARO = (23, 40, 68), (14, 25, 44), "C9D1DE"

# Fuentes: nombre que se escribe en el PowerPoint (lo que Canva busca) + archivo local
FUENTE = {
    "poppins":   ("Poppins",          "Poppins-Regular.ttf"),
    "cormorant": ("Cormorant",        "Cormorant-VariableFont_wght.ttf"),
    "gilroy":    ("Gilroy ExtraBold", "Gilroy-ExtraBold.otf"),
    "gilroy_l":  ("Gilroy Light",     "Gilroy-Light.otf"),
}

NUM_PALABRA = {1: "UNA", 2: "DOS", 3: "TRES", 4: "CUATRO"}
CONECTORES = {"y", "e", "con", "de", "en", "&"}


# ───────────────────────── datos ─────────────────────────
def miles(n):
    return f"{int(n):,}".replace(",", ".")


def datos_genericos():
    return dict(linea1="CASA EN VENTA", linea2="DOS PLANTAS · 4 AÑOS", titulo="Pileta y quincho",
                direccion="Calle 123", localidad="Localidad", moneda="USD", precio="150.000",
                stats=[("3", "", "DORMITORIOS"), ("120", "m²", "CUBIERTOS"), ("300", "m²", "DE LOTE")],
                etiquetas=["Apto crédito", "Acepta permuta"],
                stats_v=[("120", "m²", "CUBIERTOS"), ("300", "m²", "DE LOTE"), ("4", "", "AÑOS")],
                rasgos="Pileta · Quincho con parrilla",
                etiquetas_v=[("Apto crédito", ""), ("Acepta permuta", "Por departamento")])


def datos_propiedad(carpeta, titulo=None, linea2=None):
    p = json.loads((carpeta / "propiedad.json").read_text(encoding="utf-8"))
    d = p.get("datos", {})
    if not linea2:
        partes = []
        if d.get("plantas"):
            n = d["plantas"]
            partes.append("UNA PLANTA" if n == 1 else f"{NUM_PALABRA.get(n, n)} PLANTAS")
        if d.get("antiguedad_anios") is not None:
            a = d["antiguedad_anios"]
            partes.append("A ESTRENAR" if a == 0 else f"{a} AÑO{'S' if a != 1 else ''}")
        linea2 = " · ".join(partes)
    if not titulo:
        cosas = [c for c, k in (("Pileta", "pileta"), ("quincho", "quincho")) if d.get(k)]
        titulo = " y ".join(cosas) if cosas else "Tu próxima casa"
    stats = []
    if d.get("dormitorios"):
        stats.append((str(d["dormitorios"]), "", "DORMITORIOS" if d["dormitorios"] != 1 else "DORMITORIO"))
    if d.get("m2_cubiertos"):
        stats.append((str(d["m2_cubiertos"]), "m²", "CUBIERTOS"))
    if d.get("m2_lote"):
        stats.append((str(d["m2_lote"]), "m²", "DE LOTE"))
    etiquetas, etiquetas_v = [], []
    if p.get("apto_credito"):
        etiquetas.append("Apto crédito")
        etiquetas_v.append(("Apto crédito", ""))
    if p.get("permuta"):
        etiquetas.append("Permuta " + p["permuta"].replace("por departamento", "x depto"))
        etiquetas_v.append(("Acepta permuta", p["permuta"][:1].upper() + p["permuta"][1:]))
    # portada vertical: m² cubiertos, m² de lote y antigüedad (o dormitorios)
    stats_v = [s for s in stats if s[1]]
    a = d.get("antiguedad_anios")
    if a:
        stats_v.append((str(a), "", "AÑOS" if a != 1 else "AÑO"))
    elif stats and not stats[0][1]:
        stats_v.append(stats[0])
    rasgos = []
    if d.get("pileta"):
        rasgos.append("Pileta")
    if d.get("quincho"):
        q = d["quincho"]
        rasgos.append("Quincho" + (f" {q}" if isinstance(q, str) else ""))
    return dict(linea1=f"{p.get('tipo', 'casa')} EN {p.get('operacion', 'venta')}".upper(), linea2=linea2,
                titulo=titulo, direccion=p["direccion"], localidad=p["localidad"],
                moneda=p.get("moneda", "USD"), precio=miles(p["precio"]), stats=stats[:3], etiquetas=etiquetas[:2],
                stats_v=stats_v[:3], rasgos=" · ".join(rasgos), etiquetas_v=etiquetas_v[:2])


def titulo_en_renglones(t):
    """'Pileta y quincho' -> ['Pileta', 'y quincho'] (corta antes de la palabrita del medio)."""
    for sep in ("|", "\n"):
        if sep in t:
            return [x.strip() for x in t.split(sep)]
    pal = t.split()
    for i in range(len(pal) - 1, 0, -1):
        if pal[i].lower() in CONECTORES:
            return [" ".join(pal[:i]), " ".join(pal[i:])]
    return [t]


def runs_titulo(txt, px):
    runs, pal = [], txt.split(" ")
    for i, p in enumerate(pal):
        runs.append(dict(t=p + (" " if i < len(pal) - 1 else ""), f="cormorant", px=px, it=True,
                         col=CLARO if p.lower() in CONECTORES else "FFFFFF"))
    return runs


# ───────────────────────── medidas ─────────────────────────
_metr = {}


def metricas(fuente):
    """(ascendente, altura de mayúscula) por cada 1 px de tamaño."""
    if fuente not in _metr:
        f = ImageFont.truetype(str(FUENTES / FUENTE[fuente][1]), 1000)
        asc, _ = f.getmetrics()
        _metr[fuente] = (asc / 1000, -f.getbbox("H", anchor="ls")[1] / 1000)
    return _metr[fuente]


def ancho_texto(fuente, px, txt, esp=0.0):
    f = ImageFont.truetype(str(FUENTES / FUENTE[fuente][1]), px)
    return f.getlength(txt) + esp * px * len(txt)


def top_por_mayuscula(fuente, px, tope_mayus):
    """Borde de arriba de la caja para que la mayúscula empiece en tope_mayus."""
    asc, cap = metricas(fuente)
    return round(tope_mayus - (asc - cap) * px)


def top_por_base(fuente, px, base):
    """Borde de arriba de la caja para que la línea de apoyo del texto quede en base."""
    return round(base - metricas(fuente)[0] * px)


# ───────────────────────── diseño: reel (vertical) ─────────────────────────
def diseno_reel(dt):
    t = []
    T = lambda **k: t.append(dict(tipo="texto", **k))
    t.append(dict(tipo="imagen", nombre="Logo", archivo="logo", x=258, y=261, w=81, h=82))
    t.append(dict(tipo="rect", nombre="Raya logo", x=361, y=270, w=2, h=66, color="FFFFFF", alfa=0.55))
    for i, (txt, col) in enumerate(((dt["linea1"], "FFFFFF"), (dt["linea2"], CLARO))):
        T(nombre=f"Encabezado {i + 1}", x=386, y=top_por_mayuscula("poppins", 26, 274 + i * 34), w=660, h=40,
          alinear="izq", runs=[dict(t=txt, f="poppins", px=26, col=col, esp=0.30)])
    T(nombre="Título", x=20, y=top_por_mayuscula("cormorant", 160, 585), w=1040, h=210, alinear="centro",
      runs=runs_titulo(" ".join(titulo_en_renglones(dt["titulo"])), 160))
    cx, cy, cw, ch = 71, 1427, 938, 241
    t.append(dict(tipo="imagen", nombre="Tarjeta", archivo="tarjeta", x=cx, y=cy, w=cw, h=ch,
                  caja=dict(radio=36)))
    T(nombre="Dirección", x=cx + 46, y=top_por_mayuscula("cormorant", 50, 1464), w=500, h=66, alinear="izq",
      runs=[dict(t=dt["direccion"], f="cormorant", px=50, col="FFFFFF", it=True),
            dict(t=" · ", f="cormorant", px=50, col=CLARO, it=True),
            dict(t=dt["localidad"], f="cormorant", px=50, col="FFFFFF", it=True)])
    t.append(dict(tipo="rect", nombre="Raya dirección", x=cx + 46, y=1527, w=110, h=2, color="FFFFFF", alfa=0.7))
    T(nombre="Precio", x=cx + 44, y=top_por_mayuscula("gilroy", 86, 1561), w=500, h=110, alinear="izq",
      runs=[dict(t=dt["moneda"] + " ", f="gilroy_l", px=46, col="DDE2EA"),
            dict(t=dt["precio"], f="gilroy", px=86, col="FFFFFF")])
    t.append(dict(tipo="rect", nombre="Raya central", x=621, y=1458, w=2, h=180, color="FFFFFF", alfa=0.45))
    for i, (num, sup, lab) in enumerate(dt["stats"]):
        base = 1514 + i * 48
        T(nombre=f"Dato {i + 1} número", x=640, y=top_por_base("gilroy", 42, base), w=142, h=56, alinear="der",
          runs=[dict(t=num, f="gilroy", px=42, col="FFFFFF")] +
          ([dict(t=sup, f="gilroy", px=20, col="FFFFFF", sup=True)] if sup else []))
        T(nombre=f"Dato {i + 1} texto", x=795, y=top_por_base("poppins", 19, base), w=200, h=30, alinear="izq",
          runs=[dict(t=lab, f="poppins", px=19, col="FFFFFF", esp=0.25)])
    return t


def sombra_reel(W, H):
    col = []
    for y in range(H):
        if y < 380:
            a = 0.80 - 0.15 * y / 380
        elif y < 820:
            a = 0.65 * (1 - (y - 380) / 440) ** 1.6
        elif y < 1250:
            a = 0.0
        else:
            a = 0.55 * ((y - 1250) / (H - 1250)) ** 1.3
        col.append(min(1, a + 0.20))                         # +0.20: tinte azul general
    capa = Image.new("RGBA", (W, H), AZUL + (0,))
    m = Image.new("L", (1, H))
    m.putdata([round(255 * a) for a in col])
    capa.putalpha(m.resize((W, H)))
    return capa


# ───────────────────────── diseño: fotos (horizontal) ─────────────────────────
X0, CW = 935, 470                                # columna de datos
CX = X0 + CW / 2


def diseno_fotos(dt):
    t = []
    T = lambda **k: t.append(dict(tipo="texto", **k))
    col = lambda nombre, base, fuente, px, runs, h: T(nombre=nombre, x=X0 - 15, y=top_por_base(fuente, px, base),
                                                      w=CW + 30, h=h, alinear="centro", runs=runs)
    t.append(dict(tipo="imagen", nombre="Logo", archivo="logo", x=round(CX - 31.5), y=152, w=63, h=64))
    # "—— CASA EN VENTA ——"
    k = dt["linea1"]
    kw = ancho_texto("poppins", 22, k, 0.30)
    col("Encabezado", 253, "poppins", 22, [dict(t=k, f="poppins", px=22, col="FFFFFF", esp=0.30)], 36)
    for lado, x in (("izq", CX - kw / 2 - 20 - 70), ("der", CX + kw / 2 - 0.30 * 22 + 20)):
        t.append(dict(tipo="rect", nombre=f"Raya encabezado {lado}", x=round(x), y=252, w=70, h=2,
                      color="FFFFFF", alfa=0.7))
    # Título en dos renglones
    for i, ren in enumerate(titulo_en_renglones(dt["titulo"])[:2]):
        col(f"Título renglón {i + 1}", 354 + i * 87.4, "cormorant", 92, runs_titulo(ren, 92), 120)
    col("Dirección", 508, "cormorant", 42,
        [dict(t=dt["direccion"], f="cormorant", px=42, col="FFFFFF", it=True),
         dict(t=" · ", f="cormorant", px=42, col=CLARO, it=True),
         dict(t=dt["localidad"], f="cormorant", px=42, col="FFFFFF", it=True)], 56)
    t.append(dict(tipo="rect", nombre="Raya dirección", x=round(CX - 60), y=534, w=120, h=2, color="FFFFFF", alfa=0.6))
    col("Precio", 629, "gilroy", 90, [dict(t=dt["moneda"] + " ", f="gilroy_l", px=46, col=CLARO),
                                     dict(t=dt["precio"], f="gilroy", px=90, col="FFFFFF")], 115)
    # Tres tarjetitas
    for i, (num, sup, lab) in enumerate(dt["stats"]):
        x = X0 + i * 161
        t.append(dict(tipo="imagen", nombre=f"Tarjetita {i + 1}", archivo="tarjetita", x=x, y=672, w=148, h=98,
                      caja=dict(radio=26)))
        T(nombre=f"Dato {i + 1} número", x=x, y=top_por_base("gilroy", 44, 724), w=148, h=58, alinear="centro",
          runs=[dict(t=num, f="gilroy", px=44, col="FFFFFF")] +
          ([dict(t=sup, f="gilroy", px=20, col="FFFFFF", sup=True)] if sup else []))
        T(nombre=f"Dato {i + 1} texto", x=x, y=top_por_base("poppins", 13, 752), w=148, h=22, alinear="centro",
          runs=[dict(t=lab, f="poppins", px=13, col="FFFFFF", esp=0.18)])
    # Etiquetas con tilde (píldoras)
    for i, et in enumerate(dt["etiquetas"]):
        y = 792 + i * 70
        w = round(2 + 10 + 36 + 14 + ancho_texto("poppins", 22, et) + 22 + 2)
        x = round(CX - w / 2)
        t.append(dict(tipo="rect", nombre=f"Etiqueta {i + 1} fondo", x=x, y=y, w=w, h=56, color="172844", alfa=0.78,
                      radio=28, borde=dict(color=CLARO, alfa=0.45, px=2)))
        t.append(dict(tipo="imagen", nombre=f"Etiqueta {i + 1} tilde", archivo="tilde", x=x + 12, y=y + 10, w=36, h=36))
        T(nombre=f"Etiqueta {i + 1} texto", x=x + 62, y=top_por_base("poppins", 22, y + 28), w=w - 62 + 40, h=34,
          alinear="izq", runs=[dict(t=et, f="poppins", px=22, col="FFFFFF")])
    return t


def sombra_fotos(W, H):
    """Oscurece la derecha (columna de datos) y un poco abajo."""
    pts = [(0.00, (19, 33, 57), 0.94), (0.30, AZUL, 0.86), (0.44, AZUL, 0.35), (0.56, AZUL, 0.0), (1.0, AZUL, 0.0)]
    capa = Image.new("RGBA", (W, H))
    px = capa.load()
    fila = []
    for x in range(W):
        d = (W - x) / W                                      # 0 en el borde derecho
        for (d0, c0, a0), (d1, c1, a1) in zip(pts, pts[1:]):
            if d0 <= d <= d1:
                k = (d - d0) / (d1 - d0)
                fila.append(tuple(round(c0[i] + (c1[i] - c0[i]) * k) for i in range(3)) + (a0 + (a1 - a0) * k,))
                break
    for y in range(H):
        ab = 0.45 * (y - 880) / 200 if y > 880 else 0.0      # oscurecido de abajo
        for x in range(W):
            r, g, b, a = fila[x]
            tot = a + ab * (1 - a)
            if tot:
                r = round((r * a + AZUL[0] * ab * (1 - a)) / tot)
                g = round((g * a + AZUL[1] * ab * (1 - a)) / tot)
                b = round((b * a + AZUL[2] * ab * (1 - a)) / tot)
            px[x, y] = (r, g, b, round(255 * tot))
    return capa


# ───────────────────────── diseño: vertical con precio grande ─────────────────────────
def diseno_vertical(dt):
    t = []
    T = lambda **k: t.append(dict(tipo="texto", **k))
    # Píldora blanca: "CASA EN VENTA  ·  LOCALIDAD"
    kick = f'{dt["linea1"]}  ·  {dt["localidad"].upper()}'
    kw = ancho_texto("poppins", 27, kick, 0.30) - 0.30 * 27
    pw = round(kw + 56)
    t.append(dict(tipo="rect", nombre="Píldora", x=round(540 - pw / 2), y=300, w=pw, h=66, color="FFFFFF",
                  alfa=0.96, radio=33))
    T(nombre="Encabezado", x=round(540 - pw / 2) - 20, y=top_por_base("poppins", 27, 341), w=pw + 40, h=40,
      alinear="centro", runs=[dict(t=kick, f="poppins", px=27, col="172844", esp=0.30)])
    # Precio (USD más chico y levantado)
    T(nombre="Precio", x=0, y=top_por_base("gilroy", 156, 504), w=1080, h=200, alinear="centro",
      runs=[dict(t=dt["moneda"] + " ", f="gilroy_l", px=75, col=CLARO, sube=42 / 75),
            dict(t=dt["precio"], f="gilroy", px=156, col="FFFFFF")])
    T(nombre="Dirección", x=40, y=top_por_base("cormorant", 76, 625), w=1000, h=100, alinear="centro",
      runs=[dict(t=dt["direccion"], f="cormorant", px=76, col="FFFFFF", it=True)])
    t.append(dict(tipo="rect", nombre="Raya dirección", x=480, y=662, w=120, h=2, color="FFFFFF", alfa=0.75))
    # Tarjeta de datos
    t.append(dict(tipo="imagen", nombre="Tarjeta", archivo="tarjeta_v", x=80, y=1130, w=860, h=369,
                  caja=dict(radio=44)))
    centros = [243, 510, 777]
    for i, (num, sup, lab) in enumerate(dt["stats_v"]):
        c = centros[i] if len(dt["stats_v"]) == 3 else 80 + 860 * (i + 0.5) / len(dt["stats_v"])
        T(nombre=f"Dato {i + 1} número", x=round(c - 133), y=top_por_base("gilroy", 77, 1222), w=266, h=100,
          alinear="centro", runs=[dict(t=num, f="gilroy", px=77, col="FFFFFF")] +
          ([dict(t=" " + sup, f="gilroy", px=26, col="FFFFFF", sube=32 / 26)] if sup else []))
        T(nombre=f"Dato {i + 1} texto", x=round(c - 133), y=top_por_base("poppins", 20, 1266), w=266, h=32,
          alinear="centro", runs=[dict(t=lab, f="poppins", px=20, col=CLARO, esp=0.25)])
    for i, x in enumerate((375, 643)):
        t.append(dict(tipo="rect", nombre=f"Raya datos {i + 1}", x=x, y=1168, w=2, h=100, color="FFFFFF", alfa=0.3))
    for i, y in enumerate((1295, 1385)):
        t.append(dict(tipo="rect", nombre=f"Raya tarjeta {i + 1}", x=150, y=y, w=720, h=2, color="FFFFFF", alfa=0.2))
    # Rasgos: "Pileta · Quincho con parrilla…" (se achica si no entra)
    partes = dt["rasgos"].split(" · ")
    px_r = min(40, round(40 * 740 / max(1, ancho_texto("cormorant", 40, dt["rasgos"]))))
    runs = []
    for i, p in enumerate(partes):
        if i:
            runs.append(dict(t=" · ", f="cormorant", px=px_r, col=CLARO, it=True))
        runs.append(dict(t=p, f="cormorant", px=px_r, col="FFFFFF", it=True))
    T(nombre="Rasgos", x=100, y=top_por_base("cormorant", px_r, 1353), w=820, h=60, alinear="centro", runs=runs)
    # Etiquetas con tilde (sin fondo): texto en Gilroy y, si hay, detalle abajo en cursiva
    anchos = []
    for txt, sub in dt["etiquetas_v"]:
        anchos.append(40 + 19 + max(ancho_texto("gilroy", 30, txt), ancho_texto("cormorant", 27, sub) if sub else 0))
    x = 510 - (sum(anchos) + 36 * (len(anchos) - 1)) / 2
    for i, ((txt, sub), aw) in enumerate(zip(dt["etiquetas_v"], anchos)):
        x0 = round(x)
        t.append(dict(tipo="imagen", nombre=f"Etiqueta {i + 1} tilde", archivo="tilde", x=x0, y=1420, w=40, h=40))
        T(nombre=f"Etiqueta {i + 1} texto", x=x0 + 58, y=top_por_base("gilroy", 30, 1436 if sub else 1450),
          w=round(aw - 58 + 40), h=42, alinear="izq", runs=[dict(t=txt, f="gilroy", px=30, col="FFFFFF")])
        if sub:
            T(nombre=f"Etiqueta {i + 1} detalle", x=x0 + 59, y=top_por_base("cormorant", 27, 1466),
              w=round(aw - 58 + 40), h=38, alinear="izq",
              runs=[dict(t=sub, f="cormorant", px=27, col=CLARO, it=True)])
        x += aw + 36
    t.append(dict(tipo="imagen", nombre="Logo", archivo="logo", x=503, y=1567, w=74, h=75))
    return t


def sombra_vertical(W, H):
    """Oscurece arriba (para la píldora y el precio) y funde la foto en azul hacia abajo."""
    filas = []
    for y in range(H):
        if y < 360:                                          # arriba de la foto: fondo liso
            a, c = 0.0, AZUL
        elif y < 850:                                        # funde el borde de arriba de la foto
            suave = lambda k: (1 - math.cos(math.pi * min(1, max(0, k)))) / 2
            if y < 380:
                a = 1.0
            elif y < 650:
                a = 1.0 - 0.62 * suave((y - 380) / 270)
            else:
                a = 0.38 - 0.30 * suave((y - 650) / 200)
            c = (46, 68, 104)
        elif y < 1150:
            a, c = 0.08, (46, 68, 104)
        elif y < 1480:
            k = (y - 1150) / 330
            a, c = 0.08 + 0.92 * k ** 1.2, (37, 50, 66)
        else:
            k = (y - 1480) / (H - 1480)
            a, c = 1.0, tuple(round(v0 + (v1 - v0) * k) for v0, v1 in zip((37, 50, 66), (26, 43, 67)))
        filas.append(c + (round(255 * a),))
    col = Image.new("RGBA", (1, H))
    col.putdata(filas)
    return col.resize((W, H))


FORMATOS = {
    "reel":  dict(W=1080, H=1920, diseno=diseno_reel, sombra=sombra_reel,
                  plantilla="Portada reel - plantilla Canva.pptx", ejemplo="Portada Canva - reel.pptx",
                  aviso=("ARRASTRÁ ACÁ ENCIMA", "LA FOTO DEL VIDEO"), zona=(170, 980, 910, 1180)),
    "fotos": dict(W=1440, H=1080, diseno=diseno_fotos, sombra=sombra_fotos,
                  plantilla="Portada fotos - plantilla Canva.pptx", ejemplo="Portada Canva - fotos.pptx",
                  aviso=("ARRASTRÁ ACÁ ENCIMA", "LA FOTO DE LA CASA"), zona=(120, 440, 760, 640)),
    "vertical": dict(W=1080, H=1920, diseno=diseno_vertical, sombra=sombra_vertical,
                     foto=(0, 360, 1080, 1152), fondo="2E4468",   # foto en el medio, fondo azul
                     plantilla="Portada vertical - plantilla Canva.pptx", ejemplo="Portada Canva - vertical.pptx",
                     aviso=("ARRASTRÁ ACÁ ENCIMA", "LA FOTO DE LA CASA"), zona=(170, 330, 910, 530)),
}


# ───────────────────────── imágenes sueltas ─────────────────────────
def buscar_chrome():
    cands = [shutil.which("chrome"), shutil.which("msedge")]
    for var in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        base = os.environ.get(var)
        if base:
            cands += [Path(base) / "Google/Chrome/Application/chrome.exe",
                      Path(base) / "Microsoft/Edge/Application/msedge.exe"]
    for c in cands:
        if c and Path(c).exists():
            return str(c)
    sys.exit("No encontré Chrome ni Edge para dibujar el logo y la vista previa.")


def captura(html_path, png, w, h, transparente=False):
    args = [buscar_chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--force-device-scale-factor=1", f"--window-size={w},{h}", f"--screenshot={png}"]
    if transparente:
        args.append("--default-background-color=00000000")
    subprocess.run(args + [Path(html_path).as_uri()], check=True, capture_output=True)


def pieza_logo(dst):
    html = dst.with_suffix(".html")
    html.write_text(f'<html><body style="margin:0;background:transparent">'
                    f'<img src="{LOGO_SVG.as_uri()}" style="width:405px;height:410px;display:block"></body></html>',
                    encoding="utf-8")
    captura(html, dst, 405, 410, transparente=True)
    html.unlink()


def pieza_caja(dst, w, h, radio, s=3):
    """Caja azul semitransparente con borde gris (dibujada a 3x para bordes suaves)."""
    W3, H3 = w * s, h * s
    grad = Image.new("RGBA", (W3, H3))
    px = grad.load()
    for y in range(H3):
        for x in range(W3):
            k = min(1, (x / W3 * 0.35 + y / H3 * 0.65))
            r, g, b = (round(AZUL[i] + (AZUL_OSC[i] - AZUL[i]) * k) for i in range(3))
            px[x, y] = (r, g, b, round(255 * (0.82 + 0.06 * k)))
    mask = Image.new("L", (W3, H3), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W3 - 1, H3 - 1], radio * s, fill=255)
    out = Image.new("RGBA", (W3, H3), (0, 0, 0, 0))
    out.paste(grad, (0, 0), mask)
    ImageDraw.Draw(out).rounded_rectangle([s, s, W3 - 1 - s, H3 - 1 - s], radio * s - s,
                                          outline=(130, 132, 138, 220), width=2 * s)
    out.resize((w, h), Image.LANCZOS).save(dst)


def pieza_tilde(dst, lado=36, s=8):
    """Círculo blanco con tilde azul."""
    L = lado * s
    im = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, L - 1, L - 1], fill=(255, 255, 255, 255))
    esc = (lado * 24 / 36) / 24 * s                           # el tilde ocupa 24 de 36 px
    off = (lado - 24) / 2 * s
    pts = [(off + x * esc, off + y * esc) for x, y in ((5, 12.5), (9.5, 17), (19, 7.5))]
    ancho = round(3.2 * esc)
    d.line(pts, fill=AZUL + (255,), width=ancho, joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - ancho / 2, y - ancho / 2, x + ancho / 2, y + ancho / 2], fill=AZUL + (255,))
    im.resize((lado * 3, lado * 3), Image.LANCZOS).save(dst)


def pieza_foto(dst, W, H, foto=None, aviso=(), zona=None, encuadre=0.5):
    if foto:                                      # recorta al tamaño sin deformar
        im = Image.open(foto).convert("RGB")
        k = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        l, t = round((im.width - W) * encuadre), (im.height - H) // 2
        im.crop((l, t, l + W, t + H)).save(dst, quality=92)
        return
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(round(96 - 50 * k), round(108 - 50 * k), round(128 - 50 * k)))
    f = ImageFont.truetype(str(FUENTES / FUENTE["poppins"][1]), 34)
    x0, y0, x1, y1 = zona
    cy = (y0 + y1) / 2
    for i, linea in enumerate(aviso):
        d.text(((x0 + x1) / 2, cy + (i - (len(aviso) - 1) / 2) * 56), linea, font=f, fill=(225, 230, 238), anchor="mm")
    d.rounded_rectangle(zona, 30, outline=(225, 230, 238), width=3)
    im.save(dst, quality=92)


# ───────────────────────── PowerPoint ─────────────────────────
def emu(px):
    return Emu(round(px * EMU_PX))


def _alfa(color_parent, alfa):
    clr = color_parent.find(qn("a:solidFill"))[0]
    clr.append(clr.makeelement(qn("a:alpha"), {"val": str(round(alfa * 100000))}))


def armar_pptx(piezas, archivos, salida, W, H, fr, fondo):
    prs = Presentation()
    prs.slide_width, prs.slide_height = emu(W), emu(H)
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    sl.background.fill.solid()
    sl.background.fill.fore_color.rgb = RGBColor.from_string(fondo)
    sl.shapes.add_picture(str(archivos["foto"]), *(emu(v) for v in fr)).name = "Foto de fondo"
    sl.shapes.add_picture(str(archivos["sombra"]), 0, 0, emu(W), emu(H)).name = "Sombra"
    for p in piezas:
        if p["tipo"] == "imagen":
            sl.shapes.add_picture(str(archivos[p["archivo"]]), emu(p["x"]), emu(p["y"]),
                                  emu(p["w"]), emu(p["h"])).name = p["nombre"]
        elif p["tipo"] == "rect":
            forma = MSO_SHAPE.ROUNDED_RECTANGLE if p.get("radio") else MSO_SHAPE.RECTANGLE
            s = sl.shapes.add_shape(forma, emu(p["x"]), emu(p["y"]), emu(p["w"]), emu(p["h"]))
            s.name = p["nombre"]
            if p.get("radio"):
                s.adjustments[0] = min(0.5, p["radio"] / min(p["w"], p["h"]))
            s.fill.solid()
            s.fill.fore_color.rgb = RGBColor.from_string(p["color"])
            _alfa(s.fill._xPr, p["alfa"])
            if p.get("borde"):
                b = p["borde"]
                s.line.color.rgb = RGBColor.from_string(b["color"])
                s.line.width = Pt(b["px"] * 0.75)
                _alfa(s.line._get_or_add_ln(), b["alfa"])
            else:
                s.line.fill.background()
            s.shadow.inherit = False
        else:
            tb = sl.shapes.add_textbox(emu(p["x"]), emu(p["y"]), emu(p["w"]), emu(p["h"]))
            tb.name = p["nombre"]
            tf = tb.text_frame
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.TOP
            par = tf.paragraphs[0]
            par.alignment = {"izq": PP_ALIGN.LEFT, "centro": PP_ALIGN.CENTER, "der": PP_ALIGN.RIGHT}[p["alinear"]]
            for r in p["runs"]:
                run = par.add_run()
                run.text = r["t"]
                fnt = run.font
                fnt.name = FUENTE[r["f"]][0]
                fnt.size = Pt(r["px"] * 0.75)
                fnt.italic = bool(r.get("it"))
                fnt.bold = False
                fnt.color.rgb = RGBColor.from_string(r["col"])
                rpr = run._r.get_or_add_rPr()
                if r.get("esp"):
                    rpr.set("spc", str(round(r["esp"] * r["px"] * 0.75 * 100)))
                sube = r.get("sube", 0.6 if r.get("sup") else 0)
                if sube:                                        # texto levantado (m², USD)
                    rpr.set("baseline", str(round(sube * 100000)))
                for tag in ("a:latin", "a:ea", "a:cs"):         # que ningún programa la cambie
                    el = rpr.find(qn(tag))
                    if el is None:
                        el = rpr.makeelement(qn(tag), {})
                        rpr.append(el)
                    el.set("typeface", FUENTE[r["f"]][0])
    prs.save(salida)


# ───────────────────────── vista previa ─────────────────────────
def vista_previa(piezas, archivos, png, W, H, fr, fondo):
    css_f = "".join(f'@font-face{{font-family:"{k}";src:url("{(FUENTES / v[1]).as_uri()}");}}'
                    for k, v in FUENTE.items())
    h = [f'<html><head><meta charset="utf-8"><style>{css_f}*{{margin:0;padding:0;box-sizing:border-box}}'
         f'body{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:#{fondo}}}'
         f'.a{{position:absolute;line-height:normal;white-space:nowrap}}</style></head><body>',
         f'<img class="a" src="{archivos["foto"].as_uri()}" '
         f'style="left:{fr[0]}px;top:{fr[1]}px;width:{fr[2]}px;height:{fr[3]}px">',
         f'<img class="a" src="{archivos["sombra"].as_uri()}" style="left:0;top:0;width:{W}px;height:{H}px">']
    rgba = lambda c, a: f"rgba({int(c[0:2], 16)},{int(c[2:4], 16)},{int(c[4:6], 16)},{a})"
    for p in piezas:
        pos = f'left:{p["x"]}px;top:{p["y"]}px;width:{p["w"]}px;height:{p["h"]}px'
        if p["tipo"] == "imagen":
            h.append(f'<img class="a" src="{archivos[p["archivo"]].as_uri()}" style="{pos}">')
        elif p["tipo"] == "rect":
            b = p.get("borde")
            borde = f'border:{b["px"]}px solid {rgba(b["color"], b["alfa"])};' if b else ""
            h.append(f'<div class="a" style="{pos};background:{rgba(p["color"], p["alfa"])};'
                     f'border-radius:{p.get("radio", 0)}px;{borde}"></div>')
        else:
            al = {"izq": "left", "centro": "center", "der": "right"}[p["alinear"]]
            sp = "".join(
                f'<span style="font-family:{r["f"]};font-size:{r["px"]}px;color:#{r["col"]};font-weight:400;'
                f'font-style:{"italic" if r.get("it") else "normal"};letter-spacing:{r.get("esp", 0)}em;'
                f'vertical-align:{r.get("sube", 0.6 if r.get("sup") else 0)}em;">'
                f'{r["t"].replace(" ", "&nbsp;")}</span>'
                for r in p["runs"])
            h.append(f'<div class="a" style="{pos};text-align:{al}">{sp}</div>')
    h.append("</body></html>")
    f = Path(tempfile.mkdtemp()) / "vista.html"
    f.write_text("".join(h), encoding="utf-8")
    captura(f, png, W, H)


# ───────────────────────── principal ─────────────────────────
def armar(formato, dt, salida, foto=None, encuadre=0.5):
    F = FORMATOS[formato]
    W, H = F["W"], F["H"]
    fr = F.get("foto", (0, 0, W, H))
    piezas = F["diseno"](dt)
    tmp = Path(tempfile.mkdtemp())
    archivos = {k: tmp / f"{k}.png" for k in ("logo", "sombra", "tilde")}
    archivos["foto"] = tmp / "foto.jpg"
    pieza_logo(archivos["logo"])
    F["sombra"](W, H).save(archivos["sombra"])
    pieza_tilde(archivos["tilde"])
    for p in piezas:                                       # cajas azules (tarjeta / tarjetitas)
        if p.get("caja") and p["archivo"] not in archivos:
            archivos[p["archivo"]] = tmp / f'{p["archivo"]}.png'
            pieza_caja(archivos[p["archivo"]], p["w"], p["h"], p["caja"]["radio"])
    pieza_foto(archivos["foto"], fr[2], fr[3], foto, F["aviso"], F["zona"], encuadre)
    fondo = F.get("fondo", "172844")
    armar_pptx(piezas, archivos, salida, W, H, fr, fondo)
    prev = salida.with_name(salida.stem + " - vista previa.png")
    vista_previa(piezas, archivos, prev, W, H, fr, fondo)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"Listo:\n  {salida}\n  {prev}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--formato", choices=list(FORMATOS) + ["todos"], default="todos")
    ap.add_argument("--propiedad", help="carpeta de la propiedad (con propiedad.json)")
    ap.add_argument("--titulo")
    ap.add_argument("--linea2")
    ap.add_argument("--rasgos", help='portada vertical: "Pileta · Quincho con parrilla"')
    ap.add_argument("--foto", help="imagen de fondo (cuadro del video o foto de la casa)")
    ap.add_argument("--encuadre", type=float, default=0.5,
                    help="qué parte de la foto se ve de costado: 0 = izquierda, 0.5 = centro, 1 = derecha")
    a = ap.parse_args()

    formatos = list(FORMATOS) if a.formato == "todos" else [a.formato]
    for fmt in formatos:
        if a.propiedad:
            carpeta = Path(a.propiedad)
            if not carpeta.is_absolute():
                carpeta = (Path.cwd() / carpeta) if (Path.cwd() / carpeta).exists() else RAIZ / carpeta
            dt = datos_propiedad(carpeta, a.titulo, a.linea2)
            salida = carpeta / FORMATOS[fmt]["ejemplo"]
        else:
            dt = datos_genericos()
            if a.titulo:
                dt["titulo"] = a.titulo
            if a.linea2:
                dt["linea2"] = a.linea2
            salida = AQUI / FORMATOS[fmt]["plantilla"]
        if a.rasgos:
            dt["rasgos"] = a.rasgos
        armar(fmt, dt, salida, a.foto, a.encuadre)


if __name__ == "__main__":
    main()
