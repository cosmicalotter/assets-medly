#!/usr/bin/env bash
# Rehace las fotos que van en el caso de «La pregunta del día».
#
# Sólo se recortan y se reducen: van en el enunciado, así que no llevan flechas
# ni rótulos (darían la respuesta). Se recorta también lo que identifique a
# alguien: la cara, el número de visita, los datos del equipo.
# Los originales están en las carpetas de cada tema; los nuevos, en fuentes/.
set -euo pipefail
cd "$(dirname "$0")"
SALIDA=../../../../data/preguntas/imagenes

corta() { # original recorte ancho salida [calidad]
  convert "$1" -crop "$2" +repage -resize "${3}x>" -strip -interlace Plane -quality "${5:-84}" "$SALIDA/$4"
}

corta ../calculadoras/fuentes/tiraje_lactante_begum2024.jpg 623x392+0+277 1200 tiraje_begum2024.jpg
corta fuentes/ecg_guarneri2026.jpg 2655x1205+150+640 1400 ecg_guarneri2026.jpg 72
corta '../dengue2/fuentes/commons_torniquete.gif[0]' 483x362+0+0 1200 torniquete_cdc.jpg
corta ../sindromecoronario/fuentes/commons_iamcest_anterior.jpg 1600x939+0+0 1400 ecg_displaced.jpg 62
corta ../rabia/fuentes/commons_Vampire_bats_and_rabies.png 640x440+745+25 1200 lesion_stoner2014.jpg
corta ../neuroinfeccion/fuentes/commons_meningococcemia_mano.jpg 1280x900+0+30 1200 mano_glei.jpg
corta ../hemorragia_primera_mitad/fuentes/commons_eco_mola.jpg 1160x900+60+60 1160 eco_haggstrom.jpg
corta ../anemiasadultos/fuentes/neutrofilos_hipersegmentados_rao2020.jpg 660x410+90+330 1200 frotis_rao2020.jpg
corta ../infecciones_piel/fuentes/commons_Necrotizing_fasciitis_left_leg.jpg 1280x735+0+0 1200 pierna_smuszkiewicz2008.jpg
