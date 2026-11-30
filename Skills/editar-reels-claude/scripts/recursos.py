"""Busca y descarga recursos gráficos de stock para los reels: videos (b-roll), fotos e íconos.

Fuentes (todas de uso comercial libre, sin obligación de citar al autor):
  video / foto → Pexels y Pixabay   (necesitan clave gratis: config.local.json → "pexels_key", "pixabay_key")
  icono        → Iconify, solo colecciones MIT / ISC / Apache (Phosphor, Tabler, Lucide, Material…). Sin clave.

Uso (Claude lo ejecuta; las búsquedas funcionan mejor en inglés):
  python recursos.py buscar --tipo video --q "business handshake" --dest "<reel>/recursos/apreton"
      → lista numerada + <dest>/hoja.jpg (miniaturas numeradas para elegir mirando)
  python recursos.py bajar --dest "<reel>/recursos/apreton" --n 2 --vertical 1080 --dur 4
      → descarga la opción 2, la pasa a vertical 9:16 (1080×1920, 30 fps, sin audio) y la recorta a 4 s
  python recursos.py buscar --tipo icono --q "handshake" --dest ".../iconos" ; python recursos.py bajar --dest ".../iconos" --n 1,3 --color "#FFFFFF"

Cada descarga queda anotada en <dest>/creditos.json (fuente, autor, enlace, licencia).
"""
import argparse, json, os, subprocess, sys, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import venc  # noqa: E402  (también deja la consola en UTF-8)

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AG = os.path.dirname(os.path.dirname(os.path.realpath(SKILL)))
UA = {"User-Agent": "reels-inmobiliaria/1.0"}
ICONOS_OK = "ph,tabler,lucide,material-symbols,mdi,iconoir,mingcute,heroicons"   # licencias MIT / ISC / Apache-2.0


def claves():
    cfg = {}
    try:
        with open(os.path.join(AG, "config.local.json"), encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception:
        pass
    return {"pexels": os.environ.get("PEXELS_API_KEY") or cfg.get("pexels_key"),
            "pixabay": os.environ.get("PIXABAY_API_KEY") or cfg.get("pixabay_key")}


def _ssl():
    """El Python de python.org en Mac no trae certificados: usamos certifi o los del sistema."""
    import ssl
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        pass
    for p in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
        if os.path.exists(p):
            return ssl.create_default_context(cafile=p)
    return ssl.create_default_context()


CTX = _ssl()


def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.load(r)


def bajar_archivo(url, path, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=120, context=CTX) as r, open(path, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    return path


# ─── Búsquedas: cada una devuelve una lista de dicts homogéneos ───────────────────────────

def pexels(tipo, q, n, orient, key):
    o = {"vertical": "portrait", "horizontal": "landscape"}.get(orient, "")
    h = {"Authorization": key}
    qs = urllib.parse.urlencode({"query": q, "per_page": n, **({"orientation": o} if o else {})})
    out = []
    if tipo == "video":
        for v in get_json(f"https://api.pexels.com/videos/search?{qs}", h).get("videos", []):
            files = [f for f in v["video_files"] if f.get("file_type") == "video/mp4" and f.get("width")]
            # el archivo más chico que igual alcance 1080 en el lado corto (si no hay, el más grande)
            files.sort(key=lambda f: min(f["width"], f["height"]))
            best = next((f for f in files if min(f["width"], f["height"]) >= 1080), files[-1] if files else None)
            if best:
                out.append({"fuente": "pexels", "id": v["id"], "url": best["link"], "ext": "mp4", "ancho": best["width"], "alto": best["height"],
                            "dur": v.get("duration"), "mini": v.get("image"), "autor": v["user"]["name"], "pagina": v["url"],
                            "licencia": "Pexels License (uso comercial libre, sin atribución)"})
    else:
        for p in get_json(f"https://api.pexels.com/v1/search?{qs}", h).get("photos", []):
            out.append({"fuente": "pexels", "id": p["id"], "url": p["src"]["original"], "ext": "jpg", "ancho": p["width"], "alto": p["height"],
                        "mini": p["src"]["medium"], "autor": p["photographer"], "pagina": p["url"], "desc": p.get("alt", ""),
                        "licencia": "Pexels License (uso comercial libre, sin atribución)"})
    return out


def pixabay(tipo, q, n, orient, key):
    base = {"key": key, "q": q[:100], "per_page": max(3, n), "safesearch": "true"}
    out = []
    if tipo == "video":
        for v in get_json("https://pixabay.com/api/videos/?" + urllib.parse.urlencode(base)).get("hits", []):
            vs = [x for x in v["videos"].values() if x.get("url")]
            vs.sort(key=lambda x: min(x["width"], x["height"]))
            best = next((x for x in vs if min(x["width"], x["height"]) >= 1080), vs[-1] if vs else None)
            if best:
                out.append({"fuente": "pixabay", "id": v["id"], "url": best["url"], "ext": "mp4", "ancho": best["width"], "alto": best["height"],
                            "dur": v.get("duration"), "mini": best.get("thumbnail") or v["videos"].get("tiny", {}).get("thumbnail"),
                            "autor": v["user"], "pagina": v["pageURL"], "desc": v.get("tags", ""),
                            "licencia": "Pixabay Content License (uso comercial libre, sin atribución)"})
    else:
        it = {"foto": "photo", "ilustracion": "illustration"}.get(tipo, "photo")
        o = {"vertical": "vertical", "horizontal": "horizontal"}.get(orient, "all")
        for p in get_json("https://pixabay.com/api/?" + urllib.parse.urlencode({**base, "image_type": it, "orientation": o})).get("hits", []):
            out.append({"fuente": "pixabay", "id": p["id"], "url": p["largeImageURL"], "ext": "jpg", "ancho": p["imageWidth"], "alto": p["imageHeight"],
                        "mini": p["webformatURL"], "autor": p["user"], "pagina": p["pageURL"], "desc": p.get("tags", ""),
                        "licencia": "Pixabay Content License (uso comercial libre, sin atribución)"})
    return out[:n]


def iconify(q, n, colecciones):
    # Iconify busca por nombre de ícono: «house key» no encuentra nada, «house-key» o «key» sí
    for qq in dict.fromkeys([q, q.replace(" ", "-")] + q.split()[::-1]):
        d = get_json("https://api.iconify.design/search?" + urllib.parse.urlencode({"query": qq, "limit": max(32, n), "prefixes": colecciones}))
        if d.get("icons"):
            break
    cols = d.get("collections", {})
    out = []
    for name in d.get("icons", [])[:n]:
        pre, ico = name.split(":", 1)
        c = cols.get(pre, {})
        out.append({"fuente": "iconify", "id": name, "url": f"https://api.iconify.design/{pre}/{ico}.svg", "ext": "svg",
                    "mini": f"https://api.iconify.design/{pre}/{ico}.svg?height=128", "autor": c.get("author", {}).get("name", pre),
                    "pagina": f"https://icon-sets.iconify.design/{pre}/{ico}/", "desc": c.get("name", pre),
                    "licencia": c.get("license", {}).get("spdx", "?")})
    return out


# ─── Hoja de miniaturas numeradas ─────────────────────────────────────────────────────────

def hoja(items, path, icono=False):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    W, H = (200, 200) if icono else (240, 360)   # vertical: así se ve cómo queda recortado a 9:16
    cols = 5 if icono else 4
    rows = (len(items) + cols - 1) // cols
    fondo = (255, 255, 255) if icono else (30, 34, 44)
    sheet = Image.new("RGB", (cols * W, rows * H), fondo)
    tmp = path + ".tmp"
    for i, it in enumerate(items):
        try:
            if icono:
                bajar_archivo(it["url"] + "?height=150&color=%23172844", tmp + ".svg")
                im = _svg_a_imagen(tmp + ".svg", 150)
                os.remove(tmp + ".svg")
            else:
                bajar_archivo(it["mini"], tmp)
                im = Image.open(tmp).convert("RGB")
            if im is None:
                continue
            if icono:
                cell = Image.new("RGB", (W, H), fondo)
                cell.paste(im.convert("RGB"), ((W - im.width) // 2, (H - im.height) // 2))
            else:   # recorte centrado a 2:3 como vista aproximada del 9:16
                r = W / H
                w, h = im.size
                if w / h > r:
                    nw = int(h * r); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
                else:
                    nh = int(w / r); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
                cell = im.resize((W, H))
            x, y = (i % cols) * W, (i // cols) * H
            sheet.paste(cell, (x, y))
            dr = ImageDraw.Draw(sheet)
            dr.rectangle((x + 6, y + 6, x + 46, y + 40), fill=(23, 40, 68))
            dr.text((x + 14, y + 12), str(i + 1), fill=(255, 255, 255), font_size=22)
        except Exception as e:
            print(f"  (sin miniatura para {i + 1}: {e})")
    if os.path.exists(tmp):
        os.remove(tmp)
    sheet.save(path, quality=85)
    return path


def _svg_a_imagen(svg_path, size):
    """Convierte un SVG a imagen con lo que haya: cairosvg, rsvg-convert o el Chrome de HyperFrames no siempre están; probamos lo simple."""
    from PIL import Image
    png = svg_path + ".png"
    for cmd in (["rsvg-convert", "-h", str(size), svg_path, "-o", png],
                ["magick", "-background", "none", "-density", "300", svg_path, "-resize", f"x{size}", png],
                ["qlmanage", "-t", "-s", str(size), "-o", os.path.dirname(svg_path), svg_path]):
        try:
            if subprocess.run(cmd, capture_output=True, timeout=20).returncode == 0:
                q = png if os.path.exists(png) else svg_path + ".png"
                if os.path.exists(q):
                    im = Image.open(q).convert("RGBA"); os.remove(q); return im
        except Exception:
            continue
    try:
        import cairosvg
        cairosvg.svg2png(url=svg_path, write_to=png, output_height=size)
        im = Image.open(png).convert("RGBA"); os.remove(png); return im
    except Exception:
        return None


# ─── Comandos ─────────────────────────────────────────────────────────────────────────────

def cmd_buscar(a):
    os.makedirs(a.dest, exist_ok=True)
    k = claves()
    items = []
    if a.tipo == "icono":
        items = iconify(a.q, a.n, a.colecciones)
    else:
        fuentes = ["pexels", "pixabay"] if a.fuente == "todas" else [a.fuente]
        if a.tipo == "ilustracion":
            fuentes = [f for f in fuentes if f == "pixabay"] or ["pixabay"]
        faltan = [f for f in fuentes if not k[f]]
        for f in faltan:
            print(f"⚠ Falta la clave de {f}: poné \"{f}_key\" en config.local.json (es gratis; ver docs/08-recursos-de-stock.md).")
        fuentes = [f for f in fuentes if k[f]]
        if not fuentes:
            sys.exit(2)
        por = max(1, a.n // len(fuentes))
        for f in fuentes:
            try:
                items += (pexels if f == "pexels" else pixabay)(a.tipo, a.q, por, a.orientacion, k[f])
            except Exception as e:
                print(f"⚠ {f} no respondió: {e}")
    if not items:
        print("Sin resultados. Probá con otras palabras (en inglés suele andar mejor).")
        sys.exit(1)
    with open(os.path.join(a.dest, "busqueda.json"), "w", encoding="utf-8") as f:
        json.dump({"tipo": a.tipo, "q": a.q, "items": items}, f, ensure_ascii=False, indent=1)
    for i, it in enumerate(items, 1):
        extra = f"{it.get('ancho')}×{it.get('alto')}" if it.get("ancho") else ""
        if it.get("dur"):
            extra += f" · {it['dur']} s"
        print(f"{i:>2}. [{it['fuente']}] {it['id']}  {extra}  · {it.get('desc', '')[:60]}  · {it['autor']}")
    p = hoja(items, os.path.join(a.dest, "hoja.jpg"), icono=(a.tipo == "icono"))
    if p:
        print(f"\nMiniaturas numeradas: {p}")


def vertical(src, dst, lado, dur, inicio):
    w, h = (lado, lado * 16 // 9)
    vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=30,setsar=1,format=yuv420p"
    cmd = ["ffmpeg", "-y", "-v", "error"] + (["-ss", str(inicio)] if inicio else []) + ["-i", src] + (["-t", str(dur)] if dur else []) + \
          ["-vf", vf, "-an"] + venc("hq", w=w, h=h) + [dst]
    subprocess.run(cmd, check=True)


def cmd_bajar(a):
    with open(os.path.join(a.dest, "busqueda.json"), encoding="utf-8") as f:
        b = json.load(f)
    cred_path = os.path.join(a.dest, "creditos.json")
    creditos = json.load(open(cred_path, encoding="utf-8")) if os.path.exists(cred_path) else []
    for n in [int(x) for x in a.n.split(",")]:
        it = b["items"][n - 1]
        slug = "".join(c if c.isalnum() else "-" for c in (a.nombre or b["q"]).lower()).strip("-")[:40]
        base = f"{slug}-{n}" if not a.nombre or "," in a.n else slug
        path = os.path.join(a.dest, f"{base}.{it['ext']}")
        url = it["url"]
        if it["ext"] == "svg" and a.color:
            url += "?" + urllib.parse.urlencode({"color": a.color})
        print(f"Bajando {n} ({it['fuente']} {it['id']})…")
        bajar_archivo(url, path)
        final = path
        if it["ext"] == "mp4" and a.vertical:
            final = os.path.join(a.dest, f"{base}-vertical.mp4")
            vertical(path, final, a.vertical, a.dur, a.inicio)
            os.remove(path)
        creditos.append({"archivo": os.path.basename(final), "fuente": it["fuente"], "id": it["id"], "autor": it["autor"],
                         "pagina": it["pagina"], "licencia": it["licencia"], "busqueda": b["q"]})
        print(f"  ✓ {final}")
    with open(cred_path, "w", encoding="utf-8") as f:
        json.dump(creditos, f, ensure_ascii=False, indent=1)


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sp = ap.add_subparsers(dest="cmd", required=True)
s = sp.add_parser("buscar")
s.add_argument("--tipo", required=True, choices=["video", "foto", "ilustracion", "icono"])
s.add_argument("--q", required=True, help="qué buscar (mejor en inglés: 'business handshake', 'house keys')")
s.add_argument("--dest", required=True)
s.add_argument("--n", type=int, default=8)
s.add_argument("--fuente", default="todas", choices=["todas", "pexels", "pixabay"])
s.add_argument("--orientacion", default="vertical", choices=["vertical", "horizontal", "cualquiera"])
s.add_argument("--colecciones", default=ICONOS_OK, help="colecciones de íconos de Iconify (solo licencias libres)")
s.set_defaults(f=cmd_buscar)
d = sp.add_parser("bajar")
d.add_argument("--dest", required=True, help="la misma carpeta de la búsqueda")
d.add_argument("--n", required=True, help="número(s) de la lista: 2  o  1,3")
d.add_argument("--nombre", help="nombre del archivo (sin extensión)")
d.add_argument("--vertical", type=int, choices=[1080, 2160], help="videos: pasar a 9:16 con ese ancho")
d.add_argument("--dur", type=float, help="videos: segundos a quedarse")
d.add_argument("--inicio", type=float, default=0, help="videos: desde qué segundo")
d.add_argument("--color", help="íconos: color de relleno, ej. #FFFFFF")
d.set_defaults(f=cmd_bajar)
a = ap.parse_args()
a.f(a)
