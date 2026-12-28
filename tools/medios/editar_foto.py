#!/usr/bin/env python3
"""Edita las fotos reales de las calculadoras y las conecta a su JSON.

  python3 tools/medios/editar_foto.py                 # todas
  python3 tools/medios/editar_foto.py forrest centor  # sólo esas calculadoras
  python3 tools/medios/editar_foto.py --hoja salida.jpg [calculadora…]  # y una hoja para mirarlas

Lee `tools/medios/figuras/calculadoras/imagenes.json` (una sola verdad): de qué
original sale cada imagen, cómo se recorta y se rotula, su título, su pie y en
qué calculadoras va. El crédito sale solo de `originales.json` (autor, fuente,
enlace y licencia de cada original): sin su ficha ahí, la imagen no se arma. Escribe `data/calculadoras/imagenes/<archivo>`,
su `creditos.json` y la llave `imagenes` de cada calculadora.

Nunca dibuja una imagen de la nada: siempre parte de una foto o de una imagen
diagnóstica real de `fuentes/` (o de otra carpeta de `figuras/`). Encima sólo van
señaladores y palabras.

Cada imagen:
  archivo      nombre de salida (.jpg, o .gif si tiene `pasos`)
  en           calculadoras donde va, en orden: ["centor"] o [{"calc": "centor", "pie": "…"}]
  columnas     paneles por fila (por defecto, todos en una)
  panel        [ancho, alto] de cada panel (por defecto, 700×525)
  paneles      [{origen, recorte: [x0, y0, x1, y1] en fracción 0-1, rotulo, giro, marcas, tapar}]
  marcas       circulo {x, y, r} · elipse {x, y, rx, ry, giro} · flecha {x, y, desde: [x, y]}
               · linea {puntos} · zona {puntos} (velo translúcido) · texto {x, y, t}
               con `c` (color) y `t` (rótulo) opcionales
               (`fondo`: true → el rótulo va en su píldora y tapa el letrero en inglés de debajo); coordenadas 0-1 del ORIGINAL,
               las mismas del recorte (así se miden una sola vez)
  tapar        [[x0, y0, x1, y1, "#color"?], …] para borrar rótulos del original (0-1 del original)
  pasos        [{marcas: {"0": [índices]}, ms}] → GIF que va encendiendo las marcas de cada panel
  pasos_paneles  [{panel: {…}, ms}] → GIF que cambia de foto en cada cuadro
  titulo, pie, info, posicion ("abajo"), cambios (qué se le hizo al original)
  parte        en un panel: cómo se llama en el crédito si la lámina junta varios originales
"""
import argparse, json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
FIG = os.path.join(RAIZ, "tools/medios/figuras")
CARPETA = os.path.join(FIG, "calculadoras")
SALIDA = os.path.join(RAIZ, "data/calculadoras/imagenes")
URL = "https://raw.githubusercontent.com/cosmicalotter/assets-medly/main/data/calculadoras/imagenes/"
AMARILLO, CIAN, ROSA = "#FDE047", "#22D3EE", "#F472B6"
LICENCIAS = {
    "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/", "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC BY 2.5": "https://creativecommons.org/licenses/by/2.5/", "CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/",
    "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/", "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
    "CC BY-SA 2.5": "https://creativecommons.org/licenses/by-sa/2.5/", "CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0/",
    "CC0": "https://creativecommons.org/publicdomain/zero/1.0/", "Dominio público": "https://creativecommons.org/publicdomain/mark/1.0/",
}
S = 2  # se dibuja al doble y se reduce: filos suaves


def fuente(tam, peso="Bold"):
    for p in (f"/usr/share/fonts/truetype/inter/Inter-{peso}.ttf", f"/usr/share/fonts/opentype/inter/Inter-{peso}.otf",
              os.path.join(RAIZ, f"../empiricapp-react/assets/fonts/inter/Inter-{peso}.ttf"),
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, tam)
    return ImageFont.load_default(tam)


def abrir(origen):
    for base in (os.path.join(CARPETA, "fuentes"), FIG):
        p = os.path.join(base, origen)
        if os.path.exists(p):
            return ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    sys.exit(f"No está el original: {origen}")


def panel(p, ancho, alto):
    """El panel ya recortado y la función que lleva un punto del original a él."""
    im = abrir(p["origen"])
    W, H = im.size
    d = ImageDraw.Draw(im)
    for t in p.get("tapar", []):
        caja = tuple(round(v * m) for v, m in zip(t[:4], (W, H, W, H)))
        c = t[4] if len(t) > 4 else None
        if c == "borroso":
            im.paste(im.crop(caja).filter(ImageFilter.GaussianBlur(W / 45)), caja[:2])
        else:
            d.rectangle(caja, fill=c or im.getpixel((max(0, caja[0] - 3), min(H - 1, (caja[1] + caja[3]) // 2))))
    x0, y0, x1, y1 = p.get("recorte", [0, 0, 1, 1])
    x0, x1, y0, y1 = x0 * W, x1 * W, y0 * H, y1 * H
    if p.get("ajuste", "llenar") == "llenar":  # se recorta lo que sobre para llenar el panel
        e = max(ancho / (x1 - x0), alto / (y1 - y0))
        cx, cy = p.get("centro", (0.5, 0.5))
        sx, sy = (x1 - x0) - ancho / e, (y1 - y0) - alto / e
        x0, y0 = x0 + sx * cx, y0 + sy * cy
        x1, y1 = x0 + ancho / e, y0 + alto / e
        dx = dy = 0
        r = im.resize((ancho, alto), Image.LANCZOS, box=(x0, y0, x1, y1))
    else:  # entera, sobre su fondo
        e = min(ancho / (x1 - x0), alto / (y1 - y0))
        w, h = round((x1 - x0) * e), round((y1 - y0) * e)
        dx, dy = (ancho - w) // 2, (alto - h) // 2
        r = Image.new("RGB", (ancho, alto), p.get("fondo", "#0B1214"))
        r.paste(im.resize((w, h), Image.LANCZOS, box=(x0, y0, x1, y1)), (dx, dy))
    if e > 1.3:  # una foto pequeña ampliada: un poco de nitidez
        r = r.filter(ImageFilter.UnsharpMask(radius=1.2 * e, percent=70, threshold=2))
    return r, (lambda q: ((q[0] * W - x0) * e + dx, (q[1] * H - y0) * e + dy)), W * e, H * e


def con_borde(d, xy, t, f, c, ancla="mm"):
    d.text(xy, t, font=f, fill=c, anchor=ancla, stroke_width=round(f.size * 0.16), stroke_fill="#081418", align="center")


def marcar(im, marcas, tam, lleva, we, he):
    """Los señaladores, con un borde oscuro debajo: se ven en una foto clara y en una TC."""
    W, H = im.size
    capa = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    g = tam * S / 9  # grosor
    for m in marcas:
        c = m.get("c", AMARILLO)
        P = lambda q: tuple(v * S for v in lleva(q))
        d = ImageDraw.Draw(capa)
        if "zona" in m:
            pts = [P(q) for q in m["zona"]]
            velo = Image.new("RGBA", capa.size, (0, 0, 0, 0))
            rgb = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
            v = ImageDraw.Draw(velo)
            v.polygon(pts, fill=rgb + (m.get("alfa", 95),))
            v.line(pts + pts[:2], fill=rgb + (255,), width=round(g * 0.75), joint="curve")
            capa = Image.alpha_composite(capa, velo)
            d = ImageDraw.Draw(capa)
        elif "linea" in m:
            pts = [P(q) for q in m["linea"]]
            for col, w in (("#081418", g * 2.1), (c, g)):
                d.line(pts, fill=col, width=round(w), joint="curve")
            if m.get("topes"):
                (ax, ay), (bx, by) = pts[0], pts[-1]
                a = math.atan2(by - ay, bx - ax) + math.pi / 2
                k = tam * S * 0.55
                for x, y in (pts[0], pts[-1]):
                    q = [(x - k * math.cos(a), y - k * math.sin(a)), (x + k * math.cos(a), y + k * math.sin(a))]
                    for col, w in (("#081418", g * 2.1), (c, g)):
                        d.line(q, fill=col, width=round(w))
        elif "desde" in m:
            (x1, y1), (x0, y0) = P((m["x"], m["y"])), P(m["desde"])
            a = math.atan2(y1 - y0, x1 - x0)
            k = tam * S * 0.75
            punta = lambda e: [(x1 + e * math.cos(a), y1 + e * math.sin(a))] + [
                (x1 - (k + e) * math.cos(a + s * 0.5), y1 - (k + e) * math.sin(a + s * 0.5)) for s in (1, -1)]
            fin = (x1 - k * 0.7 * math.cos(a), y1 - k * 0.7 * math.sin(a))
            d.line([(x0, y0), fin], fill="#081418", width=round(g * 2.3))
            d.polygon(punta(g * 0.9), fill="#081418")
            d.line([(x0, y0), fin], fill=c, width=round(g * 1.15))
            d.polygon(punta(0), fill=c)
        elif "r" in m or "rx" in m:
            rx = m.get("rx", m.get("r")) * we * S
            ry = m["ry"] * he * S if "ry" in m else rx
            x, y = P((m["x"], m["y"]))
            q = [(x + rx * math.cos(t) * math.cos(b) - ry * math.sin(t) * math.sin(b), y + rx * math.cos(t) * math.sin(b) + ry * math.sin(t) * math.cos(b))
                 for t in [i * math.pi / 60 for i in range(122)] for b in [math.radians(m.get("giro", 0))]]
            for col, w in (("#081418", g * 2.1), (c, g)):
                d.line(q, fill=col, width=round(w), joint="curve")
        if m.get("t"):
            f = fuente(round(tam * S * m.get("tam", 1)))
            tx, ty = m.get("tx"), m.get("ty")
            if tx is None:
                tx, ty = m["desde"] if "desde" in m else (m.get("x", 0.5), m.get("y", 0.5))
                if "desde" in m:  # el rótulo, tras la cola de la flecha
                    dy = 1 if m["desde"][1] > m["y"] else -1
                elif "r" in m or "rx" in m:
                    ty += m["ry"] if "ry" in m else m["r"] * we / he
                    dy = 1
                else:
                    dy = 0
            else:
                dy = 0
            x, y = P((tx, ty))
            y += dy * tam * S * 0.85
            l, a_, r, b_ = d.textbbox((x, y), m["t"], font=f, anchor="mm", stroke_width=round(f.size * 0.16), align="center")
            x += max(0, 8 * S - l) - max(0, r - (W * S - 8 * S))
            y += max(0, 8 * S - a_) - max(0, b_ - (H * S - 8 * S))
            if m.get("fondo"):  # tapa el letrero en otro idioma que ya traía la imagen
                l, a_, r, b_ = d.textbbox((x, y), m["t"], font=f, anchor="mm", align="center")
                q = tam * S * 0.45
                w = max((r - l) / 2 + q, m.get("ancho", 0) * we * S / 2)
                d.rounded_rectangle((x - w, (a_ + b_) / 2 - (b_ - a_) / 2 - q * 0.75, x + w, (a_ + b_) / 2 + (b_ - a_) / 2 + q * 0.75), radius=q, fill="#06161A")
                d.text((x, y), m["t"], font=f, fill=c, anchor="mm", align="center")
            else:
                con_borde(d, (x, y), m["t"], f, c)
    im = im.convert("RGBA")
    im.alpha_composite(capa.resize((W, H), Image.LANCZOS))
    return im.convert("RGB")


def rotular(im, t, tam, arriba=False):
    """El nombre de un panel, en su píldora de noche (abajo a la izquierda)."""
    if not t:
        return im
    W, H = im.size
    while tam > 12 and ImageDraw.Draw(im).multiline_textbbox((0, 0), t, font=fuente(tam))[2] + tam * 2.4 > W:
        tam -= 1  # nunca más ancho que su panel
    f = fuente(tam * S)
    capa = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    l, a, r, b = d.multiline_textbbox((0, 0), t, font=f, spacing=6 * S)
    px, py, m = tam * S * 0.6, tam * S * 0.38, tam * S * 0.5
    ancho, alto = r - l + 2 * px, b - a + 2 * py
    y = m if arriba else H * S - m - alto
    d.rounded_rectangle((m, y, m + ancho, y + alto), radius=tam * S * 0.55, fill=(6, 22, 26, 215))
    d.multiline_text((m + px - l, y + py - a), t, font=f, fill="white", spacing=6 * S)
    im = im.convert("RGBA")
    im.alpha_composite(capa.resize((W, H), Image.LANCZOS))
    return im.convert("RGB")


def componer_uno(p, an, al, tam):
    b = panel(p, an, al)
    return rotular(marcar(b[0], p.get("marcas", []), tam, *b[1:]), p.get("rotulo"), round(tam * 0.92))


def componer(x):
    ps = x["paneles"]
    col = x.get("columnas", len(ps))
    fil = -(-len(ps) // col)
    an, al = x.get("panel", [700, 525])
    hueco = 8 if len(ps) > 1 else 0
    # La letra, en proporción a la imagen entera: en el teléfono mide ~350 px de ancho.
    total = (an * col + hueco * (col - 1), al * fil + hueco * (fil - 1))
    tam = x.get("letra", round(max(total[0], total[1] * 1.1) / 27))
    base = [panel(p, an, al) for p in ps]

    def cuadro(paso=None):
        lienzo = Image.new("RGB", total, "#0B1214")
        for i, (p, b) in enumerate(zip(ps, base)):
            marcas = p.get("marcas", [])
            rot = p.get("rotulo")
            if paso is not None:
                marcas = [marcas[k] for k in paso.get("marcas", {}).get(str(i), [])]
            im = marcar(b[0], marcas, tam, *b[1:]) if marcas else b[0]
            im = rotular(im, rot, round(tam * 0.92), p.get("arriba", False))
            lienzo.paste(im, ((i % col) * (an + hueco), (i // col) * (al + hueco)))
        return lienzo

    destino = os.path.join(SALIDA, x["archivo"])
    if "pasos_paneles" in x:  # el GIF cambia de foto: un cuadro por panel
        x = {**x, "pasos": [{"ms": q["ms"]} for q in x["pasos_paneles"]]}
        cs = [componer_uno(q["panel"], an, al, tam) for q in x["pasos_paneles"]]
    elif "pasos" in x:
        cs = [cuadro(q) for q in x["pasos"]]
    if "pasos" in x:
        k = min(1, 900 / total[0])
        cs = [c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS) for c in cs]
        muestra = Image.new("RGB", (cs[0].width, cs[0].height * min(3, len(cs))))
        for i, c in enumerate(cs[-3:]):
            muestra.paste(c, (0, i * c.height))
        # los colores de los señaladores, siempre en la paleta: en una TC gris se perdían
        d = ImageDraw.Draw(muestra)
        for i, c in enumerate((AMARILLO, CIAN, ROSA, "#081418")):
            d.rectangle((0, i * muestra.height // 16, muestra.width, (i + 1) * muestra.height // 16), fill=c)
        pal = muestra.quantize(255, method=Image.MEDIANCUT)
        cs = [c.quantize(palette=pal, dither=Image.FLOYDSTEINBERG) for c in cs]
        cs[0].save(destino, save_all=True, append_images=cs[1:], duration=[p.get("ms", 1800) for p in x["pasos"]], loop=0, optimize=True)
        return cs[0].size
    im = cuadro()
    if max(im.size) > 1600:
        im.thumbnail((1600, 1600), Image.LANCZOS)
    for q in (88, 82, 76, 70):
        im.save(destino, quality=q, subsampling=0 if q > 80 else 2, optimize=True, progressive=True)
        if os.path.getsize(destino) < 300_000:
            break
    return im.size


def creditos_de(x, originales):
    """Un crédito por original; si son varios, cada uno dice qué parte de la lámina es suya."""
    r = {}
    for p in x["paneles"] + [q["panel"] for q in x.get("pasos_paneles", [])]:
        o = originales.get(p["origen"]) or sys.exit(f'{x["archivo"]}: {p["origen"]} no tiene su ficha en originales.json')
        if o["licencia"] not in LICENCIAS:
            sys.exit(f'{p["origen"]}: licencia que no permite el uso comercial, o sin comprobar: {o["licencia"]}')
        c = r.setdefault(o["url"], {**o, "partes": []})
        parte = (p.get("parte") or (p.get("rotulo") or "").replace("\n", " ").split(" · ")[0]).strip()
        if parte and parte not in c["partes"]:
            c["partes"].append(parte)
    n = len(r)
    # «Compartir igual»: la versión editada va con la misma licencia, y se dice
    igual = next((o["licencia"] for o in r.values() if "BY-SA" in o["licencia"]), None)
    cambios = x.get("cambios", "recortada y rotulada en español") + (f"; la versión editada se comparte con {igual}" if igual else "")
    return [{k: v for k, v in {"parte": ", ".join(c["partes"]) if n > 1 else None, "autor": c["autor"], "fuente": c["fuente"], "url": c["url"], "licencia": c["licencia"],
                               "licencia_url": LICENCIAS[c["licencia"]], "cambios": cambios if i == n - 1 else None}.items() if v}
            for i, c in enumerate(r.values())]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("calculadoras", nargs="*")
    a.add_argument("--hoja")
    a.add_argument("--sin-json", action="store_true", help="sólo las imágenes, sin tocar las calculadoras")
    o = a.parse_args()
    todas = json.load(open(os.path.join(CARPETA, "imagenes.json"), encoding="utf8"))
    originales = json.load(open(os.path.join(CARPETA, "originales.json"), encoding="utf8"))
    for x in todas:
        x["creditos"] = creditos_de(x, originales)
    os.makedirs(SALIDA, exist_ok=True)
    donde = lambda x: [e if isinstance(e, dict) else {"calc": e} for e in x["en"]]
    pedidas = [x for x in todas if not o.calculadoras or any(e["calc"] in o.calculadoras for e in donde(x))]
    for x in pedidas:
        x["_tam"] = componer(x)
        print(f'{x["archivo"]}  {x["_tam"][0]}×{x["_tam"][1]}  {os.path.getsize(os.path.join(SALIDA, x["archivo"])) // 1024} KB')
    # El registro de créditos, entero
    creditos = {x["archivo"]: {"origen": "tercero", "creditos": x["creditos"], "originales": sorted({p["origen"] for p in x["paneles"]})} for x in todas}
    json.dump(creditos, open(os.path.join(SALIDA, "creditos.json"), "w", encoding="utf8"), ensure_ascii=False, indent=2)
    if not o.sin_json:
        calcs = sorted({e["calc"] for x in pedidas for e in donde(x)})
        for calc in calcs:
            ruta = os.path.join(RAIZ, f"data/calculadoras/{calc}.json")
            crudo = open(ruta, encoding="utf8").read()
            d = json.loads(crudo)
            lista = []
            for x in todas:
                for e in donde(x):
                    if e["calc"] != calc:
                        continue
                    y = {**x, **e}
                    with Image.open(os.path.join(SALIDA, x["archivo"])) as im:
                        prop = round(im.width / im.height, 3)
                    c = x["creditos"]
                    lista.append({k: v for k, v in {"url": URL + x["archivo"], "titulo": y["titulo"], "pie": y.get("pie"), "info": y.get("info"), "proporcion": prop,
                                                    "posicion": y.get("posicion"), "credito": c[0] if len(c) == 1 else c}.items() if v})
            nuevo = {}
            for k, v in d.items():
                if k in ("imagenes", "imagenTopUrl", "imagenBottomUrl"):
                    continue
                nuevo[k] = v
            nuevo["imagenes"] = lista
            sangria = 2 if '\n  "' in crudo else 4
            open(ruta, "w", encoding="utf8").write(json.dumps(nuevo, ensure_ascii=False, indent=sangria) + ("\n" if crudo.endswith("\n") else ""))
    if o.hoja:
        A = 620
        minis = []
        for x in pedidas:
            im = Image.open(os.path.join(SALIDA, x["archivo"]))
            if getattr(im, "n_frames", 1) > 1:
                im.seek(im.n_frames - 1)
            im = im.convert("RGB")
            im.thumbnail((A, 520), Image.LANCZOS)
            minis.append((x["archivo"], im))
        C = 3
        filas = [minis[i:i + C] for i in range(0, len(minis), C)]
        altos = [max(m.height for _, m in f) + 26 for f in filas]
        t = Image.new("RGB", (C * (A + 8), sum(altos)), "white")
        y = 0
        for f, h in zip(filas, altos):
            for i, (n, m) in enumerate(f):
                t.paste(m, (i * (A + 8), y + 20))
                ImageDraw.Draw(t).text((i * (A + 8) + 4, y + 2), n, fill="#b00", font=fuente(14))
            y += h
        t.save(o.hoja, quality=85)


if __name__ == "__main__":
    main()
