#!/usr/bin/env python3
"""Oculta los recortes de las guías que no se pueden reproducir (y los vuelve
a enseñar si llega el permiso).

Un recorte es la imagen de la página de la guía que respalda un dato
(`referencias[].imagen_evidencia`). Los de guías con derechos reservados o de
licencia no comercial (GINA, KDIGO, AHA, ADA, NICE, la OMS…) no se enseñan sin
permiso: `CLAUDE.md`, regla 6, y `NORMA.md` §7.

**Ocultar no borra nada** (lo decidió el dueño el 23 de diciembre de 2026): la
llave pasa a llamarse `imagen_evidencia_oculta`, que ningún programa lee, y la
imagen se queda en `data/imagenes/evidencia/`. La cita sigue entera, con su
texto, su página y su enlace. Vale al instante en la app, en la web y en Nodo,
sin publicar otra versión.

    python3 tools/recortes.py            # qué se ve y qué está oculto; sale con
                                         # error si se ve uno que no se puede
    python3 tools/recortes.py --aplicar  # oculta los que no se pueden enseñar y
                                         # enseña los de una guía con permiso

Si una guía da permiso: se añade a `CON_PERMISO` y se corre `--aplicar`.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

RAIZ = Path(__file__).resolve().parent.parent
VISIBLE, OCULTA = "imagen_evidencia", "imagen_evidencia_oculta"

# Las guías que dieron permiso por escrito: su sitio («kdigo.org») o su nombre
# tal como va en `fuente` («KDIGO 2026»).
CON_PERMISO: tuple[str, ...] = ()

# Documento público: Gobierno de Colombia, CDC y EMA.
PUBLICO = ("minsalud.gov.co", "ins.gov.co", "medicinalegal.gov.co", "saludcapital.gov.co",
           "cdc.gov", "unisalud.unal.edu.co", "ema.europa.eu")
# Revistas que publican todo con licencia CC BY.
CC_BY = ("jbji.copernicus.org", "wjes.biomedcentral.com", "www.frontiersin.org", "mdpi-res.com")
# Derechos reservados o licencia no comercial, por su sitio…
RESERVADO = ("ginasthma.org", "kdigo.org", "www.nice.org.uk", "abcd.care", "www.gemasma.com",
             "onlinelibrary.wiley.com", "clinicalguidelines.scot.nhs.uk", "journals.lww.com",
             "www.espghan.org", "who.int", "iris.paho.org", "academic.oup.com", "n.neurology.org",
             "www.aesnet.org", "kids.bwc.nhs.uk")
# …o por su nombre, cuando el enlace es un DOI.
RESERVADO_NOMBRE = re.compile(
    r"ADA |AHA|Tokio|ACC$|ASGE|ESGE|CAG|JBDS|AES|AAN|ILAE|SAGES|Diabetes - ADA", re.I)


def guia(ref: dict) -> tuple[str, str]:
    """El nombre de la guía y el sitio de su enlace."""
    nombre = re.sub(r"\s+", " ", str(ref.get("fuente") or ref.get("titulo") or "")).strip()
    return nombre, urlparse(ref.get("url") or "").netloc


def clase(ref: dict) -> str:
    """publico, cc_by, permiso, reservado o confirmar (la licencia no se sabe)."""
    nombre, sitio = guia(ref)
    if any(p == sitio or p == nombre for p in CON_PERMISO):
        return "permiso"
    if sitio.endswith(PUBLICO):
        return "publico"
    if sitio in CC_BY or "Front Pediatr" in nombre:
        return "cc_by"
    if sitio.endswith(RESERVADO) or RESERVADO_NOMBRE.search(nombre[:140]):
        return "reservado"
    return "confirmar"


def con_recorte(valor):
    """Las referencias con recorte, visible u oculto, en el orden del archivo."""
    if isinstance(valor, dict):
        for llave in (VISIBLE, OCULTA):
            v = valor.get(llave)
            if isinstance(v, str) and v.strip() and not v.startswith("TODO"):
                yield valor, llave
        for v in valor.values():
            yield from con_recorte(v)
    elif isinstance(valor, list):
        for v in valor:
            yield from con_recorte(v)


def debe(ref: dict, llave: str) -> str:
    """La llave que le toca: lo reservado se oculta y lo que ya tiene permiso
    se enseña. Lo demás se queda como esté."""
    c = clase(ref)
    return OCULTA if c == "reservado" else VISIBLE if c == "permiso" else llave


def aplicar(texto: str) -> str:
    """Cambia sólo el nombre de la llave: ni un espacio más del archivo."""
    datos = json.loads(texto)
    toca = [(ref[llave], llave, debe(ref, llave)) for ref, llave in con_recorte(datos)]
    en_texto = re.compile(r'"(%s|%s)"(\s*:\s*)("(?:[^"\\]|\\.)*")' % (OCULTA, VISIBLE))
    i = 0

    def cambiar(m: re.Match) -> str:
        nonlocal i
        valor = json.loads(m[3])
        if not valor.strip() or valor.startswith("TODO"):
            return m[0]
        esperado, llave, nueva = toca[i]
        if (valor, m[1]) != (esperado, llave):
            raise SystemExit(f"no casa el recorte «{valor}» con «{esperado}»")
        i += 1
        return f'"{nueva}"{m[2]}{m[3]}'

    nuevo = en_texto.sub(cambiar, texto)
    if i != len(toca):
        raise SystemExit(f"quedaron {len(toca) - i} recortes sin mirar")
    return nuevo


def main() -> int:
    if sys.argv[1:] not in ([], ["--aplicar"]):
        print(__doc__)
        return 2
    cuenta: collections.Counter = collections.Counter()
    mal: collections.Counter = collections.Counter()
    for ruta in sorted([*RAIZ.glob("data/Adultos/*.json"), *RAIZ.glob("data/Pediatria/*.json")]):
        texto = ruta.read_bytes().decode("utf-8")
        if sys.argv[1:]:
            nuevo = aplicar(texto)
            if nuevo != texto:
                ruta.write_bytes(nuevo.encode("utf-8"))
                texto = nuevo
        for ref, llave in con_recorte(json.loads(texto)):
            cuenta[clase(ref), llave == VISIBLE] += 1
            if debe(ref, llave) != llave:
                mal[f"{ruta.parent.name}/{ruta.stem}: {guia(ref)[0]}"] += 1
    print(f"{'':<12}{'se ven':>8}{'ocultos':>9}")
    for c in ("publico", "cc_by", "permiso", "confirmar", "reservado"):
        print(f"{c:<12}{cuenta[c, True]:>8}{cuenta[c, False]:>9}")
    for donde, n in mal.most_common():
        print(f"✗ {donde}: {n} por cambiar (python3 tools/recortes.py --aplicar)")
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
