#!/usr/bin/env bash
# Rehace las imágenes del algoritmo de infecciones osteoarticulares desde sus HTML y las fotos de fuentes/.
# Uso (desde la raíz del repo):
#   bash tools/medios/figuras/infecciones_osteoarticulares/regenerar.sh
set -euo pipefail
H=tools/medios/figuras/infecciones_osteoarticulares
D=data/imagenes/algoritmo/infecciones_osteoarticulares
PY=${PY:-$HOME/.cache/galgo-venv/bin/python}
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$D"

jpg() { node tools/medios/capturar.js "$H/$1.html" "$TMP/$1.png" >/dev/null
        "$PY" -c "from PIL import Image; Image.open('$TMP/$1.png').convert('RGB').save('$2', quality=${3:-86}, subsampling=0, optimize=True)"; echo "$2"; }
gif() { node tools/medios/capturar.js "$H/$1.html" "$TMP/$1" --cuadros "$3" >/dev/null
        "$PY" tools/medios/armar_gif.py "$TMP/$1" "$2" --ms "$4" --pausa "$5" --colores "$6" ${7:+--tonos "$7"} | tail -1; }

# Fotos reales (Commons), rotuladas en español
jpg foto_puncion "$D/oa_puncion.jpg"
jpg foto_cristal "$D/oa_cristal.jpg"
jpg foto_artroscopia "$D/oa_artroscopia.jpg"
jpg foto_equipo "$D/oa_artroscopia_lca.jpg"
jpg foto_protesis "$D/oa_rx_protesis.jpg"
jpg foto_aflojamiento "$D/oa_aflojamiento.jpg"
jpg foto_espaciador "$D/oa_espaciador.jpg"
jpg foto_brodie "$D/oa_brodie.jpg"
# Esquemas de decisión, de pasos y de datos
jpg entidades "$D/oa_entidades.jpg"
jpg ebjis "$D/oa_ebjis.jpg"
jpg fri "$D/oa_fri.jpg"
jpg implante "$D/oa_implante.jpg"
jpg biopsia "$D/oa_biopsia.jpg"
jpg dair "$D/oa_dair.jpg"
jpg duraciones "$D/oa_duraciones.jpg"
jpg oral "$D/oa_via_oral.jpg"
jpg biopsia_hueso "$D/oa_biopsia_hueso.jpg"
jpg empirico_om "$D/oa_empirico_om.jpg"
jpg oral_iv "$D/oa_oral_iv.jpg"
jpg duracion_om "$D/oa_duracion_om.jpg"
# GIF sobre imagen real, de flujo y de fisiología
gif foto_rm "$D/oa_espondilodiscitis.gif" 30 220 3000 128
gif columna "$D/oa_seis_semanas.gif" 40 200 3000 96
gif biopelicula "$D/oa_biopelicula.gif" 48 170 3000 96
