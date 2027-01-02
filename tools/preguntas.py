#!/usr/bin/env python3
"""«La pregunta del día»: lo que no puede salir y lo que falta.

Las preguntas viven en data/preguntas (banco/, calendario.json, imagenes/) y la
app y la web las leen de `main`. El formato está en praxis/docs/preguntas_json.md;
aquí se comprueba antes de que llegue a nadie, en dos niveles:

- **Errores**: lo que da una pregunta equivocada, sin respaldo o que no abre.
  Dos correctas, una opción sin su porqué, ninguna cita, un paso de algoritmo
  que ya no existe, una foto sin licencia, una pregunta sin revisar en el
  calendario… Con uno solo, el envío falla.
- **Avisos**: lo que conviene mirar antes de programarla. La correcta es la más
  larga, una palabra que la delata, el mismo tema dos días seguidos…

Uso:
  python3 tools/preguntas.py                   tablero: el banco y el calendario
  python3 tools/preguntas.py 0002              detalle de una (o varias)
  python3 tools/preguntas.py --chequeo         sólo errores; sale con 1
  python3 tools/preguntas.py --dias 14         sale con 1 si quedan menos días programados
  python3 tools/preguntas.py --citas [0002]    busca cada cita en el PDF que abre (con red)
  python3 tools/preguntas.py --hoja salida.html [0002 …]   la hoja para el médico que revisa

Sin dependencias: sólo la biblioteca estándar (`--citas` usa pdftotext).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import struct
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "data" / "preguntas"
RAW = "https://raw.githubusercontent.com/cosmicalotter/assets-medly/main/"

VERSION = 1
ESTADOS = ("borrador", "revisada", "retirada")
NIVELES = ("pregrado", "internado", "residencia")
CATEGORIAS = ("Diagnóstico", "Estudio inicial", "Gravedad", "Tratamiento", "Urgencia", "Prevención")
LETRAS = ("a", "b", "c", "d")
#: Con cuántas revisadas se lanza y cuántos días programados son pocos.
LANZAMIENTO = 30
DIAS_MINIMOS = 14
#: Cada cuánto, como mucho, se vuelve a mirar una pregunta revisada.
VIGENCIA = 366

LLAVES = {"version", "id", "estado", "especialidad", "tema", "nivel", "enunciado", "datos", "laboratorios", "pregunta", "opciones",
          "categoria", "pista", "explicacion", "aprendizaje", "imagenes", "aprende_mas", "referencias", "revision"}
OPCIONALES = {"datos", "laboratorios", "imagenes"}
LLAVES_OPCION = {"id", "texto", "correcta", "porque"}
LLAVES_IMAGEN = {"momento", "url", "titulo", "alt", "pie", "proporcion", "credito"}
LLAVES_CREDITO = {"autor", "fuente", "url", "licencia", "licencia_url", "cambios"}
LLAVES_REFERENCIA = {"titulo", "fuente", "anio", "paginas", "texto", "url"}
LLAVES_REVISION = {"escrita_por", "revisada_por", "fecha", "repasar_antes_de"}

#: (mínimo, máximo) de letras: lo que cabe en un teléfono angosto sin cortarse.
LARGOS = {"tema": (3, 32), "enunciado": (120, 480), "pregunta": (12, 110), "pista": (40, 130), "explicacion": (180, 620), "aprendizaje": (60, 240)}
LARGO_OPCION = (4, 90)
LARGO_PORQUE = (60, 300)
LARGO_DATO = {"nombre": (2, 24), "valor": (1, 28)}
#: Lo que se ve de una vez y lo que va plegado bajo «Laboratorios».
CUANTOS = {"datos": 3, "laboratorios": 6}
DE_LABORATORIO = re.compile(r"(mg|g|ng|pg|µg|mcg)/d?m?L\b|m?Eq/L|mmol/L|U/L|UI/m?L|/mm³|\bfL\b|\b(pH|INR|hCG|troponina|hemoglobina|hematocrito|plaquetas|leucocitos)\b", re.I)
#: De cada diez preguntas, en cuántas se ve una foto antes de responder.
CON_FOTO = 0.7
#: Lo que se lee antes de responder: menos de un minuto.
PALABRAS_ANTES = 160
PESO_IMAGEN = 400_000
#: Aquí no vale CC BY-SA: obligaría a publicar igual la pregunta que la lleva.
LICENCIA = re.compile(r"^(CC0|Dominio público|CC BY \d\.\d)$")
FORMATO_ID = re.compile(r"^\d{4}-[a-z0-9]+(-[a-z0-9]+)*$")
PROHIBIDAS = re.compile(r"\b(todas las anteriores|ninguna de las anteriores|todas son correctas|ninguna es correcta|a y b|excepto)\b", re.I)
NEGATIVA = re.compile(r"\b(?:(?i:cu[aá]l(?:es)? no|incorrect[ao]s?|falsas?)|NO)\b")
ABSOLUTAS = re.compile(r"\b(siempre|nunca|jam[aá]s|[uú]nicamente)\b", re.I)
#: La app sugiere «según la guía»: en una tienda no es un dispositivo médico.
NO_SE_DICE = re.compile(r"\b(validad[ao]s?|te diagnostica\w*)\b", re.I)
VACIAS = {"para", "como", "entre", "junto", "hasta", "sobre", "desde", "durante", "antes", "despues"}


@dataclass
class Informe:
    id: str
    datos: dict = field(default_factory=dict)
    errores: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)


# --- utilidades ---------------------------------------------------------------


def hoy() -> date:
    """El día de la pregunta: va de 3 a. m. a 3 a. m. de Bogotá (UTC-5, sin horario de verano)."""
    return datetime.now(timezone(timedelta(hours=-8))).date()


def fecha(texto) -> date | None:
    try:
        return date.fromisoformat(texto) if isinstance(texto, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", texto) else None
    except ValueError:
        return None


def sin_tildes(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", t.lower()) if not unicodedata.combining(c))


def claves(t: str) -> set[str]:
    return {p for p in re.findall(r"[a-z]{4,}", sin_tildes(t)) if p not in VACIAS}


def texto(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


def letra(d: dict) -> str:
    ops = d.get("opciones")
    return next((o.get("id", "?") for o in ops if isinstance(o, dict) and o.get("correcta") is True), "?") if isinstance(ops, list) else "?"


def leer(ruta: Path) -> tuple[dict, list[str]]:
    """El JSON y sus llaves repetidas: `json` se queda con la última sin decir nada."""
    repetidas: list[str] = []

    def unir(pares):
        cuenta = Counter(k for k, _ in pares)
        repetidas.extend(k for k, n in cuenta.items() if n > 1)
        return dict(pares)

    datos = json.loads(ruta.read_text(encoding="utf-8"), object_pairs_hook=unir)
    if not isinstance(datos, dict):
        raise ValueError("no es un objeto")
    return datos, repetidas


def local(url: str, raiz: Path) -> Path | None:
    """El archivo del repositorio que sirve esa URL de `main`, sin dejar salir de él."""
    if not isinstance(url, str) or not url.startswith(RAW):
        return None
    ruta = (raiz / url[len(RAW):]).resolve()
    return ruta if ruta.is_relative_to(raiz.resolve()) else None


def medida(ruta: Path) -> tuple[int, int] | None:
    """Ancho y alto de un JPG, PNG, GIF o WebP; None si no abre como imagen."""
    b = ruta.read_bytes()
    try:
        if b[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", b[16:24])
        if b[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack("<HH", b[6:10])
        if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
            if b[12:16] == b"VP8X":
                return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
            if b[12:16] == b"VP8L":
                n = int.from_bytes(b[21:25], "little")
                return 1 + (n & 0x3FFF), 1 + ((n >> 14) & 0x3FFF)
            return tuple(x & 0x3FFF for x in struct.unpack("<HH", b[26:30]))  # type: ignore[return-value]
        if b[:2] == b"\xff\xd8":
            i = 2
            while i < len(b) - 9:
                if b[i] != 0xFF:
                    i += 1
                    continue
                m = b[i + 1]
                if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                    alto, ancho = struct.unpack(">HH", b[i + 5:i + 9])
                    return ancho, alto
                i += 2 if m in (0xFF, 0x01) or 0xD0 <= m <= 0xD8 else 2 + int.from_bytes(b[i + 2:i + 4], "big")
    except (struct.error, IndexError):
        pass
    return None


# --- una pregunta -------------------------------------------------------------


def chequear_llaves(donde: str, obj, todas: set[str], opcionales: set[str], e: list[str]) -> bool:
    if not isinstance(obj, dict):
        e.append(f"{donde}: no es un objeto")
        return False
    for k in sorted(todas - opcionales - obj.keys()):
        e.append(f"{donde}: falta «{k}»")
    for k in sorted(obj.keys() - todas):
        e.append(f"{donde}: «{k}» no existe en el formato")
    return True


def chequear_largo(donde: str, v, limites: tuple[int, int], e: list[str]) -> None:
    if not texto(v):
        e.append(f"{donde}: está vacío")
    elif not limites[0] <= len(v) <= limites[1]:
        e.append(f"{donde}: {len(v)} letras (van de {limites[0]} a {limites[1]})")


def chequear_opciones(d: dict, inf: Informe) -> None:
    e, a = inf.errores, inf.avisos
    ops = d.get("opciones")
    if not isinstance(ops, list) or len(ops) != 4 or not all(isinstance(o, dict) for o in ops):
        e.append("opciones: van cuatro, ni más ni menos")
        return
    if [o.get("id") for o in ops] != list(LETRAS):
        e.append("opciones: los id van a, b, c, d, en ese orden")
    correctas = [o for o in ops if o.get("correcta") is True]
    if len(correctas) != 1:
        e.append(f"opciones: hay {len(correctas)} correctas y tiene que haber una")
    for o in ops:
        donde = f"opción {o.get('id', '?')}"
        bien = o.get("correcta") is True
        chequear_llaves(donde, o, LLAVES_OPCION, {"porque"} if bien else set(), e)
        if not isinstance(o.get("correcta"), bool):
            e.append(f"{donde}: «correcta» es true o false")
        chequear_largo(f"{donde}, texto", o.get("texto"), LARGO_OPCION, e)
        if not bien:
            chequear_largo(f"{donde}, porqué", o.get("porque"), LARGO_PORQUE, e)
        elif "porque" in o:
            e.append(f"{donde}: es la correcta; su porqué va en «explicacion»")
        if texto(o.get("texto")):
            if PROHIBIDAS.search(o["texto"]):
                e.append(f"{donde}: «{PROHIBIDAS.search(o['texto'])[0]}» no va en una opción")
            if ABSOLUTAS.search(o["texto"]):
                a.append(f"{donde}: «{ABSOLUTAS.search(o['texto'])[0]}» la delata como falsa")
    textos = [o.get("texto") for o in ops]
    if len(correctas) != 1 or not all(texto(t) for t in textos):
        return
    if len({sin_tildes(t) for t in textos}) < 4:
        e.append("opciones: dos dicen lo mismo")
    largos = sorted(len(t) for t in textos)
    bien = correctas[0]["texto"]
    if largos[-1] > largos[0] * 2:
        e.append(f"opciones: una mide el doble que otra ({largos[0]} y {largos[-1]} letras)")
    if len(bien) == largos[-1] and len(bien) > largos[-2] * 1.25:
        a.append("la correcta es la más larga: se nota sin saber")
    # Una pista: las tres falsas comparten algo que la correcta no tiene, o la
    # correcta repite una palabra del caso que ninguna otra lleva.
    malas = [claves(t) for t in textos if t != bien]
    comun = set.intersection(*malas) - claves(bien)
    if comun:
        e.append(f"opciones: las tres falsas dicen «{', '.join(sorted(comun))}» y la correcta no; se adivina sin saber")
    eco = (claves(bien) - set.union(*malas)) & claves(f"{d.get('enunciado', '')} {d.get('pregunta', '')}")
    if eco:
        a.append(f"sólo la correcta repite «{', '.join(sorted(eco))}», que está en el caso")


def chequear_pista(d: dict, inf: Informe) -> None:
    """La pista dice dónde mirar, no qué responder."""
    ops = [o for o in d.get("opciones") or [] if isinstance(o, dict) and texto(o.get("texto"))] if isinstance(d.get("opciones"), list) else []
    bien = [claves(o["texto"]) for o in ops if o.get("correcta") is True]
    if not texto(d.get("pista")) or len(bien) != 1:
        return
    dicho = claves(d["pista"]) & (bien[0] - set().union(*(claves(o["texto"]) for o in ops if o.get("correcta") is not True)))
    if dicho:
        inf.errores.append(f"pista: dice «{', '.join(sorted(dicho))}», que sólo está en la respuesta")


def chequear_imagenes(d: dict, inf: Informe, raiz: Path) -> None:
    e, a = inf.errores, inf.avisos
    imgs = d.get("imagenes", [])
    if not isinstance(imgs, list):
        e.append("imagenes: es una lista")
        return
    if len(imgs) > 2:
        a.append("lleva más de dos imágenes: ¿caben en un minuto?")
    bien = next((o for o in d.get("opciones") or [] if isinstance(o, dict) and o.get("correcta") is True), {})
    for n, im in enumerate(imgs, 1):
        donde = f"imagen {n}"
        if not chequear_llaves(donde, im, LLAVES_IMAGEN, set(), e):
            continue
        for k in ("titulo", "alt", "pie"):
            if not texto(im.get(k)):
                e.append(f"{donde}: falta «{k}»")
        cred = im.get("credito")
        if chequear_llaves(f"{donde}, crédito", cred, LLAVES_CREDITO, set(), e):
            for k in sorted(LLAVES_CREDITO):
                if not texto(cred.get(k)):
                    e.append(f"{donde}, crédito: falta «{k}»")
            if not LICENCIA.match(str(cred.get("licencia", ""))):
                e.append(f"{donde}: la licencia «{cred.get('licencia')}» no sirve (sólo dominio público, CC0 o CC BY)")
        if im.get("momento") not in ("enunciado", "explicacion"):
            e.append(f"{donde}: «momento» es enunciado o explicacion")
        elif im["momento"] == "enunciado":
            if re.search(r"rotul|señal|flech", str((cred or {}).get("cambios", "")) if isinstance(cred, dict) else "", re.I):
                e.append(f"{donde}: va en el enunciado y está rotulada: daría la respuesta")
            dicho = claves(" ".join(str(im.get(k, "")) for k in ("titulo", "alt", "pie"))) & claves(str(bien.get("texto", "")))
            if dicho:
                e.append(f"{donde}: su texto dice «{', '.join(sorted(dicho))}», que es de la respuesta")
        ruta = local(im.get("url"), raiz)
        if ruta is None:
            e.append(f"{donde}: la URL no es la raw de este repositorio en main")
        elif not ruta.is_file():
            e.append(f"{donde}: no existe {ruta.relative_to(raiz.resolve())}")
        else:
            m = medida(ruta)
            if not m or not all(m):
                e.append(f"{donde}: {ruta.name} no abre como JPG, PNG, WebP ni GIF")
            elif not isinstance(im.get("proporcion"), (int, float)) or abs(im["proporcion"] - m[0] / m[1]) > 0.02:
                e.append(f"{donde}: «proporcion» es {im.get('proporcion')} y la imagen mide {m[0]}×{m[1]} ({m[0] / m[1]:.3f})")
            elif m[0] < 600:
                a.append(f"{donde}: mide {m[0]} de ancho; en el teléfono se ve borrosa (600 o más)")
            if ruta.stat().st_size > PESO_IMAGEN:
                a.append(f"{donde}: pesa {ruta.stat().st_size // 1000} kB (hasta {PESO_IMAGEN // 1000})")
            if ruta.parent == (raiz / "data/preguntas/imagenes").resolve():
                creditos = raiz / "data/preguntas/imagenes/creditos.json"
                if not creditos.is_file() or ruta.name not in json.loads(creditos.read_text(encoding="utf-8")):
                    e.append(f"{donde}: {ruta.name} no está en creditos.json")


def chequear_aprende(d: dict, inf: Informe, raiz: Path) -> None:
    e = inf.errores
    ap = d.get("aprende_mas")
    if not isinstance(ap, dict) or ap.get("tipo") not in ("algoritmo", "calculadora"):
        e.append("aprende_mas: «tipo» es algoritmo o calculadora")
        return
    chequear_llaves("aprende_mas", ap, {"tipo", "archivo", "paso"}, set() if ap["tipo"] == "algoritmo" else {"paso"}, e)
    ruta = local(ap.get("archivo"), raiz)
    if ruta is None or not ruta.is_file():
        e.append(f"aprende_mas: no existe {ap.get('archivo')}")
        return
    if ap["tipo"] == "algoritmo":
        alg = json.loads(ruta.read_text(encoding="utf-8"))
        if alg.get("oculto"):
            e.append(f"aprende_mas: {ruta.name} está oculto; la app no lo abre")
        if ap.get("paso") not in (alg.get("nodos") or {}):
            e.append(f"aprende_mas: {ruta.name} no tiene el paso «{ap.get('paso')}»")


def chequear_referencias(d: dict, inf: Informe) -> None:
    import fuentes

    e = inf.errores
    refs = d.get("referencias")
    if not isinstance(refs, list) or not refs:
        e.append("referencias: hace falta al menos una cita literal")
        return
    for n, r in enumerate(refs, 1):
        donde = f"referencia {n}"
        if not chequear_llaves(donde, r, LLAVES_REFERENCIA, set(), e):
            continue
        for k in sorted(LLAVES_REFERENCIA):
            if not texto(r.get(k)):
                e.append(f"{donde}: falta «{k}»")
        if texto(r.get("texto")) and not 8 <= len(r["texto"].split()) <= 45:
            e.append(f"{donde}: la cita tiene {len(r['texto'].split())} palabras (van de 8 a 45)")
        url = str(r.get("url", ""))
        if not re.match(r"https://\S+$", url):
            e.append(f"{donde}: la URL no empieza por https:// o lleva espacios")
        elif fuentes.es_pdf(url) and fuentes.pagina_fragmento(url) is None:
            e.append(f"{donde}: un PDF lleva «#page=N», la página física donde está la cita")


def chequear_revision(d: dict, inf: Informe) -> None:
    e = inf.errores
    rev = d.get("revision")
    if not chequear_llaves("revision", rev, LLAVES_REVISION | {"dudas"}, {"dudas"}, e):
        return
    dudas = rev.get("dudas", [])
    if not isinstance(dudas, list) or not all(texto(x) for x in dudas):
        e.append("revision: «dudas» es una lista de frases")
    if d.get("estado") != "revisada":
        if d.get("estado") == "borrador" and texto(rev.get("revisada_por")):
            e.append("revision: tiene quién la revisó, pero sigue en borrador")
        return
    if not texto(rev.get("revisada_por")):
        e.append("revision: una revisada lleva el nombre de quien la revisó")
    if dudas:
        e.append("revision: quedan dudas sin resolver; se resuelven y se quitan")
    cuando, hasta = fecha(rev.get("fecha")), fecha(rev.get("repasar_antes_de"))
    if not cuando or cuando > hoy():
        e.append("revision: «fecha» es el día en que se revisó (AAAA-MM-DD)")
    if not hasta or (cuando and not cuando < hasta <= cuando + timedelta(days=VIGENCIA)):
        e.append("revision: «repasar_antes_de» va después de «fecha» y a no más de un año")


def revisar(ruta: Path, raiz: Path = RAIZ) -> Informe:
    inf = Informe(ruta.stem)
    e, a = inf.errores, inf.avisos
    try:
        d, repetidas = leer(ruta)
    except (ValueError, UnicodeDecodeError) as x:
        e.append(f"no se puede leer: {x}")
        return inf
    inf.datos = d
    if repetidas:
        e.append(f"llaves repetidas: {', '.join(sorted(set(repetidas)))}")
    chequear_llaves("pregunta", d, LLAVES, OPCIONALES, e)
    if d.get("version") != VERSION:
        e.append(f"version: es {VERSION}")
    if not FORMATO_ID.match(str(d.get("id", ""))) or d.get("id") != ruta.stem:
        e.append("id: cuatro cifras y un nombre corto en minúsculas, igual al del archivo")
    if d.get("estado") not in ESTADOS:
        e.append(f"estado: es {', '.join(ESTADOS)}")
    if d.get("nivel") not in NIVELES:
        e.append(f"nivel: es {', '.join(NIVELES)}")
    if d.get("categoria") not in CATEGORIAS:
        e.append(f"categoria: es {', '.join(CATEGORIAS)}")
    if not texto(d.get("especialidad")):
        e.append("especialidad: está vacía")
    for k, limites in LARGOS.items():
        chequear_largo(k, d.get(k), limites, e)
    datos = []
    for lista, cuantos in CUANTOS.items():
        xs = d.get(lista, [])
        if not isinstance(xs, list) or len(xs) > cuantos or (lista in d and not xs):
            e.append(f"{lista}: una lista de 1 a {cuantos}; si no hay, la llave no va")
            continue
        datos += xs
        for n, x in enumerate(xs, 1):
            if chequear_llaves(f"{lista} {n}", x, {"nombre", "valor"}, set(), e):
                for k, limites in LARGO_DATO.items():
                    chequear_largo(f"{lista} {n}, {k}", x.get(k), limites, e)
                if lista == "datos" and DE_LABORATORIO.search(f"{x.get('nombre')} {x.get('valor')}"):
                    e.append(f"datos: «{x.get('nombre')}» es de laboratorio; va en «laboratorios», que sale plegado")
    if texto(d.get("pregunta")):
        if not d["pregunta"].strip().endswith("?"):
            e.append("pregunta: termina en «?»")
        if PROHIBIDAS.search(d["pregunta"]) or NEGATIVA.search(d["pregunta"]):
            e.append("pregunta: va en positivo, sin «excepto» ni «cuál no»")
    chequear_opciones(d, inf)
    chequear_pista(d, inf)
    chequear_imagenes(d, inf, raiz)
    chequear_aprende(d, inf, raiz)
    chequear_referencias(d, inf)
    chequear_revision(d, inf)
    visible = json.dumps({k: v for k, v in d.items() if k not in ("revision", "referencias")}, ensure_ascii=False)
    if NO_SE_DICE.search(visible):
        e.append(f"no se dice «{NO_SE_DICE.search(visible)[0]}»")
    if "TODO" in visible:
        e.append("queda un «TODO»")
    ops = [o for o in d.get("opciones") or [] if isinstance(o, dict)] if isinstance(d.get("opciones"), list) else []
    antes = " ".join([str(d.get("enunciado", "")), str(d.get("pregunta", ""))] + [str(o.get("texto", "")) for o in ops]
                     + [f"{x.get('nombre', '')} {x.get('valor', '')}" for x in datos if isinstance(x, dict)])
    if len(antes.split()) > PALABRAS_ANTES:
        e.append(f"se leen {len(antes.split())} palabras antes de responder (hasta {PALABRAS_ANTES}: un minuto largo)")
    return inf


# --- el banco y el calendario -------------------------------------------------


def revisar_banco(infs: list[Informe], raiz: Path) -> Informe:
    """Lo que sólo se ve mirándolas todas: letras, números repetidos, fotos sueltas."""
    b = Informe("banco")
    numeros = Counter(i.id[:4] for i in infs)
    for n, veces in numeros.items():
        if veces > 1:
            b.errores.append(f"el número {n} lo llevan {veces} preguntas")
    vivas = [i for i in infs if i.datos.get("estado") != "retirada"]
    letras = Counter(letra(i.datos) for i in vivas)
    if len(vivas) >= 8:
        for x in LETRAS:
            if not 0.1 <= letras[x] / len(vivas) <= 0.4:
                b.errores.append(f"la «{x}» es la correcta en {letras[x]} de {len(vivas)}: se reparten (entre el 10 y el 40 %)")
    con_foto = sum(any(isinstance(im, dict) and im.get("momento") == "enunciado" for im in i.datos.get("imagenes") or []) for i in vivas)
    if len(vivas) >= 8 and con_foto < CON_FOTO * len(vivas):
        b.avisos.append(f"sólo {con_foto} de {len(vivas)} llevan una foto en el caso (al menos {CON_FOTO:.0%})")
    carpeta = raiz / "data/preguntas/imagenes"
    usadas = {Path(str(im.get("url", ""))).name for i in infs for im in i.datos.get("imagenes") or [] if isinstance(im, dict)}
    creditos = json.loads((carpeta / "creditos.json").read_text(encoding="utf-8")) if (carpeta / "creditos.json").is_file() else {}
    for f in sorted(carpeta.glob("*")) if carpeta.is_dir() else []:
        if f.name != "creditos.json" and f.name not in creditos:
            b.errores.append(f"imagenes/{f.name} no tiene crédito en creditos.json")
        if f.name != "creditos.json" and f.name not in usadas:
            b.avisos.append(f"imagenes/{f.name} no la usa ninguna pregunta")
    for nombre in creditos:
        if not (carpeta / nombre).is_file():
            b.errores.append(f"creditos.json nombra {nombre}, que no existe")
    return b


def programados(dias: dict, desde: date) -> int:
    """Días seguidos con pregunta a partir de ese, contándolo."""
    n = 0
    while (desde + timedelta(days=n)).isoformat() in dias:
        n += 1
    return n


def revisar_calendario(infs: list[Informe], raiz: Path, dia: date | None = None) -> tuple[Informe, dict]:
    c = Informe("calendario")
    e, a = c.errores, c.avisos
    dia = dia or hoy()
    ruta = raiz / "data/preguntas/calendario.json"
    try:
        cal, repetidas = leer(ruta)
    except (OSError, ValueError) as x:
        e.append(f"no se puede leer: {x}")
        return c, {}
    for k in sorted(set(repetidas)):
        e.append(f"la fecha {k} está repetida" if fecha(k) else f"«{k}» está repetida")
    chequear_llaves("calendario", cal, {"version", "dias", "reserva", "retiradas"}, {"retiradas"}, e)
    if cal.get("version") != VERSION:
        e.append(f"version: es {VERSION}")
    dias, reserva = cal.get("dias"), cal.get("reserva")
    if not isinstance(dias, dict) or not isinstance(reserva, list):
        e.append("«dias» es un objeto de fechas y «reserva», una lista")
        return c, {}
    banco = {i.id: i.datos for i in infs}
    for f, q in [*dias.items(), *(("reserva", q) for q in reserva)]:
        cuando = fecha(f)
        if f != "reserva" and not cuando:
            e.append(f"«{f}» no es una fecha (AAAA-MM-DD)")
            continue
        if q not in banco:
            e.append(f"{f}: no existe la pregunta «{q}»")
            continue
        if cuando and cuando < dia:
            if banco[q].get("estado") == "borrador":
                e.append(f"{f}: salió {q}, que nadie ha revisado")
            continue  # lo ya publicado no se reescribe: una retirada puede quedar en su día
        if banco[q].get("estado") != "revisada":
            e.append(f"{f}: {q} está en {banco[q].get('estado')}; sólo se programa una revisada")
            continue
        hasta = fecha((banco[q].get("revision") or {}).get("repasar_antes_de"))
        if hasta and (cuando or dia) >= hasta:
            e.append(f"{f}: {q} se debía repasar antes del {hasta}")
    # La web y la app no leen todo el banco: lo retirado se les dice aquí.
    retiradas = cal.get("retiradas", [])
    if not isinstance(retiradas, list):
        e.append("«retiradas» es una lista")
        retiradas = []
    fuera = {q for q, d in banco.items() if d.get("estado") == "retirada"}
    for q in sorted(fuera - set(map(str, retiradas))):
        e.append(f"falta {q} en «retiradas»: sin eso se sigue ofreciendo a quien ya la tenía guardada")
    for q in sorted(set(map(str, retiradas)) - fuera):
        e.append(f"retiradas: {q} no está retirada en el banco")
    for q, n in Counter([*dias.values(), *reserva]).items():
        if n > 1:
            e.append(f"{q} sale {n} veces")
    fechas = sorted(x for x in map(fecha, dias) if x)
    futuras = [x for x in fechas if x >= dia]
    if fechas and futuras:
        huecos = [futuras[0] + timedelta(days=n) for n in range((futuras[-1] - futuras[0]).days)]
        for h in huecos:
            if h not in futuras:
                (a if reserva else e).append(f"{h} no tiene pregunta" + ("; la cubre la reserva" if reserva else " y no hay reserva"))
    orden = [(x, banco.get(dias[x.isoformat()], {})) for x in futuras]
    for i in range(len(orden) - 1):
        (x, p), (y, q) = orden[i], orden[i + 1]
        if p.get("tema") and p.get("tema") == q.get("tema"):
            a.append(f"{x} y {y} son del mismo tema ({p['tema']})")
    for i in range(len(orden) - 3):
        if len({letra(p) for _, p in orden[i:i + 4]}) == 1:
            e.append(f"desde el {orden[i][0]}, cuatro seguidas con la «{letra(orden[i][1])}» de correcta")
    # Antes de lanzar el calendario está vacío: ahí no hay nada que se acabe.
    if fechas and (n := programados(dias, dia)) < DIAS_MINIMOS:
        a.append(f"quedan {n} días programados (menos de {DIAS_MINIMOS}): faltan preguntas")
    return c, cal


def todo(raiz: Path = RAIZ, dia: date | None = None) -> tuple[list[Informe], Informe, Informe, dict]:
    infs = [revisar(r, raiz) for r in sorted((raiz / "data/preguntas/banco").glob("*.json"))]
    cal, datos = revisar_calendario(infs, raiz, dia)
    return infs, revisar_banco(infs, raiz), cal, datos


# --- lo que se enseña ---------------------------------------------------------


def tablero(infs: list[Informe], banco: Informe, cal: Informe, datos: dict) -> str:
    filas = [f"{'pregunta':<36} {'especialidad':<18} {'nivel':<11} {'estado':<9} foto ok  err avi"]
    for i in infs:
        d = i.datos
        filas.append(f"{i.id:<36} {str(d.get('especialidad', '?')):<18} {str(d.get('nivel', '?')):<11} "
                     f"{str(d.get('estado', '?')):<9} {'sí' if any(im.get('momento') == 'enunciado' for im in d.get('imagenes') or []) else 'no':<4} {letra(d):<3} {len(i.errores):>3} {len(i.avisos):>3}")
    estados = Counter(str(i.datos.get("estado")) for i in infs)
    listas = estados["revisada"]
    filas += ["", f"{len(infs)} preguntas: {estados['borrador']} en borrador, {listas} con revisión y {estados['retirada']} fuera de uso."]
    if not datos.get("dias"):
        filas.append(f"Calendario vacío. Para lanzar: {listas} de {LANZAMIENTO} revisadas.")
    else:
        filas.append(f"Programados desde hoy: {programados(datos['dias'], hoy())} días. Reserva: {len(datos.get('reserva', []))}.")
    for i in (banco, cal):
        filas += [f"{i.id}: ERROR: {x}" for x in i.errores] + [f"{i.id}: aviso: {x}" for x in i.avisos]
    return "\n".join(filas)


def detalle(i: Informe) -> str:
    filas = [f"{i.id}  ({i.datos.get('estado', '?')}, correcta: {letra(i.datos)})"]
    filas += [f"  ERROR: {x}" for x in i.errores] + [f"  aviso: {x}" for x in i.avisos]
    filas += [f"  para el médico: {x}" for x in (i.datos.get("revision") or {}).get("dudas", [])]
    return "\n".join(filas if len(filas) > 1 else [*filas, "  sin errores ni avisos"])


def comprobar_citas(infs: list[Informe]) -> int:
    """Cada cita, en el PDF que abre y en la página que dice. Lo que no es PDF se lista."""
    import tempfile

    import fuentes

    indices: dict[str, object] = {}
    malas = 0
    with tempfile.TemporaryDirectory() as tmp:
        for i in infs:
            print(i.id)
            for r in i.datos.get("referencias") or []:
                url, pagina = fuentes.partir(r["url"])[0], fuentes.pagina_fragmento(r["url"])
                if not fuentes.es_pdf(url):
                    print(f"  a mano   {r['titulo']}: {url} no es un PDF")
                    continue
                if url not in indices:
                    try:
                        indices[url] = fuentes.Indice(fuentes.paginas_pdf(fuentes.descargar(url, Path(tmp))))
                    except Exception as x:  # una guía que no baja no impide mirar las demás
                        indices[url] = None
                        print(f"  NO BAJA  {url}: {x}")
                if indices[url] is None:
                    malas += 1
                    continue
                donde = indices[url].buscar(r["texto"])  # type: ignore[attr-defined]
                bien = pagina in donde
                malas += not bien
                print(f"  {'bien    ' if bien else 'NO ESTÁ '} {r['titulo']}: página {pagina}" + ("" if bien else f"; sale en {donde or 'ninguna'}"))
    return 1 if malas else 0


def elegir(infs: list[Informe], ids: list[str]) -> list[Informe]:
    if not ids:
        return infs
    elegidas = [i for i in infs if any(i.id == x or i.id.startswith(f"{x}-") for x in ids)]
    if len(elegidas) < len(set(ids)):
        sys.exit(f"no encuentro alguna de: {', '.join(ids)}")
    return elegidas


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("ids", nargs="*", help="número o id de una pregunta (0002)")
    ap.add_argument("--chequeo", action="store_true", help="sólo errores; sale con 1 si hay alguno")
    ap.add_argument("--dias", type=int, help="sale con 1 si quedan menos días programados (no antes de lanzar)")
    ap.add_argument("--citas", action="store_true", help="busca cada cita en su PDF (con red)")
    ap.add_argument("--hoja", type=Path, help="escribe la hoja para el médico que revisa")
    args = ap.parse_args()
    infs, banco, cal, datos = todo()

    if args.citas:
        return comprobar_citas(elegir(infs, args.ids))
    if args.hoja:
        import preguntas_hoja

        args.hoja.write_text(preguntas_hoja.hoja([i.datos for i in elegir(infs, args.ids)], RAIZ), encoding="utf-8")
        print(f"{args.hoja}: escrita")
        return 0
    if args.dias is not None:
        if not datos.get("dias"):
            print("El calendario está vacío: aún no se lanza.")
            return 0
        quedan = programados(datos["dias"], hoy())
        print(f"Quedan {quedan} días programados.")
        return 1 if quedan < args.dias else 0
    if args.chequeo:
        # En GitHub Actions salen anotados en el envío.
        nube = os.environ.get("GITHUB_ACTIONS") == "true"
        for i in (*infs, banco, cal):
            for x in i.errores:
                print(f"{'::error::' if nube else 'ERROR: '}{i.id}: {x}")
            for x in i.avisos if nube else []:
                print(f"::warning::{i.id}: {x}")
        n = sum(len(i.errores) for i in (*infs, banco, cal))
        print(f"{len(infs)} preguntas, {n} errores")
        return 1 if n else 0
    print("\n\n".join(map(detalle, elegir(infs, args.ids))) if args.ids else tablero(infs, banco, cal, datos))
    return 0


if __name__ == "__main__":
    sys.exit(main())
