#!/usr/bin/env bash
# Rehace las imágenes del algoritmo de fracturas abiertas desde sus HTML y las fotos de fuentes/.
# Uso (desde la raíz del repo):
#   bash tools/medios/figuras/fracturas_abiertas/regenerar.sh
set -euo pipefail
H=tools/medios/figuras/fracturas_abiertas
D=data/imagenes/algoritmo/fracturas_abiertas
PY=${PY:-$HOME/.cache/galgo-venv/bin/python}
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$D"

jpg() { node tools/medios/capturar.js "$H/$1.html" "$TMP/$1.png" >/dev/null
        "$PY" -c "from PIL import Image; Image.open('$TMP/$1.png').convert('RGB').save('$2', quality=${3:-86}, subsampling=0, optimize=True)"; echo "$2"; }
gif() { node tools/medios/capturar.js "$H/$1.html" "$TMP/$1" --cuadros "$3" >/dev/null
        "$PY" tools/medios/armar_gif.py "$TMP/$1" "$2" --ms "$4" --pausa "$5" --colores "$6" ${7:+--tonos "$7"} | tail -1; }

# Fotos reales (Commons), rotuladas en español
jpg foto_torniquete "$D/fx_torniquete.jpg"
jpg foto_herida "$D/fx_herida.jpg"
jpg foto_rx "$D/fx_radiografia.jpg"
jpg foto_fijador "$D/fx_fijador_externo.jpg"
jpg foto_fasciotomia "$D/fx_fasciotomia.jpg"
# Esquemas de decisión y de tiempo
jpg gustilo "$D/fx_gustilo.jpg"
jpg fases "$D/fx_fases_antibiotico.jpg"
jpg infeccion "$D/fx_infeccion.jpg"
# GIF sobre foto real, de flujo y de fisiología
gif foto_fractura "$D/fx_fractura_alta_energia.gif" 30 200 3000 160 "#FDE047,#22D3EE,#B59A00"
gif plazos "$D/fx_plazos.gif" 40 200 3000 96
gif compartimento "$D/fx_compartimento.gif" 50 160 2500 96
