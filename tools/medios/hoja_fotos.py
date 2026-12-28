#!/usr/bin/env python3
"""Busca fotos libres en Wikimedia Commons o en artículos abiertos de PubMed
Central (Europe PMC) y arma una hoja de contacto por consulta, para elegir mirando.

  python3 tools/medios/hoja_fotos.py commons <carpeta> "tonsillitis" "otitis media" [--n 16]
  python3 tools/medios/hoja_fotos.py pmc     <carpeta> "mallampati"  [--n 16]
  python3 tools/medios/hoja_fotos.py bajar   <destino.jpg> "File:Tonsillitis.jpg" [--ancho 1600]

Deja en <carpeta> una hoja <consulta>.jpg con las candidatas numeradas y
<consulta>.json con archivo, autor, licencia, descripción y enlaces. Sólo salen
las de uso comercial permitido (CC0, dominio público, CC BY, CC BY-SA); las NC y
las ND se descartan solas, y también la figura que un artículo CC BY tomó de otro
(«reproduced with permission…»): la licencia del artículo no la cubre.
En `pmc`, tras «::» van las palabras que debe tener el pie: "tonsillitis::exudat|pus".

Nunca se manda en el User-Agent el correo ni otro dato del usuario.
"""
import argparse, concurrent.futures as cf, html, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) EmpiricaContenido/1.0"}
LIBRE = re.compile(r"^(cc0|public domain|pdm|cc by(-sa)? \d)", re.I)


def get(u, plazo=40, intentos=6):
    for i in range(intentos):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=plazo).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or i == intentos - 1:
                raise
            # Se espera lo que pida el servidor; nunca se cambia de identidad para saltarse el límite.
            espera = e.headers.get("Retry-After", "")
            time.sleep(max(int(espera) if espera.isdigit() else 0, 20 * (i + 1)))


def limpio(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def commons(q, n, **extra):
    p = {"action": "query", "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 330, "format": "json"}
    # «Category:Mumps» lista una categoría: sirve cuando el buscador de Commons está saturado
    if q.startswith("Category:"):
        extra = {"generator": "categorymembers", "gcmtitle": q, "gcmtype": "file", "gcmlimit": 50}
    p.update(extra or {"generator": "search", "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": 50})
    d = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
    if "error" in d:
        raise RuntimeError(d["error"].get("info", d["error"]))
    r = []
    for x in sorted(d.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 0)):
        i = (x.get("imageinfo") or [{}])[0]
        m = {k: limpio(str(v.get("value"))) for k, v in i.get("extmetadata", {}).items()}
        lic = m.get("LicenseShortName", "")
        if not LIBRE.match(lic) or not re.search(r"jpeg|png|gif|webp|tiff", i.get("mime", "")):
            continue
        r.append({"archivo": x["title"], "autor": m.get("Artist", "")[:160], "licencia": lic, "licencia_url": m.get("LicenseUrl", ""),
                  "descripcion": m.get("ImageDescription", "")[:300], "tamano": f'{i["width"]}x{i["height"]}',
                  "fuente": i["descriptionurl"], "mini": i.get("thumburl", i["url"]), "url": i["url"]})
    return r[:n]


TERCERO = re.compile(r"permission|reproduced|reprinted|adapted from|modified from|courtesy|©|copyright|adaptad[ao] de|licensed", re.I)


def figuras(pmcid):
    """Las figuras de un artículo abierto: su pie y su archivo en el depósito de PMC."""
    x = get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML", 60, 2).decode("utf8", "replace")
    for f in re.findall(r"<fig[ >].*?</fig>", x, re.S):
        pie = limpio(re.sub(r"<graphic.*?</graphic>|<graphic[^>]*/>|<label>.*?</label>", " ", f, flags=re.S))
        rot = limpio("".join(re.findall(r"<label>(.*?)</label>", f, re.S)[:1]))
        for g in re.findall(r'<graphic[^>]*href="([^"]+)"', f)[:1]:
            yield rot, pie, g if re.search(r"\.(jpe?g|png|gif)$", g, re.I) else g + ".jpg"


def pmc(q, n):
    """`q` se busca en los pies de figura de artículos CC BY o CC0 (Europe PMC). Una figura
    que el artículo tomó de otro («reproduced with permission…») se descarta: su licencia no la cubre."""
    # «a+b|c» : palabras que debe tener el pie; sin nada, las de la consulta
    q, _, debe = q.partition("::")
    d = json.loads(get("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
        {"query": f'FIG:({q}) AND (LICENSE:"cc by" OR LICENSE:"cc0") AND OPEN_ACCESS:Y AND PUB_YEAR:[2008 TO {time.localtime().tm_year - 1}]', "format": "json", "pageSize": 80, "resultType": "core"}), 60))
    arts = [a for a in d["resultList"]["result"] if a.get("pmcid") and a.get("license", "").lower() in ("cc by", "cc0")]
    pal = [w for w in re.split(r"[+\s]+", (debe or re.sub(r'"|\bAND\b|\bOR\b|[()]', " ", q)).lower()) if w]

    def uno(a):
        try:
            return [(a, *f) for f in figuras(a["pmcid"])]
        except Exception:
            return []

    r = []
    with cf.ThreadPoolExecutor(6) as ej:
        for l in ej.map(uno, arts):
            for a, rot, pie, g in l:
                m = pie.lower()
                if TERCERO.search(pie) or not all(any(v in m for v in w.split("|")) for w in pal):
                    continue
                u = f'https://pmc-oa-opendata.s3.amazonaws.com/{a["pmcid"]}.1/{urllib.parse.quote(g)}'
                j = a.get("journalInfo", {}).get("journal", {})
                r.append({"archivo": a["pmcid"], "figura": rot, "autor": a.get("authorString", "")[:160], "titulo": a.get("title", ""),
                          "revista": j.get("isoabbreviation") or j.get("title", ""), "anio": a.get("pubYear", ""), "doi": a.get("doi", ""),
                          "licencia": a["license"].upper(), "descripcion": pie[:700], "mini": u, "url": u,
                          "fuente": f'https://pmc.ncbi.nlm.nih.gov/articles/{a["pmcid"]}/'})
    return r[:n]


def mini(x):
    for u in (x["mini"], x["url"]):
        try:
            return Image.open(io.BytesIO(get(u, 25, 3))).convert("RGB")
        except urllib.error.HTTPError as e:
            if e.code == 404:  # aún no está en el depósito de PMC
                break
        except Exception:
            pass
    return Image.new("RGB", (200, 150), "#999")


def hoja(lista, destino, titulo, hilos=4):
    f = ImageFont.load_default(13)
    A, H, C = 250, 215, 8
    filas = max(1, -(-len(lista) // C))
    t = Image.new("RGB", (A * C, 22 + filas * H), "white")
    d = ImageDraw.Draw(t)
    d.text((6, 4), titulo, fill="#b00", font=f)
    with cf.ThreadPoolExecutor(hilos) as ej:
        for k, im in enumerate(ej.map(mini, lista)):
            im.thumbnail((A - 8, H - 38))
            x, y = (k % C) * A + 4, 24 + (k // C) * H
            t.paste(im, (x, y))
            d.text((x, y + H - 36), f'{k}. {lista[k]["archivo"].removeprefix("File:")[:34]}', fill="black", font=f)
            d.text((x, y + H - 22), f'{lista[k]["licencia"][:14]} {lista[k].get("tamano", lista[k].get("anio", ""))}', fill="#666", font=f)
    t.save(destino, quality=82)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("modo", choices=["commons", "pmc", "bajar"])
    a.add_argument("destino")
    a.add_argument("consultas", nargs="+")
    a.add_argument("--n", type=int, default=16)
    a.add_argument("--ancho", type=int, default=1600)
    o = a.parse_args()
    if o.modo == "bajar":
        x = commons("", 1, titles=o.consultas[0], iiurlwidth=o.ancho)
        if not x:
            sys.exit("No es libre o no existe")
        open(o.destino, "wb").write(get(x[0]["mini"] if int(x[0]["tamano"].split("x")[0]) > o.ancho else x[0]["url"], 90))
        print(json.dumps(x[0], ensure_ascii=False))
        return
    os.makedirs(o.destino, exist_ok=True)
    for q in o.consultas:
        nombre = re.sub(r"\W+", "_", q.split("::")[0].lower()).strip("_")[:50]
        try:
            r = (commons if o.modo == "commons" else pmc)(q, o.n)
        except Exception as e:
            print(q, "FALLÓ", e, flush=True)
            continue
        json.dump(r, open(f"{o.destino}/{nombre}.json", "w"), ensure_ascii=False, indent=1)
        hoja(r, f"{o.destino}/{nombre}.jpg", f"{o.modo}: {q}", 1 if o.modo == "commons" else 4)
        print(q, len(r), flush=True)
        time.sleep(8 if o.modo == "commons" else 1)


if __name__ == "__main__":
    main()
