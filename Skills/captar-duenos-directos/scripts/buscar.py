#!/usr/bin/env python3
"""Busca avisos de VENTA publicados por dueño directo en portales inmobiliarios
(Rosario y alrededores) y arma los candidatos para cargar al CRM de Notion.

Portales que lee este script directamente: Zonaprop y MercadoLibre.
Argenprop se lee desde el navegador (ver argenprop.js) y se suma con --sumar.

Uso:
  python buscar.py buscar [--localidades rosario,funes,roldan] [--tipos casa,departamento]
                          [--portales zonaprop,mercadolibre] [--precio-min N] [--precio-max N]
                          [--dorm-min N] [--dias N] [--con-telefono] [--max-paginas N]
                          [--sumar argenprop.json ...] [--excluir ya_en_crm.txt] [--nombre "texto"]
  python buscar.py registrar "<carpeta de la búsqueda>"   # después de cargar en Notion

Escribe en {AG}/Dueños directos/<AAAA-MM-DD HHMM nombre>/:
  candidatos.json   todos los avisos nuevos, con alertas
  para_notion.json  las filas listas para el CRM (las que no tienen alertas graves)
  resumen.md        tabla para revisar antes de cargar
Solo usa la biblioteca estándar de Python.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import html as htmlmod
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SKILL = Path(__file__).resolve().parent.parent
AG = SKILL.parent.parent
WS = AG / "Dueños directos"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
PAUSA = 1.5  # segundos entre páginas, para no cargar a los portales

# ------------------------------------------------------------------ catálogos
LOCALIDADES = {  # clave: (nombre lindo, slug zonaprop, slug mercadolibre)
    "rosario": ("Rosario", "rosario", "rosario"),
    "funes": ("Funes", "funes", "funes"),
    "roldan": ("Roldán", "roldan", "roldan"),
    "granadero-baigorria": ("Granadero Baigorria", "granadero-baigorria", "granadero-baigorria"),
    "perez": ("Pérez", "perez", "perez"),
    "ibarlucea": ("Ibarlucea", "ibarlucea", "ibarlucea"),
    "villa-gobernador-galvez": ("Villa Gobernador Gálvez", "villa-gobernador-galvez", "villa-gobernador-galvez"),
    "capitan-bermudez": ("Capitán Bermúdez", "capitan-bermudez", "capitan-bermudez"),
    "pueblo-esther": ("Pueblo Esther", "pueblo-esther", "pueblo-esther"),
    "alvear": ("Alvear", "alvear", "alvear"),
    "soldini": ("Soldini", "soldini", "soldini"),
    "zavalla": ("Zavalla", "zavalla", "zavalla"),
    "puerto-general-san-martin": ("Puerto General San Martín", "puerto-general-san-martin", "puerto-general-san-martin"),
    "fray-luis-beltran": ("Fray Luis Beltrán", "fray-luis-beltran", "fray-luis-beltran"),
}
GRUPOS = {
    "alrededores": ["rosario", "funes", "roldan", "granadero-baigorria", "perez", "ibarlucea",
                    "villa-gobernador-galvez", "capitan-bermudez", "pueblo-esther", "alvear",
                    "soldini", "zavalla", "puerto-general-san-martin", "fray-luis-beltran"],
    "principales": ["rosario", "funes", "roldan"],
}
# clave: (slug zonaprop, slug mercadolibre, palabra para el mensaje, género del artículo)
TIPOS = {
    "todos": ("inmuebles", "", "propiedad", "f"),
    "casa": ("casas", "casas", "casa", "f"),
    "departamento": ("departamentos", "departamentos", "departamento", "m"),
    "ph": ("ph", "ph", "PH", "m"),
    "terreno": ("terrenos", "terrenos-lotes", "terreno", "m"),
    "local": ("locales-comerciales", "locales", "local", "m"),
    "oficina": ("oficinas-comerciales", "oficinas", "oficina", "f"),
    "cochera": ("cocheras", "cocheras", "cochera", "f"),
    "quinta": ("quintas-vacacionales", "quintas", "quinta", "f"),
    "galpon": ("bodegas-galpones", "galpones-depositos-y-edificios", "galpón", "m"),
    "campo": ("campos", "campos", "campo", "m"),
}
TIPO_POR_TEXTO = [  # para adivinar el tipo de un aviso
    (r"\bph\b", "ph"), (r"duplex|dúplex", "casa"), (r"casa|chalet|vivienda", "casa"),
    (r"departamento|depto|monoambiente", "departamento"),
    (r"terreno|lote", "terreno"), (r"local", "local"), (r"oficina", "oficina"),
    (r"cochera|garage", "cochera"), (r"quinta", "quinta"), (r"galp[oó]n|dep[oó]sito", "galpon"),
    (r"campo", "campo"),
]
# lo que más luce en video: (patrón en la descripción, texto, género)
GANCHOS = [
    (r"pileta|piscina", "La pileta", "f"), (r"parque", "El parque", "m"),
    (r"jard[ií]n", "El jardín", "m"), (r"galer[ií]a", "La galería", "f"),
    (r"quincho", "El quincho", "m"), (r"terraza", "La terraza", "f"),
    (r"vista al r[ií]o|vista abierta|vista panor", "La vista", "f"),
    (r"balc[oó]n", "El balcón", "m"), (r"parrill", "El sector de parrilla", "m"),
]
# señales de que no es un dueño (inmobiliaria, corredor o desarrolladora)
SENALES_INMOBILIARIA = [
    r"matr[ií]cula", r"\bmat\.?\s*n?[º°]?\s*\d", r"c\.?o\.?c\.?i\.?r", r"cmcpsf",
    r"corredor(a)? (inmobiliari|public|matriculad)",
    r"colegio de corredores", r"honorarios", r"\binmobiliaria\b(?!.{0,15}(no|sin))",
    r"desarrolladora", r"fideicomiso", r"preventa", r"en pozo", r"constructora", r"\bconstruye\b",
    r"tenemos construid", r"nuestras referencias",
]
NO_INMUEBLE = (r"fondo de comercio|llave de negocio|venta de negocio|negocio en marcha|minimarket|"
               r"autoservicio|kiosco|verduleria|heladeria|cafeteria|almacen en funcionamiento|clientela")
# el nombre de quien publica delata a una inmobiliaria
PUBLICADOR_INMOBILIARIA = r"inmobiliari|corredor|propiedades|\bprops?\b|bienes raices|negocios inmob|real estate|broker"
SIN_COMISION = r"sin comisi[oó]n|sin intermediarios|due[ñn]o vende|due[ñn]o directo"
NO_ES_NOMBRE = r"due[nñ]o|directo|vende|particular|propietari|inmob|propiedad|bienes|negocio|group|grupo|real|estate|s\.?a\.?$|srl|construc|desarroll|\d|@"

# ------------------------------------------------------------------ utilidades


def sin_tildes(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn").lower()


def bajar(url: str) -> str:
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "es-AR,es;q=0.9",
        "Accept": "text/html,application/xhtml+xml", "Accept-Encoding": "gzip"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
            if r.headers.get("Content-Encoding") == "gzip":
                data = gzip.decompress(data)
            final = r.geturl()
            if r.status != 200:
                raise RuntimeError(f"HTTP {r.status}")
    except urllib.error.HTTPError as e:
        if e.code in (403, 429, 202):
            raise RuntimeError(f"el portal frenó la descarga (HTTP {e.code}): probá más tarde o desde el navegador")
        if e.code == 404:
            return ""
        raise
    if final.rstrip("/") != url.rstrip("/") and "pagina-" in url and "pagina-" not in final:
        return ""  # Zonaprop redirige a la página 1 cuando te pasás
    return data.decode("utf-8", errors="replace")


def telefono(raw: str | None) -> str:
    """Normaliza a +549AAAXXXXXXX (formato que usa WhatsApp)."""
    d = re.sub(r"\D", "", raw or "")
    if not d:
        return ""
    if d.startswith("54"):
        d = d[2:]
    if d.startswith("9"):
        d = d[1:]
    if d.startswith("0"):
        d = d[1:]
    # 341 15 xxxxxxx -> 341 xxxxxxx
    m = re.match(r"^(\d{2,4})15(\d{6,8})$", d)
    if m and len(m.group(1) + m.group(2)) == 10:
        d = m.group(1) + m.group(2)
    if len(d) == 7:  # sin característica: asumimos Rosario
        d = "341" + d
    if len(d) != 10 or len(set(d[-7:])) <= 2:  # 3410000000, 3411111111…: de relleno
        return ""
    return "+549" + d


def tel_clave(t: str) -> str:
    return re.sub(r"\D", "", t or "")[-10:]


def tels_en_texto(txt: str) -> list[str]:
    out = []
    for m in re.finditer(r"(?:\+?54\s?9?\s?)?(?:0?341|0?3402|0?3401)[\s.\-]*(?:15)?[\s.\-]*\d{3}[\s.\-]*\d{4}|\b15[\s.\-]*\d{3}[\s.\-]*\d{4}\b", txt or ""):
        t = telefono(m.group(0))
        if t and t not in out:
            out.append(t)
    return out


def num(x):
    try:
        return float(str(x).replace(".", "").replace(",", "."))
    except Exception:
        return None


def link_clave(u: str) -> str:
    u = (u or "").split("#")[0].split("?")[0].rstrip("/").lower()
    m = re.search(r"(mla-?\d{8,})", u)
    if m:
        return m.group(1).replace("-", "")
    m = re.search(r"-(\d{7,9})(?:\.html)?$", u)
    return m.group(1) if m else u


def json_tras(html: str, marca: str):
    i = html.find(marca)
    if i < 0:
        return None
    i = html.find("{", i)
    obj, _ = json.JSONDecoder().raw_decode(html[i:])
    return obj


# ------------------------------------------------------------------ Zonaprop


def zonaprop(loc: str, tipo: str, max_paginas: int, log) -> list[dict]:
    nombre_loc, slug, _ = LOCALIDADES[loc]
    base = f"https://www.zonaprop.com.ar/{TIPOS[tipo][0]}-venta-{slug}-dueno-directo"
    out, vistos = [], set()
    for pag in range(1, max_paginas + 1):
        url = base + (".html" if pag == 1 else f"-pagina-{pag}.html")
        html = bajar(url)
        if not html:
            break
        estado = json_tras(html, "window.__PRELOADED_STATE__")
        if not estado:
            log(f"  Zonaprop {nombre_loc}: no encontré los datos en la página (¿cambió el sitio?)")
            break
        avisos = estado.get("listStore", {}).get("listPostings") or []
        nuevos = [a for a in avisos if a.get("postingId") not in vistos]
        if not nuevos:
            break
        for a in nuevos:
            vistos.add(a.get("postingId"))
            out.append(zp_normalizar(a, nombre_loc))
        paging = estado.get("listStore", {}).get("paging") or {}
        if pag == 1:
            log(f"  Zonaprop · {nombre_loc} · {tipo}: {paging.get('total', '?')} avisos")
        if paging.get("lastPage") or pag >= (paging.get("totalPages") or 99):
            break
        time.sleep(PAUSA)
    return out


def zp_normalizar(a: dict, loc_busqueda: str) -> dict:
    feats = {f.get("label", "").lower(): f.get("value") for f in (a.get("mainFeatures") or {}).values()}

    def feat(*claves):
        for k in claves:
            if feats.get(k) not in (None, ""):
                return num(feats[k])
        return None
    precio, moneda = None, ""
    for op in a.get("priceOperationTypes") or []:
        if (op.get("operationType") or {}).get("name") == "Venta" and op.get("prices"):
            precio, moneda = op["prices"][0].get("amount"), op["prices"][0].get("currency", "")
    pl = a.get("postingLocation") or {}
    niveles, n = {}, (pl.get("location") or {})
    while n:
        niveles[n.get("label")] = n.get("name")
        n = n.get("parent")
    pub = a.get("publisher") or {}
    flags = [f.get("featureId") for f in a.get("flagsFeatures") or []]
    tel_ws = telefono(a.get("whatsApp"))
    tel_pub = telefono(pub.get("mainPhone"))
    return {
        "portal": "Zonaprop",
        "link": "https://www.zonaprop.com.ar" + (a.get("url") or ""),
        "titulo": a.get("title") or a.get("generatedTitle") or "",
        "tipo_portal": (a.get("realEstateType") or {}).get("name", ""),
        "precio": precio, "moneda": moneda,
        "localidad": niveles.get("CIUDAD") or loc_busqueda,
        "barrio": niveles.get("ZONA") if niveles.get("ZONA") != niveles.get("CIUDAD") else "",
        "direccion": ((pl.get("address") or {}).get("name") or "").strip(),
        "m2_total": feat("superficie total"), "m2_cubierta": feat("superficie cubierta"),
        "ambientes": feat("ambientes"), "dormitorios": feat("dormitorios", "dormitorio"),
        "banos": feat("baños", "baño"), "cocheras": feat("cocheras", "cochera"),
        "antiguedad": feat("antigüedad"),
        "telefono": tel_ws or tel_pub,
        "tiene_whatsapp": bool(tel_ws),
        "publicador": (pub.get("name") or "").strip(),
        "publicador_id": pub.get("publisherId") or "",
        "descripcion": re.sub(r"\s+", " ", a.get("descriptionNormalized") or "").strip(),
        "fecha_aviso": (a.get("modified_date") or "")[:10],
        "marca_dueno_directo": "duenoDirecto" in flags,
    }


# ------------------------------------------------------------------ MercadoLibre


def mercadolibre(loc: str, tipo: str, max_paginas: int, log) -> list[dict]:
    nombre_loc, _, slug = LOCALIDADES[loc]
    tslug = TIPOS[tipo][1]
    base = f"https://inmuebles.mercadolibre.com.ar/{tslug + '/' if tslug else ''}venta/santa-fe/{slug}/dueno-directo/"
    out, vistos = [], set()
    for pag in range(max_paginas):
        url = base if pag == 0 else base + f"_Desde_{pag * 48 + 1}_NoIndex_True"
        html = bajar(url)
        if not html:
            break
        cards = []
        for m in re.finditer(r'"polycard":\{', html):
            try:
                obj, _ = json.JSONDecoder().raw_decode(html[m.end() - 1:])
                cards.append(obj)
            except Exception:
                continue
        nuevos = {}
        for c in cards:  # cada aviso aparece más de una vez en la página
            i = (c.get("metadata") or {}).get("id")
            if i and i not in vistos and i not in nuevos:
                nuevos[i] = c
        if not nuevos:
            break
        if pag == 0:
            mt = re.search(r'"total":(\d+)', html)
            log(f"  MercadoLibre · {nombre_loc} · {tipo}: {mt.group(1) if mt else '?'} avisos")
        for c in nuevos.values():
            md = c.get("metadata") or {}
            vistos.add(md.get("id"))
            if not (md.get("category_path") or "").startswith("MLA1459"):
                continue  # no es un inmueble
            out.append(ml_normalizar(c, nombre_loc))
        if len(nuevos) < 40:
            break
        time.sleep(PAUSA)
    return out


def ml_normalizar(c: dict, loc_busqueda: str) -> dict:
    md = c.get("metadata") or {}
    comp = {x.get("type"): x.get(x.get("type")) for x in c.get("components") or []}
    attrs = " | ".join((comp.get("attributes_list") or {}).get("texts") or [])
    precio = ((comp.get("price") or {}).get("current_price") or {})
    ubic = (comp.get("location") or {}).get("text", "")
    partes = [p.strip() for p in ubic.split(",")]

    def a(pat):
        m = re.search(pat, attrs, re.I)
        return num(m.group(1)) if m else None
    return {
        "portal": "MercadoLibre",
        "link": "https://" + (md.get("url") or "").replace("\\u002F", "/"),
        "titulo": (comp.get("title") or {}).get("text", ""),
        "tipo_portal": (comp.get("headline") or {}).get("text", ""),
        "precio": precio.get("value"), "moneda": precio.get("currency", ""),
        "localidad": loc_busqueda,
        "barrio": partes[-3] if len(partes) >= 4 and partes[-3] != loc_busqueda else "",
        "direccion": partes[0] if len(partes) >= 3 else "",
        "m2_total": a(r"(\d+)\s*m² totales"), "m2_cubierta": a(r"(\d+)\s*m² cubiertos"),
        "ambientes": a(r"(\d+)\s*amb"), "dormitorios": a(r"(\d+)\s*dorm"),
        "banos": a(r"(\d+)\s*baño"), "cocheras": None, "antiguedad": None,
        "telefono": "", "tiene_whatsapp": False,
        "publicador": "", "publicador_id": "",
        "descripcion": attrs, "fecha_aviso": "", "marca_dueno_directo": True,
    }


# ------------------------------------------------------------------ Argenprop (viene del navegador)


def argenprop_normalizar(a: dict) -> dict:
    txt = " ".join([a.get("titulo", ""), a.get("caracteristicas", "")])

    def f(pat):
        m = re.search(pat, txt, re.I)
        return num(m.group(1)) if m else None
    precio_txt = a.get("precio", "")
    m = re.search(r"(USD|U\$S|\$)\s*([\d.]+)", precio_txt)
    dire = a.get("direccion", "")
    barrio = dire.split(",")[-1].strip() if "," in dire else ""
    return {
        "portal": "Argenprop", "link": a.get("link", ""), "titulo": a.get("titulo", ""),
        "tipo_portal": "", "precio": num(m.group(2)) if m else None,
        "moneda": ("USD" if m and m.group(1) != "$" else "ARS") if m else "",
        "localidad": a.get("localidad", ""), "barrio": barrio,
        "direccion": dire.split(",")[0].strip(),
        "m2_total": f(r"(\d+)\s*m² tot"), "m2_cubierta": f(r"(\d+)\s*m² cub"),
        "ambientes": f(r"(\d+)\s*amb"), "dormitorios": f(r"(\d+)\s*dorm"),
        "banos": f(r"(\d+)\s*baño"), "cocheras": f(r"(\d+)\s*coch"), "antiguedad": None,
        "telefono": "", "tiene_whatsapp": False,
        "publicador": re.sub(r"^publica:\s*", "", a.get("publicador", ""), flags=re.I).strip(),
        "publicador_id": "ap" + str(a.get("anunciante_id") or ""), "descripcion": re.sub(r"\s+", " ", a.get("descripcion", "")).strip(),
        "fecha_aviso": "", "marca_dueno_directo": True,
    }


# ------------------------------------------------------------------ armado de cada candidato


def adivinar_tipo(c: dict) -> str:
    t = sin_tildes(" ".join([c.get("tipo_portal", ""), c.get("titulo", "")]))
    for pat, tipo in TIPO_POR_TEXTO:
        if re.search(pat, t):
            return tipo
    m = re.search(r"/(casa|departamento|terreno|ph|local|oficina|cochera|quinta)-en-venta", c.get("link", ""))
    return m.group(1) if m else "todos"


def ubicacion_corta(c: dict) -> str:
    d = c.get("direccion", "")
    m = re.match(r"^(.*?\D)\s+(\d{1,5})\b", d)
    if m and not re.search(r"\bal\s*$", m.group(1)):
        calle, altura = m.group(1).strip(" ,"), int(m.group(2))
        base = f"de {calle} al {altura // 100 * 100}" if altura >= 100 else f"de {calle} {altura}"
    elif re.search(r"\bal\s+\d+", d):
        base = "de " + d
    else:
        base = ""
    lugar = c.get("barrio") or ""
    if c.get("localidad") and c["localidad"] != "Rosario":
        lugar = f"{lugar}, {c['localidad']}" if lugar and sin_tildes(lugar) != sin_tildes(c["localidad"]) else c["localidad"]
    if base and lugar:
        return f"{base}, en {lugar}"
    return base or (f"en {lugar}" if lugar else "")


def nombre_pila(pub: str) -> str:
    """Nombre de pila si 'pub' parece una persona ('Sebastián Paladini', 'ANGEL C', 'daniel n')."""
    pub = re.sub(r"^publica:\s*", "", (pub or "").strip(), flags=re.I)
    if not pub or re.search(NO_ES_NOMBRE, sin_tildes(pub)):
        return ""
    partes = pub.split()
    if len(partes) < 2 or not re.fullmatch(r"[A-Za-zÁÉÍÓÚÑáéíóúñü]{3,}", partes[0])        or not re.fullmatch(r"[A-Za-zÁÉÍÓÚÑáéíóúñü]+\.?", partes[1]):
        return ""
    return partes[0].capitalize()


def armar(c: dict, ajustes: dict, plantilla: str) -> dict:
    for k in ("titulo", "descripcion", "direccion", "barrio", "publicador"):
        c[k] = htmlmod.unescape(c.get(k) or "")
    tipo = adivinar_tipo(c)
    palabra, genero = TIPOS.get(tipo, TIPOS["todos"])[2:]
    c["tipo"] = tipo
    desc = sin_tildes(c.get("descripcion", "") + " " + c.get("titulo", ""))
    # teléfono escrito en la descripción
    extra = [t for t in tels_en_texto(c.get("descripcion", "") + " " + c.get("titulo", "")) if t != c["telefono"]]
    if not c["telefono"] and extra:
        c["telefono"], extra = extra[0], extra[1:]
        c["telefono_origen"] = "descripción del aviso"
    c["otros_telefonos"] = extra
    # alertas
    alertas = []
    if not c.get("marca_dueno_directo"):
        alertas.append("El portal no lo marca como dueño directo")
    for pat in SENALES_INMOBILIARIA:  # se revisan sobre la descripción sin tildes
        if re.search(pat, desc):
            if not (pat.startswith(r"\binmobiliaria") and re.search(SIN_COMISION, desc)):
                alertas.append(f"La descripción sugiere inmobiliaria/desarrolladora ('{re.search(pat, desc).group(0)}')")
                break
    if re.search(PUBLICADOR_INMOBILIARIA, sin_tildes(c.get("publicador", ""))):
        alertas.append(f"Lo publica '{c['publicador']}' (parece inmobiliaria)")
    if re.search(NO_INMUEBLE, desc):
        alertas.append("Es un fondo de comercio / negocio, no un inmueble")
    if re.search(r"\balquil", sin_tildes(c.get("titulo", ""))) and not re.search(r"vend|venta", sin_tildes(c.get("titulo", ""))):
        alertas.append("El título habla de alquiler")
    c["alertas"] = alertas
    # gancho
    gancho = ""
    if tipo not in ("terreno", "cochera", "local", "oficina", "galpon", "campo"):
        for pat, txt, g in GANCHOS:
            if re.search(pat, desc):
                gancho = f"{txt} se ve muy {'linda' if g == 'f' else 'lindo'} en las fotos, y eso es justo lo que más luce en video."
                break
    c["gancho"] = gancho
    nombre = nombre_pila(c.get("publicador", ""))
    c["nombre"] = nombre
    ubic = ubicacion_corta(c)
    art = "la" if genero == "f" else "el"
    c["mensaje"] = (plantilla
                    .replace("{saludo}", f"Hola {nombre}" if nombre else "Hola")
                    .replace("{firma}", ajustes.get("firma", "") or "[tu nombre]")
                    .replace("{inmobiliaria}", ajustes.get("inmobiliaria", "") or "[inmobiliaria]")
                    .replace("{tu_propiedad}", f"tu {palabra}" + (f" {ubic}" if ubic else ""))
                    .replace("{gancho}", gancho)
                    .replace("{zona_publico}", ajustes.get("zona_publico", "Rosario y alrededores"))
                    .replace("{link_ejemplo}", ajustes.get("link_ejemplo", "") or "[link a un video de ejemplo]")
                    .replace("{conocer}", f"{art} {palabra}")
                    .replace("{lo_la}", "la" if genero == "f" else "lo"))
    c["mensaje"] = re.sub(r"[ \t]+\n", "\n", re.sub(r" {2,}", " ", c["mensaje"])).strip()
    # texto para la columna Propiedad
    bits = []
    for v, s, pl in [(c.get("dormitorios"), "dorm", "dorm"), (c.get("banos"), "baño", "baños"), (c.get("cocheras"), "coch.", "coch.")]:
        if v:
            bits.append(f"{int(v)} {s if int(v) == 1 else pl}")
    sup = []
    if c.get("m2_cubierta"):
        sup.append(f"{int(c['m2_cubierta'])} m² cub.")
    if c.get("m2_total") and c.get("m2_total") != c.get("m2_cubierta"):
        sup.append(f"{int(c['m2_total'])} m² tot.")
    lugar = ", ".join(x for x in [c.get("direccion"), c.get("barrio"), c.get("localidad")] if x)
    precio = f"{c['moneda']} {int(c['precio']):,}".replace(",", ".") if c.get("precio") else "precio a consultar"
    c["propiedad_texto"] = " · ".join(x for x in [
        f"VENTA {palabra.capitalize()}" + (" " + ", ".join(bits) if bits else ""),
        lugar, " / ".join(sup), precio] if x)
    return c


def fila_notion(c: dict) -> dict:
    notas = [f"Dueño directo ({c['portal']})."]
    if c.get("publicador"):
        notas.append(f"Publica: {c['publicador']}.")
    if c.get("telefono"):
        origen = c.get("telefono_origen") or ("WhatsApp del aviso" if c.get("tiene_whatsapp") else "teléfono del aviso")
        notas.append(f"Teléfono: {origen}.")
    else:
        notas.append("Sin teléfono visible: pedirlo desde el aviso (formulario / 'ver teléfono').")
    if c.get("otros_telefonos"):
        notas.append("Otros teléfonos en el aviso: " + ", ".join(c["otros_telefonos"]) + ".")
    if c.get("fecha_aviso"):
        notas.append(f"Aviso actualizado: {c['fecha_aviso']}.")
    if c.get("alertas"):
        notas.append("OJO: " + "; ".join(c["alertas"]) + ".")
    titulo = " ".join(w.capitalize() if w.isupper() or w.islower() else w for w in c["publicador"].split()) if c.get("nombre") else ""
    if not titulo:
        titulo = "Sin nombre · " + (c.get("direccion") or c.get("barrio") or c.get("localidad") or c["portal"])
    return {
        "Propietario": titulo,
        "Teléfono": c.get("telefono", ""),
        "Propiedad": c["propiedad_texto"],
        "Link publicación": c["link"],
        "Mensaje a enviar": c["mensaje"],
        "Notas": " ".join(notas),
        "Estado": "Por contactar",
    }


# ------------------------------------------------------------------ comandos


def leer_excluir(paths: list[str]) -> tuple[set, set]:
    links, tels = set(), set()
    hist = WS / "historial.csv"
    fuentes = [Path(p) for p in paths] + ([hist] if hist.exists() else [])
    for p in fuentes:
        for linea in p.read_text(encoding="utf-8-sig").splitlines():
            for parte in re.split(r"[,;\t]", linea):
                parte = parte.strip().strip('"')
                if parte.startswith("http"):
                    links.add(link_clave(parte))
                elif len(re.sub(r"\D", "", parte)) >= 10:
                    tels.add(tel_clave(parte))
    return links, tels


def cargar_ajustes() -> dict:
    p = WS / "ajustes.json"
    if not p.exists():
        WS.mkdir(parents=True, exist_ok=True)
        p.write_text((SKILL / "templates" / "ajustes.json").read_text(encoding="utf-8"), encoding="utf-8")
    aj = json.loads(p.read_text(encoding="utf-8"))
    ag = AG / "Meta Ads" / "agencia.json"
    if not aj.get("inmobiliaria") and ag.exists():
        aj["inmobiliaria"] = json.loads(ag.read_text(encoding="utf-8")).get("nombre", "")
    return aj


def cmd_buscar(a) -> int:
    locs = []
    for l in a.localidades.split(","):
        l = sin_tildes(l.strip()).replace(" ", "-")
        locs += GRUPOS.get(l, [l])
    malas = [l for l in locs if l not in LOCALIDADES]
    if malas:
        print("Localidades que no conozco:", ", ".join(malas), "\nConocidas:", ", ".join(LOCALIDADES))
        return 2
    tipos = [sin_tildes(t.strip()) for t in a.tipos.split(",")]
    tipos = [{"casas": "casa", "departamentos": "departamento", "deptos": "departamento", "terrenos": "terreno",
              "lotes": "terreno", "locales": "local", "oficinas": "oficina", "cocheras": "cochera"}.get(t, t) for t in tipos]
    if any(t not in TIPOS for t in tipos):
        print("Tipos válidos:", ", ".join(TIPOS))
        return 2
    portales = [p.strip().lower() for p in a.portales.split(",") if p.strip()]
    ajustes, plantilla = cargar_ajustes(), (SKILL / "templates" / "mensaje.txt").read_text(encoding="utf-8")
    log = print
    crudos, errores = [], []
    for loc in dict.fromkeys(locs):
        for tipo in tipos:
            for portal, fn in (("zonaprop", zonaprop), ("mercadolibre", mercadolibre)):
                if portal not in portales:
                    continue
                try:
                    crudos += fn(loc, tipo, a.max_paginas, log)
                except Exception as e:
                    errores.append(f"{portal} · {loc} · {tipo}: {e}")
                    log(f"  ! {errores[-1]}")
                time.sleep(PAUSA)
    for f in a.sumar or []:
        datos = json.loads(Path(f).read_text(encoding="utf-8"))
        crudos += [argenprop_normalizar(x) for x in (datos if isinstance(datos, list) else datos.get("avisos", []))]
        log(f"  Argenprop (navegador): {len(datos)} avisos sumados desde {Path(f).name}")

    excl_links, excl_tels = leer_excluir(a.excluir or [])
    vistos, cands, descartes = set(), [], {"ya en CRM / historial": 0, "repetido entre portales": 0, "fuera de filtros": 0}
    for c in crudos:
        k = link_clave(c["link"])
        if k in vistos:
            descartes["repetido entre portales"] += 1
            continue
        vistos.add(k)
        c = armar(c, ajustes, plantilla)
        if k in excl_links or (c["telefono"] and tel_clave(c["telefono"]) in excl_tels):
            descartes["ya en CRM / historial"] += 1
            continue
        p = c.get("precio")
        usd = p if c.get("moneda") == "USD" else None
        if (a.precio_min and (usd is None or usd < a.precio_min)) or (a.precio_max and (usd is None or usd > a.precio_max)) \
           or (a.dorm_min and (c.get("dormitorios") or 0) < a.dorm_min) \
           or (a.con_telefono and not c["telefono"]) \
           or (a.dias and c.get("fecha_aviso") and c["fecha_aviso"] < (dt.date.today() - dt.timedelta(days=a.dias)).isoformat()):
            descartes["fuera de filtros"] += 1
            continue
        cands.append(c)
    # mismo teléfono o publicador en muchos avisos => posible inmobiliaria
    from collections import Counter
    cuenta = Counter(tel_clave(c["telefono"]) for c in cands if c["telefono"])
    cuenta_pub = Counter(c["publicador_id"] for c in cands if c.get("publicador_id"))
    for c in cands:
        n = max(cuenta.get(tel_clave(c["telefono"]), 0) if c["telefono"] else 0, cuenta_pub.get(c.get("publicador_id"), 0) if c.get("publicador_id") else 0)
        c["avisos_mismo_contacto"] = n
        if n >= a.max_por_contacto:
            c["alertas"].append(f"El mismo contacto publica {n} avisos (puede ser inmobiliaria o desarrollador)")
    # orden: con teléfono y sin alertas primero
    cands.sort(key=lambda c: (bool(c["alertas"]), not c["telefono"], c["portal"], c.get("localidad", "")))

    ahora = dt.datetime.now()
    nombre = re.sub(r"[^\w\- áéíóúñ]", "", a.nombre or f"{'+'.join(tipos)} {'+'.join(dict.fromkeys(locs)) if len(locs) < 4 else 'alrededores'}").strip()[:60]
    carpeta = WS / f"{ahora:%Y-%m-%d %H%M} {nombre}"
    carpeta.mkdir(parents=True, exist_ok=True)
    limpios = [c for c in cands if not c["alertas"]]
    dudosos = [c for c in cands if c["alertas"]]
    (carpeta / "candidatos.json").write_text(json.dumps(cands, ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "para_notion.json").write_text(json.dumps([fila_notion(c) for c in limpios], ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "dudosos_notion.json").write_text(json.dumps([fila_notion(c) for c in dudosos], ensure_ascii=False, indent=1), encoding="utf-8")
    (carpeta / "busqueda.json").write_text(json.dumps(vars(a) | {"localidades_expandidas": list(dict.fromkeys(locs)), "fecha": ahora.isoformat(timespec="minutes"), "errores": errores}, ensure_ascii=False, indent=1), encoding="utf-8")
    # resumen legible
    r = [f"# Dueños directos · {nombre}", f"_{ahora:%d/%m/%Y %H:%M}_", "",
         f"- Avisos leídos: **{len(crudos)}**",
         f"- Nuevos para el CRM: **{len(limpios)}** (con teléfono: {sum(1 for c in limpios if c['telefono'])})",
         f"- Dudosos (revisar antes de cargar): **{len(dudosos)}**"]
    r += [f"- Descartados {k}: {v}" for k, v in descartes.items() if v]
    if errores:
        r += ["", "**Problemas:**"] + [f"- {e}" for e in errores]
    for titulo, lista in (("Nuevos", limpios), ("Dudosos", dudosos)):
        if not lista:
            continue
        r += ["", f"## {titulo}", "", "| # | Portal | Propiedad | Teléfono | Alertas |", "|---|---|---|---|---|"]
        for i, c in enumerate(lista, 1):
            r.append(f"| {i} | [{c['portal']}]({c['link']}) | {c['propiedad_texto'].replace('|', '/')} | {c['telefono'] or '—'} | {'; '.join(c['alertas']) or ''} |")
    (carpeta / "resumen.md").write_text("\n".join(r) + "\n", encoding="utf-8")
    print("\n".join(r[:8 + len(descartes)]))
    print(f"\nCarpeta: {carpeta}")
    return 0


def cmd_registrar(a) -> int:
    carpeta = Path(a.carpeta)
    hist = WS / "historial.csv"
    nuevo = not hist.exists()
    n = 0
    with hist.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["fecha", "portal", "link", "telefono"])
        for archivo in a.archivos:
            p = carpeta / archivo
            if not p.exists():
                continue
            for fila in json.loads(p.read_text(encoding="utf-8")):
                w.writerow([dt.date.today().isoformat(), "", fila["Link publicación"], fila.get("Teléfono", "")])
                n += 1
    print(f"Registradas {n} publicaciones en {hist.name}: no van a volver a aparecer en próximas búsquedas.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("buscar")
    b.add_argument("--localidades", default="principales", help="lista separada por comas, o 'principales' / 'alrededores'")
    b.add_argument("--tipos", default="todos")
    b.add_argument("--portales", default="zonaprop,mercadolibre")
    b.add_argument("--precio-min", type=float)
    b.add_argument("--precio-max", type=float)
    b.add_argument("--dorm-min", type=int)
    b.add_argument("--dias", type=int, help="solo avisos actualizados en los últimos N días (Zonaprop)")
    b.add_argument("--con-telefono", action="store_true")
    b.add_argument("--max-paginas", type=int, default=10)
    b.add_argument("--max-por-contacto", type=int, default=4)
    b.add_argument("--sumar", nargs="*", help="JSON de Argenprop sacado con argenprop.js")
    b.add_argument("--excluir", nargs="*", help="archivos con links o teléfonos que ya están en el CRM")
    b.add_argument("--nombre")
    r = sub.add_parser("registrar")
    r.add_argument("carpeta")
    r.add_argument("--archivos", nargs="*", default=["para_notion.json"])
    a = ap.parse_args()
    return cmd_buscar(a) if a.cmd == "buscar" else cmd_registrar(a)


if __name__ == "__main__":
    sys.exit(main())
