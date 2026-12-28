# Norma de calculadoras Empirica (v4)

Lo que tiene que llevar una calculadora para darse por terminada. El formato
de cada llave y lo que la app hace con ella está en
`praxis/docs/calculadoras_json.md` (la fuente de verdad); esto dice **qué
modelo elegir, cómo redactar y de dónde sale cada cifra**.

| | qué contesta | meta |
|---|---|---|
| `python3 tools/calculadoras.py <escala>` | ¿se rompe algo? (errores) ¿está completa? (nota) | **0 errores, nota ≥ 95** |
| `node update_firebase_date.js --validar` | ¿el índice está bien y dónde se usa? | sin errores |
| el algoritmo que la abre (`galgo validar`) | ¿la rama que elige existe? | sin errores nuevos |

El validador recorre **todas** las combinaciones (o 20 000 al azar si son
más): si dice que un total no tiene resultado, es que un paciente real puede
llegar a ese total.

---

## 1. Elegir el modelo

Las escalas médicas son de seis clases. Todas caben en los tres modelos de la
app; lo que cambia es qué piezas se usan.

| la escala… | modelo | piezas | ejemplos |
|---|---|---|---|
| **suma puntos** de varios ítems con niveles | tabla de puntos | `detalles` si un nivel necesita explicación | Westley, Wood-Downes, Glasgow, Silverman, NIHSS |
| **cuenta criterios** presentes (sí/no) | tabla de dos columnas: «No» 0 / «Sí» n | la app los pinta «No · Sí» junto al criterio | CURB-65, HAS-BLED, CHA₂DS₂-VASc, Wells, Alvarado |
| **clasifica** en una categoría (una sola elección) | tabla de **una fila**, una columna por clase | `detalles` con la definición de cada clase; imagen real si se mira (§9) | ASA, Killip, Mallampati, Forrest, West Haven |
| da puntos por **valores medidos** en tramos | tabla con `entrada` en esas filas (o formulario con `intervalos` si no hay nada que describir) | `entrada.tramos`, `unidades`, `min`/`max` | APACHE II, SOFA, Child-Pugh, GRACE, Glasgow-Blatchford |
| es una **ecuación** | formulario con fórmula | `min`/`max`, `unidades`, `decimales`, `extras` | CKD-EPI, Cockcroft-Gault, ABC/2 |
| **combina criterios** (A + B + C, 2 de 4, «y además») | formulario con **reglas** (`resultados[].si`) | `formula` equivalente para las versiones antiguas | Tokio diagnóstico, CAM-ICU, SIRS, HIC |

Reglas para decidir:

- **Se prefiere la tabla** siempre que la escala sea una suma: es lo más
  rápido de marcar y se reconoce como la escala de papel.
- Un criterio sí/no **nunca** va como formulario si la escala es una suma:
  dos columnas «No» / «Sí» en la tabla.
- Si la escala combina criterios con «y» / «o» / «al menos n», van **reglas**,
  no una fórmula aritmética codificada (`a * (b + 2 * c)`, sumas de 1, 10,
  100, 1000): la regla se lee y se revisa; el código no.
- Si un valor medido da puntos, el usuario tiene que poder **escribirlo**
  (`entrada` o `intervalos`): no se le hace buscar «38,5-38,9» en una lista.
- Una **regla de descarte** (PERC, Rochester: «bajo riesgo sólo si no hay
  ninguno») va como **formulario**, no como tabla: en la tabla lo no marcado
  cuenta 0 y un criterio olvidado daría «descartado». En el formulario cada
  pregunta se responde (Sí / No o el valor medido) y el resultado no sale
  hasta que están todas.

---

## 2. La portada de la calculadora

- **`titulo`**: el nombre de la escala y, si la tiene, la sigla; sin
  «Calculadora de»: «Escala de Westley (crup)», «CURB-65 (neumonía
  comunitaria)», «Filtrado glomerular (CKD-EPI 2021)». El mismo
  título va en `indices/index_calculadoras.json`.
- **`descripcion`** («Para qué sirve»): 2-3 frases, **40-80 palabras**: qué
  estima o clasifica, **en quién** se derivó o validó (adultos con NAC,
  niños con crup, UCI…), qué decisión apoya y de qué publicación sale.
  Sin cifras de puntos de corte (están en los resultados).
- **`instrucciones`** («Cómo se aplica», arriba de los criterios): lo que
  hace falta para puntuar bien y no está en los criterios: qué valor (el
  peor de las primeras 24 h), en qué momento (antes de tratar, a los 1 y 5
  min), qué hacer si no se puede evaluar (sedado, intubado), qué filas son
  alternativas. 1-3 frases, **≤ 45 palabras**. Si no hay nada que decir,
  no se inventa.
- **`limitaciones`** («Cuándo no aplica»): poblaciones excluidas o en las
  que no se validó, y el error más común de uso (PERC sólo con probabilidad
  baja; Alvarado en embarazo; CURB-65 no decide el alta sola). 1-3 frases.
- **`referencias`**: la **publicación original** y, si existe, la **guía
  que la adopta** y de la que sale la conducta. Cada una con:
  - `titulo`: la cita (Autor A, et al. Título. Revista Año;vol:págs.);
  - `url`: el PDF original si es libre (la guía, el artículo en abierto),
    con `#page=N` en la página física de la cita (NORMA de algoritmos §7,
    `tools/fuentes.py`); si no hay PDF libre, PubMed o DOI;
  - `texto`: **cita literal de 12-30 palabras** que respalda los puntos de
    corte o la conducta (la app la enseña en cursiva bajo el título);
  - `paginas` si la fuente es una guía larga.

---

## 2b. «Cómo funciona»: fórmula, validación y tablas

La ficha explica **esta** escala, no las escalas en general. Además de la
portada (§2) lleva, desde el 27 de diciembre de 2026:

- **`formulas`** (obligatoria): la fórmula **correcta** de la escala en
  LaTeX, copiada de la publicación.
  `[{"titulo": "Probabilidad a 48 horas (%)", "latex": "P = \\dfrac{100}{1 + e^{-x}}", "nota": "x: el exponente de abajo."}]`
  - Una suma se escribe con los puntos de cada criterio; una regla, con
    `\iff`, `\land`, `\lor`; una clasificación, con
    `\begin{cases}`; una ecuación larga, en renglones con
    `\begin{aligned}` (en 320 px no caben más de unos 30 caracteres).
  - Decimales con coma y sin espacio: `2{,}68`. Texto en `\text{…}`.
    Las unidades y lo que es cada letra, en `nota`.
  - Sólo lo que la app sabe dibujar: `\frac`, `\dfrac`, `\tfrac`,
    `\sqrt`, `\sum`, `\min`, `\max`, `\ln`, `\log`, griegas,
    comparaciones, `\times`, `\cdot`, `cases`, `aligned`. Una prueba de
    la web lee todas.
- **`validacion`** (obligatoria): qué tan bien funciona, en una a tres frases
  con sus cifras y su población: área bajo la curva, sensibilidad y
  especificidad (con el corte), valor predictivo, concordancia (kappa) o
  mortalidad por grupo. `[{"texto": "…", "ref": 5}]`, con `ref` a una
  referencia cuya cita literal trae esas cifras. Se prefiere un metaanálisis
  o una validación externa. Lo malo también se dice («descarta mal»). Si no
  es una escala validada (una dosis, un criterio de consenso), se dice tal
  cual: «No es una escala con un estudio de validación propio: …».
- **`tablas`** (si aportan): riesgo por grupo, rendimiento por corte, límites
  por edad o altitud. `[{"titulo": "…", "cabecera": […], "filas": [[…]],
  "ref": 5}]`, de 2 a 5 columnas y celdas cortas.
- **No se escriben** la tabla de criterios y puntos ni la de interpretación:
  la app las arma con el JSON. Tampoco «Algoritmos donde se usa»: sale de
  los algoritmos visibles y lleva al paso que abre la calculadora.

---

## 3. Tablas de puntos

- **`columnas`**: una por valor de puntos, en orden. `titulo` es lo que va en
  la pastilla: el número («0», «1», «2»), la clase («Clase III») o el grado.
  `color` sigue la **gravedad**, no el número: verde lo normal, amarillo y
  naranja lo intermedio, rojo lo grave (en Glasgow, 1 es rojo).
- **`filas`**:
  - `nombre`: el criterio, corto (≤ 30 caracteres): «Frecuencia
    respiratoria», «Retracciones». Lo que haga falta explicar va a `ayuda`.
  - `descripciones`: el texto de cada celda, **≤ 30 caracteres**, `"-"`
    donde no aplica. Lo que haga falta para elegir bien va a `detalles`.
  - `detalles`: la definición de cada celda cuando la etiqueta no basta
    (clases de ASA, respuestas de Glasgow, grados de Silverman). Una por
    celda, en paralelo a `descripciones`; `""` donde no hace falta.
  - `ayuda`: cómo se mide o se explora el criterio, si no es obvio.
  - `grupo`: filas alternativas (sólo una cuenta). Con nombre en
    minúscula ASCII: `"genitales"`, `"creatinina"`.
  - `entrada`: si el criterio es un **valor medido** (temperatura, FC,
    PaO₂/FiO₂, bilirrubina…). Tramos **contiguos** con dos decimales de
    margen (`{"min": 36, "max": 38.49}`, `{"min": 38.5, "max": 38.99}`)
    para que 38,45 no caiga entre dos tramos; `min`/`max` de lo posible;
    `unidades` si se mide en más de una (§5). Los tramos copian la fuente,
    incluidos sus «/» (dos tramos con los mismos puntos).
- **Lo no marcado cuenta 0**: el 0 tiene que ser lo normal o lo ausente. Si
  una fila no tiene 0 (Glasgow), es obligatoria; está bien, la app lo pide.
- Si la escala resta desde un máximo (ASPECTS: 10 menos lo afectado), los
  puntos cuentan lo afectado y cada resultado traduce el total («ASPECTS 7»).
- Si el total es un **código** (1000 por factor mayor, 10 por grado), va
  `"mostrarPuntaje": false`. Mejor aún: reescribirla con reglas.

---

## 4. Formularios

- **`id`**: minúscula ASCII con guion bajo; **nunca empieza por `e`** (`edad`
  → `anios`, `grupo_edad`): las versiones antiguas de la app la leen como el
  número e. El validador lo marca como error.
- **`label`**: el criterio, como en una tabla. `ayuda` si hace falta.
- **Cómo lo dibuja la app** (tablas y formularios): un criterio de dos
  opciones exactamente «No» y «Sí» (en ese texto, sin `detalle` y con el
  «No» en 0 puntos) se responde con un interruptor (X roja / V verde); otra
  etiqueta («Ausente» / «Presente») lo deja en botones. Al responderlo, la
  tarjeta se pliega a un renglón con **el rótulo antes de los dos puntos**
  («Signos locales» en «A · Signos locales: Murphy…»), así que si el nombre
  es largo se escribe «Rótulo: lo demás», con el rótulo de ≤ 30 caracteres.
  Si la escala nombra sus criterios con letra o número («A · …», «1a. …»),
  se escriben así al principio: la app los pone en la insignia del
  criterio. Contrato: `praxis/docs/calculadoras_json.md` §3.
- **`input_numero`** lleva siempre `unidad`, `min` y `max` (lo posible, no lo
  normal: edad 18-120 en adultos, creatinina 0,1-30 mg/dL) y `unidades` si
  el valor se informa de más de una forma (§5).
- **`opciones`**: cortas; `detalle` si una opción necesita definición.
  `puntos` si la escala suma; `valoresVariables` si la opción fija
  coeficientes (sexo en CKD-EPI).
- **`formula`**: la ecuación de la publicación, tal cual, con sus
  coeficientes. Sintaxis en el contrato §4 (`abs`, `sqrt`, `ln`, `exp`; el
  mínimo con `abs`). `decimales` como se informa en la clínica (TFG y
  aclaramiento enteros; volumen con 1).
- **`extras`**: otros valores que el clínico necesita con el resultado
  (volumen por tramo horario, dosis ajustada, déficit). Cada uno con su
  fuente en las referencias.

**Un criterio con varias condiciones se escribe «Título: una, o dos, o
tres»**: la web y la app ponen el título solo en su renglón y, debajo, cada
alternativa en su viñeta con «Al menos uno:». Sólo se parte en «, o» y «; o»;
una coma sola se deja como está, porque puede ser «y» (`marcas.ts`).

---

## 5. Unidades alternativas

**Unidad base: la de Colombia**, como en los algoritmos (NORMA de
`mejorar-algoritmo` §4): glucosa, creatinina, BUN, calcio, fósforo y
magnesio en **mg/dL**; sodio, potasio, cloro y bicarbonato en **mEq/L** (la
misma cifra que en mmol/L); β-hidroxibutirato y lactato en mmol/L;
osmolalidad en mOsm/kg. Las fórmulas, también con esas unidades
(«2 × Na + glucosa/18»), y los `sufijo` de los `extras` igual («mEq/L»).
Se escriben en la unidad base de la fórmula o de los tramos; `unidades`
añade las otras: base = valor × `factor` + `suma`. Factores de conversión
(SI ↔ convencional) que se usan en la app:

| magnitud | base | otra | `factor` | `suma` |
|---|---|---|---|---|
| creatinina | mg/dL | µmol/L | 0.01131 | |
| bilirrubina | mg/dL | µmol/L | 0.0585 | |
| BUN | mg/dL | urea mmol/L | 2.8 | |
| glucosa | mg/dL | mmol/L | 18.016 | |
| albúmina | g/dL | g/L | 0.1 | |
| hemoglobina | g/dL | g/L | 0.1 | |
| temperatura | °C | °F | 0.5556 | -17.778 |
| peso | kg | lb | 0.4536 | |
| talla | cm | m | 100 | |
| plaquetas | ×10³/µL | ×10⁹/L | 1 | |

Ojo: **urea ≠ BUN**. Si la escala pide urea en mg/dL (CURB-65 británico
pide urea en mmol/L), BUN mg/dL = urea mg/dL × 0,467.

---

## 6. Reglas

- Cada resultado lleva su `si`; el de por defecto (sin `si`) va el último.
- Se escriben **como dice la fuente**: «A y además B o C» →
  `{"todos": [A, {"alguno": [B, C]}]}`; «≥ 2 de 4» →
  `{"suma": [a, b, c, d], "minimo": 2}`.
- Mientras haya versiones antiguas, la escala lleva además
  `tipoCalculo: "formula"` y una `formula` **equivalente** (productos y
  sumas de criterios 0/1; `match` por `min`/`max`). El validador comprueba
  que fórmula y reglas dan lo mismo en todas las combinaciones. Si no hay
  fórmula posible, `tipoCalculo: "reglas"` y se avisa en el PR (en las
  versiones antiguas la escala sale vacía).
- Patrones de fórmula para criterios 0/1: Y = `a * b`; O = `1 - (1 - a) * (1 - b)`;
  NO = `1 - a`; elegir entre categorías: `c1 * 1 + c2 * 2` con categorías
  excluyentes.
- Un **valor medido** entra en las reglas por su tramo: un `input_numero`
  con `intervalos` (`[{"min": 30, "max": 9999, "puntos": 1}]`) da
  `<id>_puntos`, y la regla pregunta `{"id": "vol_puntos", "igual": 1}`
  («hematoma ≥ 30 mL»). El usuario escribe el número; no elige un tramo.
- **El resultado sale en cuanto es seguro.** Con reglas la app no espera a
  que se responda todo: si lo que falta ya no puede cambiar el resultado
  (CAM-ICU con la característica 1 negativa; HIC cerebelosa con un criterio
  presente), lo enseña y avisa «Lo que falta por responder ya no cambia el
  resultado». Por eso los elementos van **en el orden de la escala**, con
  el criterio que decide antes, y las reglas se escriben sin atajos que
  dependan de lo que aún no se respondió.
- **Calculadora diagnóstica que reparte entre entidades** (la de crisis
  hiperglucémicas, `crisis_hiperglucemica_dx.json`: CAD, CAD euglucémica,
  EHH, mixta): la app se queda con el **primer resultado cuyo `si` se
  cumple**, así que los resultados van **de lo más específico a lo más
  general** (mixta → EHH → CAD euglucémica → CAD) y al final uno de
  respaldo sin `si` («Ni CAD ni EHH») que lleva a la
  opción «Ninguno: otra causa» del nodo. Si dos guías definen una entidad
  con umbrales distintos, cada definición es su propio resultado con el
  mismo `match_opcion_index` (EHH por ADA y EHH por JBDS → la opción del
  EHH). Al añadir una entidad: se reordenan los `match_opcion_index`, se
  añade la opción (con su `color` de rama) en el nodo que ramifica y se
  revisa el título de la calculadora en `indices/index_calculadoras.json`.

---

## 7. Resultados

- **Cubren todo**: cada total posible (o valor de la fórmula) cae en
  exactamente un resultado; sin huecos ni solapes. Límites copiados de la
  fuente; decimales contiguos (`60-89.99` y `90-999`) **aunque** la escala
  lleve `decimales: 0`: las versiones antiguas de la app no redondean y un
  14,67 entre `0-14` y `15-29` se quedaría sin resultado (el validador lo
  marca como error).
- **`categoria`**: ≤ 6 palabras, en minúscula salvo nombres propios: «Crup
  moderado», «Riesgo alto», «Clase III», «G3a: descenso moderado».
- **`color`**: verde, amarillo, naranja, rojo según la gravedad.
- **`approach`** (la conducta; lo pidió el dueño el 27 dic 2026): **todo
  resultado la lleva**, justo al salir, y es completa. Reglas:
  - **Sugiere, no ordena.** Dice lo que la guía recomienda y de quién es:
    «La ESGE recomienda…», «NICE sugiere…», «Los autores proponen…», «Se
    sugiere…», «Conviene…», «Puede considerarse…». Nunca un infinitivo
    suelto («Ingresar a UCI»), «hay que», «debe», «siempre» ni «nunca». La
    fuerza del verbo es la de la guía: «recomienda» sólo donde la guía
    recomienda.
  - **Se entiende sola.** De 20 a 110 palabras (lo normal, 40 a 80), en
    frases completas: qué significa el resultado (con su cifra de riesgo),
    qué se sugiere hacer y con qué dosis, meta o plazo, qué vigilar o cuándo
    reevaluar, y qué cambia la decisión aunque el puntaje diga otra cosa.
  - **La primera frase resume**: la pantalla enseña la conducta entera, una
    frase por renglón.
  - Sin negritas (`**`): las versiones antiguas enseñan los asteriscos.
  - Si la escala sólo estima un riesgo, dice qué riesgo es y qué decisión
    apoya; no se inventa un tratamiento. Un consejo general de buena
    práctica va con «Conviene», y sin cifras que no estén en la fuente.
  - Si la guía tiene una edición nueva, se actualiza con ella.
- **`fuentes`**: la lista de posiciones en `referencias` (desde 0) que
  sostienen la conducta de ese resultado: `"fuentes": [2, 3]`. La app las
  enseña bajo la conducta.
- **`match_opcion_index`**: sólo si un nodo con `ramificar: true` la usa y
  sus opciones siguen ese orden; si no, `-1`. **Nunca** se cambia el orden
  ni el número de resultados de una escala que ya decide ramas sin revisar
  esos nodos (el validador lista y comprueba los índices).

---

## 8. Estilo de redacción

- Español con tildes. Decimales con **coma** en los textos («38,5 °C»); en los
  números del JSON, punto.
- Unidades con espacio y símbolos correctos: «°C», «lpm», «rpm», «mmHg»,
  «mg/dL», «SatO₂», «PaO₂/FiO₂», «≥», «≤», «×».
- Sin mayúsculas de título («Frecuencia cardiaca», no «Frecuencia Cardíaca»
  — se acepta la tilde de la RAE en ambas formas, pero una sola en la escala).
- Abreviaturas comunes sin explicar (FC, FR, PAS, PAM, IMC, TFG, UCI, VO,
  IV); las demás, la primera vez en `descripcion` o `ayuda`.
- La conducta no repite la categoría.
- **Español de Colombia**, como en los algoritmos (tabla en la NORMA de
  algoritmos §4): acetaminofén, cloruro de potasio, remitir, hospitalización,
  gases, ACV… `python3 tools/norma.py --vocabulario
  data/calculadoras/<escala>.json` lo revisa (`--corregir` aplica lo
  seguro); las citas literales no se tocan.

---

## 9. Imágenes

Lo pidió el dueño el 27 de diciembre de 2026. **Toda calculadora muy visual
lleva imagen**: la que pide mirar algo (una faringe, una úlcera, una TC, un
ECG, un trazado, la piel) o la que se entiende mejor viendo la enfermedad. Una
que sólo suma datos de laboratorio, antecedentes o preguntas (APACHE II, PHQ-9,
Barthel, la TFG…) no la necesita.

**Lo que nunca va:**

- **Ninguna imagen creada por Claude**: ni dibujos, ni esquemas, ni cortes de
  TC «ilustrados», ni imágenes generadas con IA. Siempre se parte de una foto o
  una imagen diagnóstica **real que ya existe** (la de PC-ASPECTS dibujada se
  quitó por esto).
- **Ninguna que repita lo que ya dicen los criterios**: una tarjeta con la tabla
  de la escala, sus puntos o su flujo sobra (así eran las de Tokio).
- Ningún paciente reconocible: se recorta el rostro o se elige otra. Tampoco
  fotos de personas detenidas o humilladas, por libres que sean.

**De dónde salen**, en este orden: (1) **la propia bibliografía de la
calculadora**, si su licencia lo permite (la ecografía de las guías de Tokio
2012 es CC BY y va en su escala); (2) artículos de PubMed Central; (3)
Wikimedia Commons; (4) los originales que ya están en
`tools/medios/figuras/<carpeta>/fuentes/`.

**La licencia se comprueba en la ficha, una por una**, porque la app es
comercial y con suscripción:

| Sirve | No sirve |
|---|---|
| Dominio público, CC0, CC BY, CC BY-SA | CC BY-**NC**, CC BY-**ND**, «uso educativo», «No restrictions», Radiopaedia, sin licencia o con la duda |

Una figura que un artículo libre tomó de otro («reproduced with permission»,
«adapted from») no queda cubierta por la licencia del artículo. Si la foto es
BY-SA, la versión editada va con la misma licencia (el editor lo escribe solo).

**Sí se editan**: recortar, juntar casos lado a lado, rotular en español,
señalar con flechas, anillos o medidas, tapar un letrero en inglés con su
traducción, o hacer un GIF que enciende las regiones de una TC o enseña un
signo en dos fotos. Colores de los señaladores: amarillo `#FDE047`, cian
`#22D3EE` y rosa `#F472B6`.

**Cómo quedan:**

- Una lámina responde a **una** pregunta («¿cómo se ve cada clase?»). Mejor las
  clases juntas para comparar que seis imágenes sueltas; dos láminas por
  calculadora, tres como mucho.
- Lo que ayuda a **marcar** un criterio va arriba (lo normal); lo que explica la
  enfermedad o confirma después, con `"posicion": "abajo"`.
- `titulo` corto y `pie` de una o dos frases con lo que hay que mirar y qué
  cambia en el puntaje. **Lo que señala cada flecha se toma del pie original**,
  no se adivina.
- El crédito no va escrito en la imagen: sale en la burbuja de la **(i)** de su
  esquina, desde `credito`. Sin autor o sin licencia, la web y la app no la
  enseñan.

```json
"imagenes": [{
  "url": "https://raw.githubusercontent.com/cosmicalotter/assets-medly/main/data/calculadoras/imagenes/centor_exudado.jpg",
  "titulo": "Exudado amigdalino", "pie": "…", "proporcion": 1.5,
  "info": "opcional: lo que dice la pantalla completa, con {#FDE047:colores}",
  "posicion": "abajo",
  "credito": {"autor": "…", "fuente": "Cureus 2025", "url": "https://doi.org/…",
              "licencia": "CC BY 4.0", "licencia_url": "…", "cambios": "…"}
}]
```

`credito` es una lista, con `parte` («Ia, IIb»), si la lámina junta fotos de
varios autores. **`imagenes` no se escribe a mano**: la arma el editor.

```bash
python3 tools/medios/hoja_fotos.py pmc "forrest AND ulcer" hojas/     # hoja de contacto, sólo CC BY y CC0
python3 tools/medios/hoja_fotos.py commons "Category:Tonsillitis" hojas/
python3 tools/medios/editar_foto.py --hoja hoja.jpg forrest           # arma sus láminas y su JSON
```

El original va en `tools/medios/figuras/calculadoras/fuentes/`, su ficha en
`originales.json` y la receta de la lámina en `imagenes.json` (la cabecera de
`editar_foto.py` dice cada llave). **Se mira cada lámina terminada** antes de
subirla: que la flecha caiga donde dice y que nada tape lo importante.
`imagenTopUrl` e `imagenBottomUrl` son las llaves viejas, sin crédito: ya no se
usan y el validador las rechaza.

---

## 10. Fuentes

**Nada clínico sin fuente**: cada punto de corte, coeficiente, criterio y
conducta sale de la publicación original o de la guía que la adopta, nunca
de memoria. Las fuentes se leen (PubMed, PMC, la guía), y la cita literal va
en `referencias[].texto`. Si una cifra de la escala actual no coincide con
la fuente, se corrige y se dice en el PR (entrada, valor anterior, valor de
la fuente, cita). Los PDF de guías no entran al repositorio.

---

## 11. Lista de comprobación

- [ ] Modelo según §1; sin totales codificados.
- [ ] `titulo`, `descripcion` (40-80 palabras), `instrucciones` si hay qué
  decir, `limitaciones`.
- [ ] Referencias: original + guía, con `url` y cita literal en `texto`.
- [ ] Tabla: nombres ≤ 30 caracteres, celdas ≤ 30, `detalles`/`ayuda`
  donde la etiqueta no basta, `entrada` en los valores medidos, `grupo` en
  las filas alternativas, colores por gravedad.
- [ ] Formulario: ids sin `e` inicial, `min`/`max` y `unidades` en cada
  número, `decimales`.
- [ ] `formulas` en LaTeX, `validacion` con cifras y cita, `tablas` si aportan
  (§2b).
- [ ] Si es visual, su imagen real y libre, con crédito (§9); ninguna creada por
  Claude ni que repita los criterios.
- [ ] Resultados: cubren todo, categoría corta, color; conducta completa que
  sugiere según la guía, con sus `fuentes`, en cada uno (§7); `match_opcion_index` sin romper ramas.
- [ ] `python3 tools/calculadoras.py <escala>`: 0 errores, nota ≥ 95.
- [ ] `python3 tools/norma.py --vocabulario data/calculadoras/<escala>.json`:
  sin español de España (salvo citas).
- [ ] Entrada en `indices/index_calculadoras.json` con URL raw completa,
  `categoria` y `palabrasClave` sin tildes; `node update_firebase_date.js
  --validar`.
- [ ] Tres casos de la publicación en el PR (entrada → total → categoría),
  incluidos los bordes.
