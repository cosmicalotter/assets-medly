#!/usr/bin/env bash
# Rehace las imágenes del algoritmo de vacunación según el PAI 2026. Uso (desde la raíz del repo):
#   bash tools/medios/figuras/inmunizaciones_pai/regenerar.sh
set -euo pipefail
H=tools/medios/figuras/inmunizaciones_pai
D=data/imagenes/algoritmo/inmunizaciones_pai
PY=${PY:-$HOME/.cache/galgo-venv/bin/python}
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$D"
png() { node tools/medios/capturar.js "$H/$1.html" "$2" >/dev/null; echo "$2"; }
gif() { node tools/medios/capturar.js "$H/$1.html" "$TMP/$1" --cuadros "$3" >/dev/null
        "$PY" tools/medios/armar_gif.py "$TMP/$1" "$2" --ms "$4" --pausa "$5" --colores "$6" | tail -1; }
# Esquemas propios
png calendario "$D/vacunas_calendario.png"
gif calendario "$D/vacunas_edades.gif" 30 900 2500 128
png vsr "$D/vsr_estrategia.png"
png rn "$D/rn_hepb_bcg.png"
png gestantes "$D/pai_gestantes_semanas.png"
png td "$D/pai_td_mef.png"
