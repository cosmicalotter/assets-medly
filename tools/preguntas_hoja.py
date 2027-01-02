"""La hoja para el médico que revisa «La pregunta del día».

La arma `python3 tools/preguntas.py --hoja salida.html [0002 …]`: una página
suelta, con sus fotos dentro, que se abre en cualquier navegador o se imprime.
A la izquierda, la pregunta como la verá la gente (la foto antes de responder,
los laboratorios plegados y la pista de la doctora); a la derecha, la respuesta,
el porqué de cada opción, las fuentes con su cita y lo que hay que confirmar.
"""

from __future__ import annotations

import base64
import html
import re
import unicodedata
from pathlib import Path

#: El tono de cada especialidad: los de `algoritmos/indice.ts` de la app.
TONOS = [
    ("neonat", "#AE6BDE"), ("cardio", "#E8575A"), ("cirug", "#EE7A58"), ("dermat", "#E08A5B"), ("endocrin", "#E9A23B"),
    ("gastro", "#E9A23B"), ("geriatr", "#6C8AA3"), ("gineco", "#E2609A"), ("obstetr", "#E2609A"), ("hemato", "#D2506A"),
    ("infecto", "#2EAF7D"), ("alerg", "#2EAF7D"), ("inmuno", "#2EAF7D"), ("psiquiatr", "#8B6CEF"), ("neuro", "#6679EE"),
    ("nefro", "#18B1A3"), ("urolog", "#18B1A3"), ("neumo", "#3BA2DB"), ("oftalm", "#3BA2DB"), ("otorrino", "#3BA2DB"),
    ("onco", "#B0579E"), ("ortoped", "#EE7A58"), ("traumat", "#EE7A58"), ("reumat", "#4F8CF6"), ("pediatr", "#AE6BDE"),
    ("urgencia", "#E8575A"), ("intensiv", "#D2506A"), ("anestes", "#6679EE"), ("interna", "#4F8CF6"),
]
DOCTORA = Path(__file__).resolve().parent / "medios/figuras/preguntas/doctora.svg"
NIVELES = {"pregrado": "Pregrado", "internado": "Internado", "residencia": "Residencia"}


def tono(especialidad: str) -> str:
    """El color de la franja de arriba; el fondo de la pregunta es neutro."""
    plano = "".join(c for c in unicodedata.normalize("NFKD", especialidad.lower()) if not unicodedata.combining(c))
    return next((t for clave, t in TONOS if clave in plano), "#6C8AA3")


def e(v) -> str:
    return html.escape(str(v if v is not None else ""))


def enlace(url: str, texto: str) -> str:
    return f'<a href="{e(url)}" target="_blank" rel="noopener">{texto}</a>' if re.match(r"https://", str(url)) else texto


def imagen(im: dict, raiz: Path) -> str:
    import preguntas

    ruta = preguntas.local(im.get("url"), raiz)
    if not ruta or not ruta.is_file():
        return f'<p class="falta">Falta la imagen {e(im.get("url"))}</p>'
    tipo = {"jpg": "jpeg"}.get(ruta.suffix[1:].lower(), ruta.suffix[1:].lower())
    c = im.get("credito") or {}
    return (f'<figure><img src="data:image/{e(tipo)};base64,{base64.b64encode(ruta.read_bytes()).decode()}" alt="{e(im.get("alt"))}">'
            f'<figcaption>{e(im.get("pie"))} <small>{e(c.get("autor"))} {enlace(c.get("url", ""), e(c.get("fuente")))}, '
            f'{enlace(c.get("licencia_url", ""), e(c.get("licencia")))}, {e(c.get("cambios"))}.</small></figcaption></figure>')


def una(d: dict, raiz: Path) -> str:
    imgs = d.get("imagenes") or []
    fotos = {m: "".join(imagen(i, raiz) for i in imgs if i.get("momento") == m) for m in ("enunciado", "explicacion")}
    datos = " <i>·</i> ".join(f'<span>{e(x["nombre"])} <b>{e(x["valor"])}</b></span>' for x in d.get("datos") or [])
    labs = "".join(f'<div><dt>{e(x["nombre"])}</dt><dd>{e(x["valor"])}</dd></div>' for x in d.get("laboratorios") or [])
    labs = f'<details><summary>Laboratorios</summary><dl>{labs}</dl></details>' if labs else ""
    pista = f'<details class="pista"><summary>Pista</summary><div>{DOCTORA.read_text("utf-8").split("-->", 1)[1]}<p>{e(d["pista"])}</p></div></details>'
    ops = d.get("opciones") or []
    bien = next((o for o in ops if o.get("correcta")), {})
    teclas = "".join(f'<li><span>{e(o["id"]).upper()}</span>{e(o["texto"])}</li>' for o in ops)
    porques = "".join(f'<li><span>{e(o["id"]).upper()}</span><div><b>{e(o["texto"])}</b>{e(o["porque"])}</div></li>' for o in ops if not o.get("correcta"))
    refs = "".join(f'<li><b>{e(r["titulo"])}</b><q>{e(r["texto"])}</q>{enlace(r["url"], f"{e(r["fuente"])} {e(r["anio"])}, página {e(r["paginas"])}")}</li>' for r in d.get("referencias") or [])
    creditos = "; ".join(f'{e(c.get("autor"))}, {enlace(c.get("url", ""), e(c.get("fuente")))}, {enlace(c.get("licencia_url", ""), e(c.get("licencia")))}, {e(c.get("cambios"))}' for c in [i.get("credito") or {} for i in imgs if i.get("momento") == "enunciado"])
    dudas = "".join(f"<li>{e(x)}</li>" for x in (d.get("revision") or {}).get("dudas") or [])
    return f'''<section id="{e(d["id"])}" style="--franja:{tono(d.get("especialidad", ""))}">
<div class="hoja"><header><b>{e(d["especialidad"])}</b><small>{e(d["id"][:4])} · {e(NIVELES.get(d.get("nivel"), d.get("nivel")))}</small></header>
<div class="caso">{fotos["enunciado"]}<p>{e(d["enunciado"])}</p>{f'<p class="datos">{datos}</p>' if datos else ""}{labs}<h2>{e(d["pregunta"])}</h2>{pista}<ol>{teclas}</ol></div></div>
<div class="respuesta">
{f'<aside><h3>Por confirmar</h3><ul>{dudas}</ul></aside>' if dudas else ''}
<div class="correcta"><small>Respuesta correcta</small><div><span>{e(bien.get("id", "?")).upper()}</span><div><b>{e(bien.get("texto"))}</b>{e(d["explicacion"])}</div></div></div><ul class="porques">{porques}</ul>
<div class="aprendizaje"><b>Punto clave</b>{e(d["aprendizaje"])}</div><p class="categoria">Categoría: {e(d["categoria"])}</p>{fotos["explicacion"]}{f'<h3>De quién es la foto</h3><p>{creditos}</p>' if creditos else ''}
<h3>De dónde sale</h3><ul class="fuentes">{refs}</ul></div></section>'''


CSS = '''
:root{--fondo:#F4F8F7;--papel:#FFFFFF;--t:#0A2227;--t2:#4A625E;--borde:#DCE6E3;--bien:#14805A;--ambar:#FFF2CF;--ambarB:#F0D58A;--ambarT:#5C3F00;--enlace:#077065;--si:#E7F8EF;--mal:#FDEDEB;--malB:#F1B9B4;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--fondo:#14181A;--papel:#1D2225;--t:#E6ECEC;--t2:#A7B3B6;--borde:#343A3D;--bien:#6FDDB0;--ambar:#332C1A;--ambarB:#655425;--ambarT:#F4D88A;--enlace:#6FE0C8;--si:#213A32;--mal:#45262A;--malB:#7D3A3D;color-scheme:dark}}
:root[data-theme=dark]{--fondo:#14181A;--papel:#1D2225;--t:#E6ECEC;--t2:#A7B3B6;--borde:#343A3D;--bien:#6FDDB0;--ambar:#332C1A;--ambarB:#655425;--ambarT:#F4D88A;--enlace:#6FE0C8;--si:#213A32;--mal:#45262A;--malB:#7D3A3D;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--fondo);color:var(--t);font:400 16px/1.5 Inter,system-ui,sans-serif}
main{max-width:1080px;margin:0 auto;padding:40px 20px 80px}
h1,h2,h3,header b,.hoja li{font-family:'Space Grotesk',Inter,system-ui,sans-serif;font-weight:700}
h1{font-size:clamp(34px,6vw,52px);line-height:1.02;letter-spacing:-.045em;margin:0}h1 i{font-style:normal;color:#E47F33}
main>p{max-width:60ch;margin:14px 0 0;font-size:18px;color:var(--t2)}
section{display:grid;grid-template-columns:minmax(0,390px) minmax(0,1fr);gap:40px;align-items:start;margin-top:56px}
.hoja{background:var(--papel);color:var(--t);border:1.5px solid var(--borde);border-radius:24px;overflow:hidden;position:sticky;top:20px}
.hoja header{position:relative;background:var(--franja);color:#0A2227;padding:14px 20px 12px;text-align:center;display:flex;flex-direction:column}
.hoja header::after{content:"";position:absolute;left:-6px;right:-6px;bottom:-6px;border-bottom:12px dotted var(--franja)}
header b{font-size:18px;line-height:1.2;letter-spacing:-.02em}header small{font-size:14px}
.caso{padding:28px 20px 24px;display:flex;flex-direction:column;gap:16px}.caso p{margin:0;font:500 19px/1.36 'Space Grotesk',Inter,sans-serif;letter-spacing:-.02em;text-wrap:pretty}
.caso .datos{font:400 15px/1.5 Inter,system-ui,sans-serif;letter-spacing:0}.datos span{white-space:nowrap}.datos i{font-style:normal}
.datos{color:var(--t2)}.datos b{color:var(--t)}
details{border:1.5px solid var(--borde);border-radius:16px;background:var(--fondo)}summary{cursor:pointer;padding:12px 16px;font:700 17px/1.3 'Space Grotesk',Inter,sans-serif;letter-spacing:-.02em}
dl{margin:0;padding:0 16px 8px}dl div{display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-top:1.5px solid var(--borde)}dt{color:var(--t2)}dd{margin:0;font-weight:700}
.pista summary{background:#FFC44D;color:#0A2227;border-radius:14px}.pista[open] summary{border-radius:14px 14px 0 0}.pista div{display:flex;align-items:flex-end;gap:10px;padding:14px 14px 0}.pista svg{flex:none;width:96px;height:auto}.pista p{align-self:center;padding-bottom:14px;font-size:17px}
.caso figcaption small{display:none}
h2{margin:0;font-size:28px;line-height:1.08;letter-spacing:-.04em;text-wrap:balance}
.hoja ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:11px}
.hoja li{background:var(--fondo);border:1.5px solid var(--borde);border-radius:16px;box-shadow:0 4px 0 var(--borde);padding:13px 16px;font-size:16px;line-height:1.25;letter-spacing:-.02em;display:flex;gap:12px}.hoja li span{opacity:.62;width:13px;flex:none}
.respuesta{display:flex;flex-direction:column;gap:14px;min-width:0}.respuesta p{margin:0}h3{margin:10px 0 0;font-size:22px;letter-spacing:-.03em;line-height:1.15}
ul{list-style:none;margin:0;padding:0}
.porques{display:flex;flex-direction:column;gap:10px}.porques li,.correcta>div{display:flex;gap:12px;padding:12px 16px 14px}.porques li{border:1.5px solid var(--malB);border-radius:18px;background:var(--mal)}
.porques span,.correcta span{flex:none;width:30px;height:30px;border-radius:10px;background:var(--malB);display:grid;place-items:center;font-weight:700;font-size:15px}.porques b,.correcta b{display:block}
.correcta{border:1.5px solid #35C27D;border-radius:18px;background:var(--si);overflow:hidden}.correcta small{display:block;padding:6px 16px 7px;background:#35C27D;color:#0A2227;font:700 15.5px/1.3 'Space Grotesk',Inter,sans-serif}.correcta span{background:#35C27D;color:#0A2227}
.aprendizaje{background:#FFC44D;color:#0A2227;border-radius:20px;padding:16px 18px 18px;font-size:18px;line-height:1.42}.aprendizaje b{display:block;margin-bottom:4px;font:700 20px/1.2 'Space Grotesk',Inter,sans-serif;letter-spacing:-.03em}.categoria{color:var(--t2);font-style:italic}
aside{background:var(--ambar);border:1.5px solid var(--ambarB);color:var(--ambarT);border-radius:18px;padding:14px 18px 16px}aside h3{margin:0 0 6px;font-size:18px}aside li+li{margin-top:8px}
.fuentes li{padding:11px 0;border-top:1.5px solid var(--borde);font-size:15px}.fuentes b,.fuentes q{display:block}.fuentes q{color:var(--t2);margin:2px 0 4px}
a{color:var(--enlace)}figure{margin:0}figure img{display:block;width:100%;height:auto;border-radius:18px}figcaption{font-size:14px;line-height:1.4;margin-top:8px}figcaption small{font-size:13px;opacity:.8}figcaption a{color:inherit}
@media (max-width:820px){section{grid-template-columns:minmax(0,1fr);gap:24px}.hoja{position:static}}
@media print{section{break-before:page}.hoja{position:static}}
'''


def hoja(preguntas: list[dict], raiz: Path) -> str:
    n = len(preguntas)
    return f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>La pregunta del día: para revisar</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap">
<style>{CSS}</style></head><body><main>
<h1>Para revisar<i>.</i></h1>
<p>{n} {"pregunta" if n == 1 else "preguntas"} en borrador de «La pregunta del día». Ningún médico las ha revisado todavía. A un lado está la pregunta como se verá: los laboratorios y la pista se abren al tocarlos. Al otro, la respuesta con sus fuentes y lo que falta confirmar.</p>
{"".join(una(d, raiz) for d in preguntas)}
</main></body></html>
'''
