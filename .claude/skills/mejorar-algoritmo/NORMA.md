# Norma Empirica v2

Lo que tiene que llevar un algoritmo para darse por terminado. El formato de
cada llave está en `praxis/docs/algoritmos_json.md` (la fuente de verdad);
esto dice **cuándo** se usa cada una y **cuánto**.

La medida es doble y se lee junta:

| | qué contesta | meta |
|---|---|---|
| `galgo auditar --listar -a X` | ¿está completo lo que hay? (dosis con pastilla, pregunta en cada decisión, escala conectada, recortes) | **≥85** |
| `python3 tools/norma.py X` | ¿usa todo lo que la app sabe dibujar? (criterios, alertas, perlas, grado, por kg, imágenes, GIF, enlaces) | **≥80** |
| `galgo validar -a X --nivel error` | ¿se rompe algo? | **0 errores nuevos** de estructura o esquema |
| `python3 tools/norma.py --vocabulario X` | ¿se cuela español de España? (§4, «Español de Colombia») | **0 cambios automáticos** pendientes; los «revisar», decididos uno a uno |

Las metas numéricas de `norma.py` están en su diccionario `METAS`. Si se
cambian, se cambian allí y aquí a la vez.

---

## 1. La silueta

```
[Nombre del tema]                    portada: el tema y sus definiciones
 ├── Diagnóstico                     estilo "rama"
 ├── Gravedad                        estilo "rama"   (si la guía estratifica)
 ├── Tratamiento                     estilo "rama"
 ├── Situaciones especiales          estilo "rama"   (embarazo, ERC, pediatría, anciano…)
 └── Seguimiento                     estilo "rama"
```

- Entre 2 y 5 secciones. Una sección sin al menos 3 pasos se funde con otra.
- **El título de una sección es una sola palabra**: «Diagnóstico»,
  «Gravedad», «Tratamiento», «Resolución», «Seguimiento». Sólo cuando una
  palabra no basta, dos o tres: «Situaciones especiales». Nada de «Diagnóstico
  y confirmación de la crisis» ni de barras («Estratificación / gravedad»).
- Portada: el `titulo` de la raíz es el nombre del tema (es el título del
  mapa) y su `texto` son **las definiciones del tema**, en lista: una viñeta
  por entidad que el algoritmo trata (`- **Colecistitis aguda:** …`,
  `- **Coledocolitiasis:** …`, `- **Colangitis aguda:** …`). Cada definición
  es la explícita y técnica que da la guía, completa pero directa: una o dos
  líneas, sin conducta ni dosis. Además de qué es, cada definición resume lo
  técnico que la guía usa para delimitarla: los **criterios simples** (los que
  el algoritmo desarrolla después en su sección), los **límites de tiempo**
  (cuándo es aguda o crónica, los minutos que definen un estado, la ventana
  de una complicación) y los umbrales que la definen. Entre dos y cinco
  viñetas; la portada es lo primero que se ve y no puede asustar. Cada una lleva su cita literal y
  página en las `referencias` de `nodo_raiz`. Si la guía no define una
  entidad, no se escribe de memoria: se deja fuera y se dice en el PR.
  `descripcion` es la **entradilla**: un párrafo natural y general, en frases
  completas («En este algoritmo se abordan las patologías agudas de la vía
  biliar más frecuentes en cirugía: cómo llegar al diagnóstico, estimar la
  gravedad…»). Dice qué problema cubre, en qué contexto, qué partes recorre y
  a quién no cubre. Complementa las definiciones y no las repite: no define
  ni enumera las entidades con sus criterios (eso va debajo, en la lista).
  **Breve: una o dos frases, unas 25-35 palabras.** Las partes se nombran,
  no se explican; nada de fármacos, situaciones especiales ni detalles que ya
  están en el mapa. Ejemplos de la medida:
  - «En este algoritmo se abordan las patologías agudas de la vía biliar más
    frecuentes en cirugía: diagnóstico, gravedad y cuándo indicar
    antibiótico, drenaje, endoscopia o cirugía.»
  - «En este algoritmo se aborda al niño con crisis epilépticas: la
    convulsión en curso, la primera crisis, el tratamiento según el tipo y el
    seguimiento. No incluye el periodo neonatal ni la crisis febril simple.» Además `especialidad`, `actualizado` (la app lo pone en una franja al pie de
  la portada) y `referencias` generales con `url`. **Sin `puntos_clave`**: la
  portada ya no los enseña. Nada de lista de fuentes en `texto`.
- **En la biblioteca** el algoritmo se ve como nombre, guías y definiciones:
  su entrada en `indices/` lleva `titulo` conciso (el nombre del tema, sin
  «Manejo de…» ni la guía) y `descripcion` con **las guías principales**
  separadas por « · » («Tokio 2018 · WSES 2020 · ASGE · ESGE»); debajo la app
  enseña las definiciones de la portada en tres líneas como mucho. Por eso la
  primera viñeta de la portada debe entenderse sola. Al terminar un algoritmo
  oculto, se pregunta al dueño antes de quitar `"oculto": true` del JSON:
  desocultarlo lo publica para todos los usuarios.
- **Cada sección es un algoritmo de verdad**: cadenas ordenadas que se
  dividen donde la guía decide por un dato, con todas sus respuestas y sus
  vueltas. El modelo es `data/Adultos/crisishiperglicemica.json` (su mapa,
  en «El modelo», abajo); un algoritmo nuevo o reformado tiene que parecerse
  a él. Las reglas:
  - **Dividir es una herramienta, no un requisito.** Se parte una sección
    sólo cuando la patología lo amerita: cuando la guía hace cosas
    distintas a cada grupo durante **varios pasos** y el usuario, en ese
    punto del recorrido, ya conoce el dato que separa. Si las entidades
    comparten casi todo el manejo y sólo cambia una dosis o un plazo, no se
    parte: la diferencia va en la opción, en una tabla o en una viñeta. La
    pregunta que divide va **donde cae en el orden clínico** (en el
    diagnóstico, la gravedad, el tratamiento o el seguimiento; no
    necesariamente al empezar el tratamiento) y se redacta para ese punto:
    «¿Cuál es el trastorno que vas a tratar?» es la del modelo, no una
    fórmula que se copia. Antes de partir, preguntarse: ¿un clínico, en este
    paso, haría de verdad esta pregunta? Si no, no se parte.
  - **Se divide por trastorno cuando lo amerita.** Si la guía trata distinto
    a cada entidad a lo largo del tratamiento, este empieza con una
    pregunta como «¿Cuál es el trastorno que vas a tratar?» y cada
    respuesta abre **su propia cadena** (CAD, CAD
    euglucémica, EHH), con un `color` fijo en la opción y, en la
    `descripcion` de la opción, los criterios que identifican la entidad.
    Las cadenas se juntan donde el tratamiento vuelve a ser común (la CAD
    euglucémica hace su primer paso propio y sigue por la de la CAD). La
    calculadora diagnóstica con `ramificar` lleva a esas mismas entidades,
    con los mismos colores, más «Ninguno: otra causa» en gris.
  - **Las separaciones van en cualquier sección, no sólo en el
    tratamiento.** Donde la guía trata distinto a cada grupo de pacientes,
    la sección se parte en cadenas con su color, igual que el tratamiento:
    el diagnóstico, por lo que decide el camino (la hemodinámica del ABCDE,
    el tipo de entidad que confirma la imagen o la calculadora); la
    gravedad, por sus grados; la hospitalización o el seguimiento, por lo
    que cambia la conducta (en el ACV isquémico, la reperfusión que
    recibió: trombólisis, sólo trombectomía o ninguna, cada una con su meta
    de PA y su vigilancia). El diagnóstico que clasifica entidades lo hace
    con los mismos nombres y colores que el tratamiento. Un paso al que
    llegan varias cadenas de una sección devuelve a cada una a la suya con
    la pregunta que las separa («¿Qué reperfusión recibió?»).
  - **No hay un número fijo de cadenas.** Son tantas como grupos distinga
    la guía (dos, tres o más) y se reparten para que el camino cubra toda
    la enfermedad y sea cómodo de recorrer. Donde la guía no distingue, no
    se inventa una división.
  - **Dentro de cada cadena, los pasos van en el orden en que se hacen**
    («líquidos → potasio → insulina → bicarbonato → fosfato →
    complicaciones → vigilancia → dextrosa → ¿resuelta?»). Un paso que sólo
    sigue adelante lleva una única respuesta con el dato que lo cierra
    («Insulina en marcha»).
  - **Cada decisión de la guía es una pregunta con todas sus respuestas.**
    No hay «Sí» sin su «No»: la respuesta negativa también lleva a algún
    sitio, y si la guía dice qué hacer en ese caso, a su propio paso (PAS
    menor de 90 → choque → «¿Ha subido la PAS con los bolos?» → No → choque
    refractario). Las opciones de una pregunta **no se solapan y cubren
    todos los casos**, con los límites como los da la guía («1,0 mmol/L o
    menos», «Más de 1,0 y menos de 3,0», «3,0 mmol/L o más»).
  - **La vigilancia es un paso de la cadena con su pregunta de ritmo**
    («¿Bajan las cetonas al menos 0,5 mmol/L/h?», «¿A qué ritmo baja la
    osmolalidad cada hora?»): cada ritmo lleva a su paso (respuesta lenta,
    caída demasiado rápida) y de ahí se vuelve a la vigilancia. En la
    vigilancia van también las medidas de todo el ingreso (HBPM, cuidado de
    los pies, balance de líquidos). Las **complicaciones del tratamiento**
    son una pregunta del bucle («¿Tiene algún signo de complicación?»), con
    una respuesta por complicación (edema cerebral, hipoglucemia) y «No,
    ninguno» hacia la vigilancia.
  - **«Aún no» vuelve atrás, nunca al principio de la sección**: al bucle de
    su propia cadena (la pregunta de complicaciones o la vigilancia), o al
    mismo paso cuando es «reponer hasta que…» (potasio bajo, bicarbonato:
    «¿Ha subido ya…?» → «Aún no»). Una opción como «Ya lleva dextrosa»
    evita repetir en cada vuelta un paso que se hace una sola vez.
  - **Un paso al que llegan varias cadenas devuelve a cada una a la suya**:
    pregunta «¿Qué crisis estás tratando?» y cada respuesta, con el color de
    su cadena, vuelve a su vigilancia (edema cerebral → CAD o EHH).
  - **Una entidad que sigue la cadena de otra lleva sus propios criterios**
    de vigilancia y de resolución (la mixta va por la cadena de la CAD, pero
    vigila también la osmolalidad y se resuelve cuando cumple los criterios
    de las dos).
  - Una misma pregunta no se repite en varios pasos de una cadena (la de la
    glucosa, una sola vez, en su paso).
  - El **ABCDE** sólo existe en los algoritmos de urgencia (§2) y se divide
    por la hemodinámica cuando la guía actúa distinto (PAS ≥90 → criterios;
    PAS <90 → choque).
  - Una **sección menú** (Situaciones especiales) es una `rama` con varias
    opciones y un `pie_nodo` que pregunta («¿Qué situación especial tiene
    el paciente?»).

  **El modelo** (Crisis hiperglucémicas, 58 pasos). Las opciones de cada
  pregunta van entre paréntesis; ↺ es el «Aún no» que repite el paso:

  ```
  Diagnóstico   ABCDE: ¿PAS al llegar? (≥90 → criterios · <90 → choque: ¿sube con los bolos? Sí → criterios · No → choque refractario)
                Criterios, calculadora con ramificar: CAD → gravedad (leve/moderada · grave) → ¿criterios de UCI? → Tratamiento
                  · CAD euglucémica → ¿alcohol o ayuno? · EHH → confirmar · Mixta · Ninguno: otra causa → diferencial
  Tratamiento   ¿Cuál es el trastorno que vas a tratar?
   CAD o mixta (azul)   líquidos (¿cautela? No · Sí → esquema prudente) → ¿potasio? (<3,5 reponer ↺ · 3,5-5,0 · >5,0)
                        → insulina (IV · SC) → ¿pH <7,0? (No · Sí → bicarbonato ↺) → ¿fósforo bajo con clínica? (No · Sí → reponer)
                        → ¿complicación? (No, ninguno · baja la conciencia → edema cerebral · la glucosa cae demasiado → hipoglucemia)
                        → vigilancia: ¿bajan las cetonas ≥0,5/h? (Sí → glucosa · No → respuesta lenta → ¿complicación?)
                        → ¿glucosa <250? (Sí → dextrosa · Ya lleva dextrosa · Aún no → ¿complicación?)
                        → ¿resuelta? (Sí → Seguimiento · Aún no, antes de 24 h → ¿complicación? · No, tras 24 h → sin resolver)
   CAD euglucémica      dextrosa desde el inicio → sigue la cadena de la CAD
   EHH (morado)         líquidos → ¿potasio <3,5? (No · Sí → reponer ↺) → ¿cetonas? (≤1,0 · >1,0 y <3,0 → insulina 0,05 · ≥3,0 o acidosis → cadena de la CAD)
                        → vigilancia: ¿ritmo de la osmolalidad? (3-8 → glucosa · <3 o sube → lenta · >8 → demasiado rápida)
                        → ¿cómo baja la glucosa? (<250 → dextrosa · baja bien · se estanca → insulina · ya lleva dextrosa) → ¿resuelta? (Sí · Aún no)
   Edema cerebral       ¿Qué crisis estás tratando? (CAD o mixta → su vigilancia · EHH → la suya)
  Seguimiento   ¿Puede comer y beber? (Sí → basal-bolo · No → ayunas → basal-bolo) → alta → seguimiento
  Situaciones   ¿Qué situación especial tiene? (iSGLT2 · embarazo · anciano, diálisis o insuficiencia cardiaca)
  ```

  Antes de escribir los nodos, se dibuja así el mapa del algoritmo que se
  trabaja: qué pregunta divide cada sección (por trastorno en el
  tratamiento, y donde la guía separe en el diagnóstico, la gravedad o el
  seguimiento), todas las respuestas de cada pregunta y adónde vuelve cada
  «Aún no».

  **El segundo modelo** (Patología biliar aguda,
  `data/Adultos/patologia_biliar.json`, noviembre de 2026) enseña lo que el
  de las crisis no tiene:
  - **Un paso común dentro del flujo**: el antibiótico empírico, que
    comparten la colecistitis y la colangitis, es una rama («Colecistitis o
    colangitis») y devuelve a cada una a su cadena («¿Cuál de las dos
    infecciones estás tratando?»); la coledocolitiasis sin infección no pasa
    por él. Los «Antibiótico y dosis» de otras secciones son saltos laterales
    a ese paso.
  - **Un paso al que se llega desde lejos, escrito para entenderse solo**:
    explica la gravedad en llano, con los grados de Tokio entre paréntesis
    (§4, «Las piezas de un nodo»).
  - **Nodos-enlace con la respuesta en el rótulo** y, donde no se entiende
    solo, con `contexto` en lenguaje natural («Aún no, o intermedio o alto
    sin resolver» → Estimar el riesgo de coledocolitiasis; §4, «Preguntas y
    opciones»).
  - **Saltos entre secciones** al nodo de sección y **varias calculadoras
    por paso** (Charlson y ASA) con su texto de acción.

  **El tercer modelo** (Sepsis y choque séptico, `data/Adultos/sepsis.json`,
  noviembre de 2026) es el de una urgencia completa, de la llegada al
  seguimiento tras el alta, en cinco secciones (Diagnóstico, Reanimación,
  Infección, Soporte, Seguimiento). Enseña:
  - **Un ABCDE que reparte por el dato**: su pregunta («¿Tiene hipotensión o
    lactato alto al llegar?») tiene tres respuestas con los límites de la
    guía (hipotensión → Reanimación con el antibiótico en 1 h; lactato
    >2 mmol/L con PA normal → Reanimación, con el plazo según la sospecha;
    ninguno → estimar la sospecha), cada una con su `contexto`.
  - **Plazos según el grado de sospecha**: una tabla de grados (definitiva,
    probable, posible, improbable) y un paso por grado (antibiótico en 1 h,
    buscar otra causa antes de 3 h, diferir y vigilar), cada uno con su
    pregunta de vuelta si el paciente empeora.
  - **Una escalera de tratamiento** (norepinefrina → vasopresina →
    adrenalina → choque refractario), cada peldaño con su pregunta «¿Alcanza
    la meta?» y su salida a la vigilancia.
  - **Un bucle de vigilancia con una pregunta de dos datos** («¿Cómo están
    la PAM y la perfusión?») y cuatro respuestas sin huecos que devuelven al
    peldaño que toca (sin vasopresor, con norepinefrina, sin respuesta a
    volumen), y un paso de salida con su «Aún no» («¿Ya no necesita
    vasopresor?»).
  - **Un paso que sirve a dos entradas** (el choque refractario: hipoperfusión
    sin disfunción cardiaca o choque con tres vasopresores), escrito para las
    dos, con un `contexto` que lo dice.
  - **Saltos laterales desde el bucle** a lo que se hace durante todo el
    ingreso (medidas, riñón, objetivos de cuidado) y la vuelta desde Soporte
    a la vigilancia del choque.
  - **La guía internacional como eje** y, donde decide lo local, el consenso
    colombiano (con su discrepancia) y los esquemas de otros algoritmos de
    la app copiados con su cita exacta (neumonía, ITU, vía biliar), con
    enlace a esos algoritmos.
  - **Citas comprobadas antes de escribir**: el JSON se generó con un script
    que busca cada `referencias[].texto` en el texto de su página del PDF y
    se niega a escribir si alguna no aparece; las que siguen en la página
    siguiente llevan el rango («878-879»).
- **Color por rama.** La app da a cada rama hermana un tono distinto (azul,
  turquesa, púrpura, rosa, cian) y sus pasos siguientes lo heredan: la
  tarjeta, su título, su pill y su línea. No hace falta escribir nada; un
  `color` en la opción lo fija a mano cuando la entidad tiene un color
  propio en todo el algoritmo (por ejemplo, la CAD siempre azul). La
  portada, las secciones y los estados clínicos (`peligro`, `advertencia`,
  `exito`) guardan el suyo, y Sí/No conservan su verde y su rojo.
- **Un camino no se mete en otra sección.** Cuando el final de un camino
  continúa en otra sección (el diagnóstico confirma una colecistitis y sigue
  su tratamiento), la opción apunta al **nodo de sección** de destino
  (`nodo_colecistitis`), no a un paso intermedio de ella. La app no cuelga
  esa sección debajo: la abre en su sitio, arriba, y en la tarjeta deja un
  botón «Ir a Colecistitis aguda». Si el destino tiene que ser un paso
  concreto de otra sección, la app hace lo mismo (lo abre en su sección y
  deja «Sigue en la sección …»), pero en las versiones viejas se duplicaría:
  se prefiere el nodo de sección.
- Ningún nodo existe para decir «fin» o «continuar manejo». Una vía acaba en
  el último paso que dice algo útil.
- **Los ids existentes no se renombran ni se borran**: las notas que cada
  usuario escribe en un paso se guardan con el id del nodo (`nodoId`), y un id
  que desaparece se lleva sus notas. Si un nodo sobra, se reescribe; si hay
  que partirlo, el id viejo se queda con la primera mitad.
- Ids nuevos: minúsculas ASCII con prefijo de sección (`diag_`, `estr_`,
  `trat_`, `esp_`, `seg_`).

## 2. Lo que no puede faltar (los datos cruciales)

Un algoritmo contiene **todo lo que hay que hacer cuando llega un paciente con
esa patología**, en el orden en que se hace: desde que cruza la puerta hasta el
alta y el seguimiento. Quien lo abra de guardia no debería tener que buscar
fuera ningún paso (la estabilización, las pruebas de la primera hora, la
monitorización, las complicaciones del tratamiento, el alta).

Cada algoritmo se recorre contra esta lista. Lo que la guía trae y el mapa no,
es un hueco; lo que la guía no trae, no se escribe.

- **Llegada y estabilización** (sólo en las urgencias en que el paciente
  puede llegar inestable: CAD, sepsis, ACV, colangitis…; **nunca** en un
  algoritmo crónico o de consulta, como VIH, hipertensión o diabetes
  ambulatoria): el **ABCDE** como primer paso del recorrido, antes de confirmar el diagnóstico (vía aérea,
  respiración, circulación con su acceso y su primer bolo, estado
  neurológico, exposición con temperatura y búsqueda del desencadenante), y
  las pruebas de la primera hora como `checklist`. Cada letra con lo que la
  guía dice para esa patología, con su cita; si la guía no lo trae, se cita
  la guía de la patología que sí lo dice (p. ej. JBDS para el ABCDE de la
  cetoacidosis). Si la guía actúa distinto según la hemodinámica, el ABCDE
  termina en una pregunta («¿Qué presión arterial sistólica tiene al
  llegar?») y el choque tiene su propio camino (§1). En un algoritmo de
  consulta (no urgente), la primera valoración ordenada ocupa ese lugar.
  **El ABCDE no es una plantilla.** No se copia el de otro algoritmo: cada
  letra dice sólo lo que esa patología cambia (qué buscar, qué medir, qué
  hacer distinto), las letras sin nada propio se juntan o se resumen en una
  frase, y el título, la pill, el `contexto` y la pregunta final salen de
  la patología («Buscar el foco biliar y la sepsis al llegar», no
  «Estabilizar con el ABCDE» en todos). Si dos algoritmos acaban con el
  mismo ABCDE palabra por palabra, uno de los dos está mal.
- **Definición y criterios diagnósticos**, contados («2 de 4») y completos.
- **Criterios de gravedad** con sus umbrales y la escala que usa la guía.
- **Criterios de ingreso, de UCI y de alta**, cada uno como `checklist`.
- **Soporte vital cuando aplica**: criterios de intubación o de ventilación no
  invasiva, metas de oxigenación, metas hemodinámicas (PAM, diuresis,
  lactato), con cifras.
- **Tratamiento completo**: primera línea, alternativa (alergia, embarazo,
  ERC), segunda línea si falla y **el criterio de fallo** que la dispara.
- **Dosis**: fármaco, dosis, vía, frecuencia, máximo y duración. Ajuste renal
  o hepático si la guía lo da.
- **Complicaciones del tratamiento** (hipoglucemia, hipopotasemia, edema
  cerebral, sobrecarga de volumen, caída demasiado rápida de la
  osmolalidad): qué las anuncia y qué hacer, como pregunta del bucle de
  vigilancia (§1), no como un párrafo en un paso.
- **Medidas de todo el ingreso** (tromboprofilaxis, cuidado de los pies,
  balance de líquidos): en el paso de vigilancia de cada cadena.
- **Signos de alarma y cuándo remitir**, con el motivo.
- **Seguimiento**: cuándo se revisa y qué se mide.
- **Discrepancias** entre guías cuando hay dos y se contradicen.

## 3. Cada herramienta, cuándo y cuánto

| llave | cuándo | cuánto |
|---|---|---|
| `checklist` | criterios que se marcan con el paciente delante: ingreso, UCI, intubación, alta, requisitos antes de un procedimiento. Si de los criterios sale un resultado que decide la rama (diagnóstico definitivo/sospecha, grado, riesgo), va una calculadora con `ramificar` | al menos 2 por algoritmo, 1 por cada 12 nodos clínicos |
| `alertas` | lo que mata o daña si se pasa por alto: contraindicación, «no hacer», Clase III | 1 por cada 10 nodos; 1-2 por nodo como mucho |
| `nota_adicional` | la perla: el error frecuente, la población especial, el truco de exploración, el matiz que cambia la conducta | 1 de cada 3-4 nodos clínicos |
| `evidencia` | la fuerza de la recomendación que da la guía para ese paso. La app enseña una **etiqueta corta, igual en todos los algoritmos**, y el detalle al pasar el ratón o al tocarla. **GRADE** (MinSalud, OMS, IDSA, ACOG, SMFM, KDIGO…): `{"fuerza": "fuerte", "certeza": "moderada", "fuente": "MinSalud 2025", "texto": "<detalle tal como lo dice la guía>"}` → «Fuerte · B». `fuerza`: `fuerte`, `condicional` o `débil` (con «en contra» si lo es: `fuerte en contra`), `consenso` o `buena práctica`; categorías de la OMS: `recomendado`, `no recomendado`, `según el contexto`; AAOS y AUA: `moderada`, `limitada`. `certeza`: `alta` (A), `moderada` (B), `baja` (C), `muy baja` (D); un rango con «a» (`muy baja a moderada` → «D-B»). En el GRADE numérico, 1 es `fuerte` y 2 `débil` («1C» = `fuerte` + `baja`). **AHA/ESC**: `{"clase": "IIa", "nivel": "B"}` (sin -R, -NR, -LD, -EO) → «IIa · B». Otro sistema de letras (SIGN de MinSalud 2013, ADA, niveles de ACOG, GINA): `{"nivel": "B", "texto": "…"}` → «Nivel B». **La etiqueta nunca lleva texto libre**: lo que la guía dice va en `texto`, que va siempre y dice la fuerza y la certeza en palabras, como la guía («IDSA 2025: recomendación condicional, certeza muy baja a moderada»): es lo único que enseña el globo (y lo único que leen las versiones de la app anteriores a noviembre de 2026); si el paso junta dos recomendaciones, `fuerza` y `certeza` son las de la principal y la otra va en `texto`. `norma.py` lista la `evidencia` que no tiene estos campos | siempre que la guía los dé; si no, nunca |
| `farmacos` | todo fármaco nombrado con dosis en la guía | todos |
| `farmacos[].por_kg` | toda dosis «/kg», con `tope` y `concentracion` si la guía los da | todas (en pediatría es obligatorio) |
| `tabla` | dosis por peso o edad, metas, estadios, criterios que se consultan de un vistazo, y los **criterios por entidad** (resolución de la CAD y del EHH, grados): una fila por entidad, la clave corta a la izquierda («CAD», «EHH») y en la otra columna sus criterios **en viñetas, uno por línea** (`"- Leucocitos **>18.000/mm³**\n- **Masa dolorosa** en el hipocondrio derecho"`), con las cifras en negrita; nunca encadenados en una frase con comas («hipotensión con…, conciencia alterada, PaO₂/FiO₂…»). La app dibuja las viñetas dentro de la celda. En la tarjeta es una de las piezas del final (una por fila) (con la dosis, la perla, las discrepancias y los enlaces), con su `titulo`: corto, que quepa en media tarjeta («Ritmo de respuesta», «Criterios de resolución»). Si el texto la nombra («al ritmo de **la tabla**», «comprobar en **la tabla**»), esa frase va en `tabla.en_texto` y la abre; el texto no repite lo que está en la tabla | cuando la guía trae la tabla o los criterios se comparan por entidad |
| `cronometros` | **no usar por ahora**: su uso en la app todavía no está definido | nunca |
| `calculadora` | el paso que estratifica con una escala | toda escala que la guía use; por URL |
| `calculadora` + `ramificar` | **criterios que dan un resultado y de él sale la conducta** (diagnóstico de Tokio: definitivo / sospecha / no; gravedad por grados; riesgo alto / intermedio / bajo): la calculadora lleva a la rama que toca, en vez de una `checklist` que el médico interpreta solo. Criterios por grupos con textos largos → formulario Sí/No, no tabla (skill `crear-calculadora`) | siempre que exista o se pueda crear la escala |
| `media` | ver ayuda a decidir: exploración, signo, técnica, imagen diagnóstica, ECG, lesión, dispositivo. Toda imagen lleva **su título escrito dentro** (las figuras de `base.js` ya lo traen; a una foto se le pone con `franja_credito.py --titulo`) y un pie (`descripcion`) **breve, ≤18 palabras**, que diga qué se ve, sin crédito. Y un **`info`** (texto del visor a pantalla completa): un párrafo de 25-60 palabras en frases completas, sin saltos de línea, que explica qué señala cada flecha, qué significa y por qué importa (§4) —teñida con su hex exacto, `{#FDE047:flecha amarilla}`— y aporta lo que el pie no dice, con fuente. Si afirma una cifra, un criterio o una conducta, la imagen lleva sus **`referencias`**: sólo las que respaldan ese texto (copia de las que ya cita el algoritmo, `imagen_evidencia` por URL raw), que el visor abre con el botón del libro; ver «Texto de información» en la skill `imagenes-clinicas`. Una foto o figura real va en el lienzo de Empirica (título y subtítulo dentro, imagen recortada, leyenda debajo con una caja por señalador y su color, crédito; skill `imagenes-clinicas`, «Foto o figura real rotulada»). **Si el original ya trae flechas o recuadros, se usan y se citan con su color («Flechas rojas: …», sin escribir «del original»): no se añade otro señalador encima**; como mucho, un rótulo en español sin forma. **Un flujograma de la guía que repite el algoritmo no va en `media`** (ni en GIF): va como imagen fija en las fuentes del paso (`referencias[].imagen_evidencia` con la URL raw). **Con dos o más imágenes en un nodo, la app las pone de dos en dos y lado a lado** (la que sobra, a todo el ancho): en media columna la imagen sólo se reconoce y se lee al tocarla, así que el título escrito dentro y el pie corto cuentan aún más, y más de cuatro alargan la tarjeta | **El nivel de síndrome coronario agudo** (`sindromecoronario.json`, noviembre de 2026; skill `imagenes-clinicas`, «El diseño de síndrome coronario agudo»): **≈4 de cada 10 nodos clínicos** (el mínimo de `norma.py` es el **38 %**), la mayoría **reales editadas** (foto, Rx, ecografía, TC, angiografía, ECG, dispositivo) con **señaladores de varios colores** y una caja de leyenda por color; **fotos de la escena** del procedimiento (sala, equipo, dispositivo); **esquemas de decisión** con tarjetas de color por categoría; galería (2-4) donde se comparan hallazgos o se ve un antes y un después. Una figura puede repetirse en **cadenas paralelas** (el ECG del potasio bajo en la CAD y en el EHH), con su `en_texto` y su `info` adaptados a cada paso; nunca en dos pasos seguidos del mismo camino |
| `media[].en_texto` | la frase del texto que la imagen ilustra («signo de Murphy»): la app la subraya con un icono de imagen y al tocarla abre la imagen o el GIF. Nunca «(GIF)» ni «(ver imagen)» en el texto | toda imagen que tenga su frase en el texto |
| GIF en `media` | algo que se mueve: técnica, maniobra, signo dinámico, secuencia de un protocolo, o el recorrido de una imagen real hallazgo por hallazgo | **al menos 2 por algoritmo**: uno **hecho sobre una imagen real** cuando hay imagen diagnóstica, técnica o dispositivo, y uno **de flujo** (línea de tiempo cuyo marcador avanza mientras se encienden los pasos de una decisión: `sindromecoronario/farmacoinvasiva.html`, `pancreatitis/primeras72.html`) |
| `enlaces` | otro algoritmo relacionado (complicación, diagnóstico diferencial), una calculadora fuera del flujo, un salto interno para reevaluar. La app los pone al final de la tarjeta, **una pieza por fila y a todo el ancho** (con la tabla, la dosis, la perla y las discrepancias; las calculadoras primero, en naranja): el `texto` tiene que caber en media tarjeta, **corto** («ACV isquémico», «Fósforo bajo: fosfato»; no «ACV isquémico (desencadenante)»). En un paso **sin ramas**, el **primer enlace interno** es el que sigue el camino («Ir al tratamiento»): la app lo pone en el pie, a la derecha, y «mantener ↓» lo sigue («Fin de ruta» sólo sale en un paso sin ramas ni enlaces); por eso va **primero** el principal y después los demás saltos **Texto de cada enlace:** a otro algoritmo, sólo su nombre («Sepsis y choque séptico», no «Ver algoritmo de sepsis»): la app antepone «Algoritmo»; a una calculadora, la acción («Calcular el índice de Charlson», «Clasificación ASA»): la app la dibuja igual que la calculadora principal, a todo el ancho y en naranja, sólo que no elige rama. Un salto interno lateral lleva a un paso con rama propia (§4). | al menos 2 hacia fuera |
| `discrepancias` | dos guías dicen cosas distintas para el mismo paciente **y eso cambia lo que se hace**: la dosis, el destino (planta, intermedios, UCI), el momento de un tratamiento o un umbral que cambia la conducta. Una diferencia de redondeo o de unidades (>198 frente a ≥200 mg/dL, ≤90 frente a ≤90-120 mg/dL/h) **no** se escribe: el algoritmo ya eligió y sólo confunde. La app las enseña como un aviso pequeño en la cabecera de la tarjeta, junto a las fuentes, que abre una hoja | sólo las que cambian la conducta; nunca inventadas (en Crisis hiperglucémicas, 15 en 58 pasos) |
| `chips` | población, urgencia, clase. Van en la cabecera, a la derecha del tipo de paso («CRÍTICO · UCI»): una o dos palabras cada uno | 1-3, no en todos los nodos |
| `contexto` | el porqué del paso **cuando no es obvio** (§4): la app lo pinta en un cuadro teñido, como el de las definiciones de la portada | sólo donde aporta: un tercio de los nodos clínicos más o menos (en Crisis hiperglucémicas, 14 de 53), con **25 palabras** como mucho |
| `formulas` | **toda fórmula** que el texto nombra (osmolalidad efectiva, sodio corregido, anion gap, déficit de agua…): en el texto va **el nombre** («calcular la osmolalidad efectiva»), nunca la notación plana («2 × Na + glucosa / 18»). La app la marca como la frase de una imagen, pero en naranja (subrayada, texto teñido y un Σ pequeño arriba a la derecha) y al tocarla abre la fórmula dibujada (fracciones, subíndices, símbolos), con las fuentes en el botón del libro. Cada entrada: `en_texto` (la frase exacta), `titulo`, `tex` (LaTeX), `variables` (`[["[Na⁺]", "sodio sérico (mEq/L)"], …]`), `nota` breve si hace falta (unidades, corte) y `referencias` con la cita de la guía | toda fórmula que la guía da |
| `burbujas` | **el dato extra** que no cabe en la viñeta pero vale la pena: el mecanismo que explica una conducta («por qué la urea no es un osmol eficaz»), un matiz fisiopatológico, un dato histórico o de la evidencia que ayuda a recordar. La app subraya con puntos en ámbar la frase de `en_texto` y le pone una bombilla pequeña arriba a la derecha, como a las frases que abren una imagen o una fórmula; al tocarla abre `titulo` + `texto` (1-3 frases), con sus `referencias` en el botón del libro. Buenos candidatos: la cifra que engaña (potasio «normal» en la CAD), el porqué de una prohibición (bicarbonato de rutina), el ritmo que no se debe pasar (osmolalidad), la elección entre dos opciones (salino o balanceado). **Con mesura**: sólo si es clínicamente importante o de verdad interesante; lo que cambia la conducta va en el texto, una perla o una alerta, y el globito no repite una perla | 0-1 por nodo, y 2-3 en un nodo de viñetas muy resumidas (§4, uso inteligente); **1 de cada 3-4 nodos clínicos** |

## 4. Cómo se escribe

Estilo decidido con el dueño en octubre de 2026 (sustituye al «telegráfico de
guardia»). La app la usa también un estudiante que empieza: cada nodo tiene que
entenderse solo, sin dar por sabido el protocolo. Se escribe con las palabras y
los conectores necesarios («porque», «hasta que», «mientras», «si…, entonces»),
pero sin relleno.

**Sin elipsis.** Cada frase lleva su verbo y sus artículos y preposiciones;
no se comprime a estilo de apunte:

| así no | así sí |
|---|---|
| «mejor que con la tira de orina» | «es mejor que con la tira de orina» |
| «valorar intermedios o UCI» | «valorar el requerimiento de cuidados intermedios o de UCI» |
| «potasio <3,5 → no insulina» | «si el potasio es menor de **3,5 mEq/L**, no empezar la insulina» |

**Unidades: las de Colombia.** Se escriben las unidades convencionales que
usan los laboratorios colombianos, aunque la guía use el SI:

| analito | unidad | si la guía sólo da mmol/L |
|---|---|---|
| glucosa | **mg/dL** | × 18 (33,3 mmol/L = **600 mg/dL**) |
| creatinina | **mg/dL** | ÷ 88,4 (µmol/L → mg/dL) |
| urea | **BUN en mg/dL** | urea mmol/L × 2,8 |
| calcio, fósforo, magnesio | **mg/dL** | × 4,0 · × 3,1 · × 2,43 |
| sodio, potasio, cloro, bicarbonato, anion gap | **mEq/L** (y las dosis de cloruro de potasio y de bicarbonato en **mEq**: «**10-20 mEq/h**») | igual cifra: son iones de carga 1, 1 mmol/L = 1 mEq/L |
| β-hidroxibutirato, lactato | mmol/L (no tienen equivalente en mEq) | — |
| osmolalidad | mOsm/kg | — |
| fosfato (dosis) | mmol, como la guía («**20-30 mmol** de fosfato de potasio») | — |

- Las fórmulas, también en mg/dL («glucosa/18», «BUN/2,8»).
- Si la guía sólo da la cifra en mmol/L, la cita literal se queda como está
  y el texto da la conversión redondeada como la guía (**250 mg/dL**, no
  «249,8»). Si al convertir la cifra resulta extraña (cae en el rango normal,
  no cuadra con otra guía), no se corrige: se consulta con el dueño.

**Palabras fijas.** Un fármaco IV continuo es una **«infusión»** («infusión
de insulina a **0,1 U/kg/h**»), nunca «perfusión» (que queda para el riego de
un órgano: «perfusión renal»). Los sueros, con su nombre completo:
**«solución salina 0,9 %»** (no «salino» ni «suero salino»), **«solución
salina 0,45 %»** y **«lactato de Ringer»** (no «Ringer lactato»).

**Español de Colombia.** La app es colombiana y muchas guías llegan con el
español de España: se escribe como se dice en un hospital colombiano. Las
citas literales (`referencias[].texto`) se quedan como están.

| así no | así sí |
|---|---|
| paracetamol · metamizol | **acetaminofén** · **dipirona** |
| cloruro potásico · bicarbonato sódico · valproato sódico | **cloruro de potasio** · **bicarbonato de sodio** · **valproato de sodio** |
| amoxicilina-clavulánico | **amoxicilina-clavulanato** |
| sueros (los que se ponen IV) | **líquidos IV** (el suero sanguíneo y el «suero casero» de AIEPI se quedan) |
| derivar a hematología | **remitir** a hematología |
| ingresar en planta · paritorio | **hospitalización** (o piso) · **sala de partos** |
| gasometría | **gases** (arteriales, venosos o sanguíneos) |
| ictus | **ACV** |
| pauta · pautar · pautado | **esquema**, **formular**, **indicado**; «sin pauta descendente» → «sin **reducción gradual**» |
| comprimido | **tableta** |
| mascarilla (reservorio) | **máscara** (con reservorio) |
| médico sénior | **especialista** |
| analíticas · bioquímica (el examen) | **laboratorios** o paraclínicos; «química sanguínea» |
| iones | **electrolitos** |
| hidratos de carbono | **carbohidratos** |
| deprisa | **rápido** («baja **demasiado rápido**») |

`python3 tools/norma.py --vocabulario <algoritmo>` lista lo que se cuela y
`--corregir` aplica los cambios seguros (sin tocar citas, ids ni el formato
del archivo); lo que depende de la frase («suero», «pauta») se corrige a mano.

### Las piezas de un nodo y qué dice cada una

| pieza | qué dice | ejemplo (potasio <3,5 en la cetoacidosis) |
|---|---|---|
| respuesta del nodo anterior (pill) | **sólo el dato** que lleva aquí | «Menor de 3,5 mEq/L» |
| `titulo` | **la acción** del paso (la app lo pinta en el color de la rama: ver «Color por rama» en §1) | «Reponer potasio y retrasar la insulina» |
| `contexto` (opcional) | **el porqué que no es obvio**, 1-2 frases completas | «En la cetoacidosis el potasio total del cuerpo está bajo, aunque en sangre parezca normal o alto. La insulina lo mete en las células y puede hundirlo en pocas horas.» |
| `texto` | **el cómo**: viñetas completas pero breves, con las cifras en negrita | «- No empezar la insulina hasta que el potasio supere **3,5 mEq/L**.» |
| `pie_nodo` | **pregunta clínica completa** que dice qué mirar y para qué | «¿Cuánto potasio tiene en sangre antes de empezar la insulina?» |

En la tarjeta, el tipo de paso y el `titulo` van en una franja del color del
nodo; el `contexto`, el texto, las alertas, la lista y las imágenes, en la
zona blanca; la calculadora, la tabla, la dosis, la perla y los enlaces a
otros algoritmos o calculadoras, en una bandeja gris, y al final de ella, bajo
«Ver también en este algoritmo», los saltos laterales a otros pasos (enlaces internos que no son
la salida del camino); y el `pie_nodo`, solo con los botones, en una franja
final del color del nodo. Por eso
el título se lee solo, como la cabecera del paso, y la pregunta como lo que
decide el siguiente. Un salto lateral es una salida condicional («Fósforo
bajo: fosfato»): su texto dice la condición y adónde lleva, corto.

**Un salto lateral lleva a un paso que vive en un flujo.** Al tocarlo, la app
abre las ramas desde la raíz hasta ese paso y lleva la cámara allí; la
tarjeta en la que se estaba no cambia y se sigue desde ella sin deshacer
nada. Por eso su destino tiene que ser un paso **al que llega alguna rama**.
Un paso al que sólo se llega por enlaces (la tabla de antibióticos que
comparten varias cadenas, el mantenimiento común) no tiene sitio en el mapa:
la app lo cuelga de la primera tarjeta que enlaza a él y el usuario lo ve
aparecer donde no lo esperaba. Antes de enlazarlo se le da un sitio: una
opción que lleve a él donde cae en el orden clínico (si lo comparten varias
cadenas, un paso común que pregunta «¿Qué trastorno estás tratando?» y
devuelve a cada una a la suya, §1). La única excepción es la **salida** de un
paso sin ramas («Ir al mantenimiento»): ese enlace es el camino y sí cuelga
su destino. `tools/norma.py --chequeo` denuncia los saltos laterales a pasos
sin flujo.

**Un paso al que se llega desde lejos se explica solo.** Si a un paso se
salta desde varias secciones o cadenas (un salto lateral, un paso común como
el de los antibióticos), el usuario puede llegar sin haber leído lo que hay
antes en su flujo. Su `contexto`, su `texto`, su tabla y sus dosis se
escriben generales y explicativos: no dan por sabidos los grados, escalas o
categorías que se definen en otro paso. La primera vez que los nombran dicen
**qué significan y de qué entidad** son, en lenguaje llano y con la
categoría entre paréntesis: «infección **grave** (grado III de Tokio, con
disfunción de algún órgano)», no «grado III» a secas. En la tabla y en las
dosis, la clave es la palabra llana («Leve o moderada (grados I-II)»,
«Grave (grado III)»). Ejemplo: «Elegir el antibiótico empírico» del biliar.

Ninguna pieza repite a otra: la pill no adelanta la acción del título, el
título no repite la pill y el texto no vuelve a decir el título.

### Texto (`texto`)

- **Mixto**: el `contexto` sitúa el paso y el `texto` da las indicaciones en
  viñetas completas pero breves. Cada viñeta es una frase con sentido propio
  («Reponer cloruro potásico IV a **10-20 mmol/h**; si hace falta más rápido,
  por vía central»), no una lista de palabras («Cloruro potásico 10-20 mmol/h;
  más rápido, central»).
- **Verbos en infinitivo**, como en las guías: «Reponer», «No empezar»,
  «Medir». Ni «repón» ni «reponga».
- **Que no se sature de texto.** Lo que se ve sin desplegar nada (contexto,
  texto y alertas) ronda las **60-70 palabras por nodo**, y **90 como
  mucho** salvo un paso de dosis complejo. Si un nodo se pasa:
  - quitar el `contexto` si no es imprescindible (queda en **un tercio** de
    los nodos más o menos, y con **25 palabras** como mucho);
  - llevar la conducta opcional o el matiz a la **perla**, que va plegada
    («si no la usaba, se puede añadir basal SC…»);
  - pasar a `tabla` los criterios por grados o por entidad, y a `checklist`
    las listas que se marcan;
  - no repetir lo que ya dice otro paso (se enlaza);
  - partir el nodo si mezcla dos decisiones.
  Las viñetas siguen siendo frases completas, pero cortas: un paso, una
  viñeta. `tools/norma.py` lista los nodos con más de **90 palabras
  visibles** y los `contexto` de más de **25** (`METAS`), y las preguntas
  que se quedan con una sola respuesta.
- **Negritas** en dosis, umbrales, tiempos y metas, y también en **las
  palabras clave** de cada viñeta: la condición que decide («**hipovolemia
  grave**», «**compromiso cardiaco**»), el fármaco o el suero («**lactato de
  Ringer**»), el hallazgo o la población («**anciano**», «**embarazo**»).
  Palabras o expresiones cortas, no frases enteras: **dos o tres por
  viñeta** (las cifras y el rótulo no cuentan), para que la vista salte de
  una a otra. Y **en todas las piezas de texto**, no sólo en el `texto`: la
  perla, el contexto, las alertas, los datos extra (bombilla), el `info` de
  las imágenes, las notas de las discrepancias y de las dosis llevan sus
  palabras clave en negrita. En una enumeración, una sola negrita para el grupo («**glucosa, las
  cetonas y el potasio**»), no una por elemento. La app pinta **las cifras en
  el color del nodo** y **las palabras clave en negrita del color del texto**:
  si todo lo resaltado llevara color, el ojo no sabría adónde ir.
  `tools/norma.py` avisa de las frases con más de tres y de las piezas sin
  ninguna.
- **Criterios y listas, siempre en viñetas** (decidido con el dueño en noviembre de 2026). Dos o más criterios, signos, causas u opciones no se encadenan en una frase con comas o «o»: van uno por línea, en cualquier sitio del algoritmo (el `texto`, las celdas de una `tabla`, una perla). Es más fácil de leer y de marcar con el paciente delante. En una celda, cada viñeta es `- …` separada por `\n`; si un criterio es «uno de» o «2 o más de», la primera línea lo dice («**2 o más** de:») y debajo van las viñetas.
- **Subviñetas.** Una viñeta que junta varios pasos (simultáneos o
  seguidos), o una condición con datos que dependen de ella, se parte en
  subviñetas con dos espacios delante. Pasos en orden → numeradas (`  1.`,
  `  2.`); datos en paralelo o un matiz de la viñeta de arriba → con punto
  (`  - `). La viñeta que abre una sublista puede terminar en «:» y la app la
  pinta entera como rótulo. Dos niveles como mucho. Ejemplo:

  ```
  - Si hay **hipovolemia grave** → **solución salina 0,9 %** o cristaloide a **1 L/h**.
    - Si además hay **compromiso cardiaco**, monitorizar y valorar vasopresores.
  - Si no hay **compromiso renal ni cardiaco**:
    1. Poner **500-1.000 mL/h** las primeras **2-4 h**.
    2. Después, reponer el **50 %** del déficit en **8-12 h** y el resto en **24-48 h**.
  ```

  Se usan mucho: toda viñeta con «; después…», «y además…» o dos acciones
  seguidas es candidata.
- **Rótulo de viñeta** («- CAD y mixta: …»): la app lo pinta en el color del
  nodo. Fuera de los paréntesis, hasta 8 palabras y sin comas ni puntos; lo que
  va entre paréntesis no cuenta, así que caben las condiciones: «- EHH sin
  cetonemia (β-hidroxibutirato **<3,0**, pH **≥7,3**, bicarbonato **≥18**):
  insulina a **0,05 U/kg/h**». Se usa para enumerar categorías, no en cada
  viñeta.
- **«→» para condición → acción** al principio de una viñeta («Si hay
  **hipovolemia grave** → solución salina 0,9 % a **1 L/h**»): se lee de un
  vistazo qué hacer en cada caso. No se encadenan flechas ni se usan como
  abreviatura de un verbo en medio de la frase.
- Lenguaje claro sin perder precisión: se explica el término difícil, no se
  sustituye por uno vago. Nada de «es importante destacar», «cabe mencionar»,
  «piedra angular» (lista en `galgo/estilo.py` de `galgo-empirica`).

### Contexto (`contexto`)

- 1-2 frases completas (como mucho 2 párrafos cortos): qué situación clínica
  es y **por qué** se hace este paso. Sin viñetas ni dosis (las indicaciones
  van en `texto`). La app lo pinta entre el título y el texto, en un cuadro
  teñido con el color del nodo, como el cuadro de definiciones de la portada.
- Puede llevar `formulas` o `burbujas` igual que el `texto` (la frase de
  `en_texto` se busca en los dos).
- Lleva su cita como todo lo clínico: lo que afirma sale de la guía y está en
  las `referencias` del nodo.
- **Sólo donde hace falta, no en todos los nodos.** Va cuando explica algo
  que el título y el texto no dicen y que ayuda a entender la conducta: el
  mecanismo («la insulina mete el potasio en las células»), la lógica de la
  decisión («la glucosa baja antes que las cetonas, por eso se añade
  dextrosa»), por qué importa el paso («su mortalidad es mayor que la de
  cualquiera de las dos por separado»). **No va** si repite el título («Con
  un iSGLT2 la CAD puede aparecer con la glucosa casi normal» bajo «Sospechar
  CAD aunque la glucosa sea casi normal»), si resume el texto o la tabla que
  vienen debajo, si dice lo obvio («Antes de confirmar qué crisis es, se
  asegura la vía aérea…» en el ABCDE) o si repite una perla, una alerta o el
  contexto de un paso vecino. Ante la duda, sin contexto: la tarjeta se lee
  mejor corta. Nunca en las portadas de sección (`estilo: "rama"`).
- **Negritas en las palabras clave**, como en el texto: lo que el lector tiene
  que captar de un vistazo («En la cetoacidosis el **potasio total del cuerpo
  está bajo**, aunque en sangre parezca normal o alto»), dos o tres por
  frase. No en la frase de un `en_texto`, que tiene que quedar
  entera fuera de la negrita.

### Preguntas y opciones

- `pie_nodo`: pregunta clínica completa, con «¿» y «?», que diga qué mirar y
  para qué: «¿Cuánto potasio tiene en sangre antes de empezar la insulina?»,
  «¿Cumple los criterios de resolución de su crisis?».
- Cada opción (pill) dice **sólo el dato o la condición** que lleva a esa rama,
  con su umbral y unidades: «Menor de 3,5 mEq/L», «Entre 3,5 y 5,0 mEq/L».
  La acción va en el título del nodo al que lleva. Cada opción se entiende
  sola (en el modo lectura las hermanas se leen de una en una).
- **Todas las respuestas, sin huecos ni solapes** (§1): una pregunta de Sí
  lleva su No; las opciones con cifras cubren todo el rango y no comparten
  límite («1,0 mmol/L o menos» · «Más de 1,0 y menos de 3,0» · «3,0 mmol/L o
  más»). Si la respuesta negativa es «todavía no», se escribe «Aún no» y
  vuelve al paso que se repite.
- **Opciones de entidad** (¿Cuál es el trastorno…?, ¿Qué crisis estás
  tratando?): el nombre corto como rótulo («CAD o mixta»), su `color` fijo
  en todo el algoritmo y, en la `descripcion` de la opción, los criterios
  que la identifican en una línea («Glucosa ≥600 mg/dL y osmolalidad >300,
  sin acidosis»). En «¿Qué crisis estás tratando?», la `descripcion` dice
  adónde vuelve («Seguir la vigilancia de las cetonas»).
- Una opción que evita repetir un paso ya hecho se nombra por el hecho
  («Ya lleva dextrosa»).
- **Nodo-enlace: la respuesta en el rótulo, el destino en la píldora.**
  Cuando una rama lleva a un paso que ya está dibujado, la app la enseña como
  un nodo-enlace y la lee como cualquier rama: la opción (su `texto` y su
  `descripcion`) va en el **rótulo sobre la línea** («Aún no, o intermedio o
  alto sin resolver»), y la píldora dice **adónde lleva**, con el `titulo`
  del paso de destino («Estimar el riesgo de coledocolitiasis») y «Nodo en
  este algoritmo». Por eso el `titulo` del destino tiene que entenderse solo
  como destino, y la opción no repite adónde va.
- **Contexto del nodo-enlace** (`contexto` en la opción). Si a esa altura del
  camino no se entiende qué toca hacer al llegar, o qué va primero, la opción
  lleva `contexto`: **una o dos viñetas cortas** (unas 30 palabras en total)
  que la píldora enseña debajo, en el recuadro de los contextos. Va **sólo
  donde hace falta**: una vuelta atrás o un «Aún no» que se entienden solos
  no lo llevan, y no repite la `descripcion` ni el título del destino. Lo que
  dice sale de la guía, con su cita en las `referencias` del paso de origen.
  En una rama que se dibuja como tarjeta no se ve.
  - **Se escribe en lenguaje natural**, no en infinitivo como el `texto`, y
    con la fuerza que da la guía: «Se recomienda…» o «Se debe…» cuando la guía
    recomienda (*we recommend*), «Se sugiere…» cuando sugiere (*we suggest*),
    «Suele…» para lo habitual.
  - Sin «:» al final de la primera frase de una viñeta: la app la pintaría
    como rótulo de color. Mejor una coma («…, porque de él depende…»).

  Ejemplo (colecistectomía temprana → «Aún no, o intermedio o alto sin
  resolver» → Estimar el riesgo de coledocolitiasis):

  ```json
  "contexto": "- Se sugiere estimar antes el **riesgo de coledocolitiasis**, porque de él depende el **primer procedimiento**.\n- Si el riesgo es **alto**, se recomienda buscar y extraer el **cálculo** antes o durante la cirugía (CPRE, colangiografía o ecografía intraoperatoria), según la **experiencia local**."
  ```

### Perlas y alertas

- `nota_adicional` (perla): explicada, con el porqué, en 1-2 frases completas:
  qué pasa, por qué y qué hacer, con **negritas en las palabras clave** (dos o
  tres por frase; las cifras salen en el naranja de la perla). «Al poner mucha solución salina 0,9 %
  aparece una **acidosis hiperclorémica**: el **bicarbonato sigue bajo**
  aunque las cetonas ya se hayan ido. Por eso la resolución se juzga por las
  **cetonas en sangre**, no por el bicarbonato.»
- `alertas`: el título nombra el peligro y el texto dice qué pasa y cómo
  evitarlo, con **negritas** en el riesgo y en lo que hay que hacer («puede
  causar **arritmias mortales**… **Reponer primero**»). Título «Insulina antes de los líquidos en el EHH»; texto «Poner
  insulina antes de reponer el volumen mete agua en las células y puede causar
  un colapso cardiovascular. Empezar con los líquidos IV y dar la insulina
  cuando la glucosa deje de bajar sólo con ellos.»

### Siglas

- Se escriben solas («CAD», «HBPM»), sin desarrollarlas en el texto: la app
  las subraya con puntos y enseña su significado al tocarlas, desde el
  glosario común **`data/glosario.json`**.
- Toda sigla que se use en un algoritmo tiene que estar en el glosario; una
  nueva se añade en el mismo cambio (`python3 tools/glosario.py --faltan
  <algoritmo>` las lista).

### Fórmulas y datos extra

- Una fórmula **nunca** se escribe en notación plana en el texto: se nombra
  («Calcular la osmolalidad efectiva») y se declara en `formulas` con su `tex`
  (`2\,[\mathrm{Na^+}] + \dfrac{\text{glucosa}}{18}`), sus `variables` con
  unidades y la cita. La calculadora, si existe, sigue en `calculadora`: la
  fórmula enseña de dónde sale el número; la calculadora lo hace.
- `burbujas` (frase subrayada con una bombilla pequeña): para el **porqué** que un
  residente curioso preguntaría y el texto no puede contestar sin alargarse.
  Título como pregunta o como dato («¿Por qué la urea no cuenta?»), 1-3
  frases, con fuente, y con **negritas** en las palabras clave del
  mecanismo, que la app pinta en el color del nodo («La urea **atraviesa
  libremente las membranas**…»). Si el dato cambia la conducta, no va en un
  dato extra: va en el `texto`, la perla o la alerta.
- **Uso inteligente de las bombillas (noviembre de 2026).** Cuando una
  viñeta **resume demasiado** algo que tiene contenido propio —una dieta
  («dieta DASH»), una meta («peso normal», «actividad física regular»), un
  esquema o una escala que sólo se nombra—, la bombilla explica **en qué
  consiste**, con las cifras de la guía y su cita: «¿En qué consiste la dieta
  DASH?», «¿Cuánto peso perder?», «¿Cuánto ejercicio?». La viñeta sigue
  corta y quien quiere el detalle lo abre. Ejemplo: `diag_paso_2_normal` de
  `hipertension_arterial.json` (tres bombillas en las subviñetas del estilo
  de vida). **Sin exagerar**: no en cada viñeta ni para repetir lo que ya
  dice una tabla del mismo nodo; sólo donde la viñeta queda corta y la guía
  da el detalle. Un nodo así puede llevar 2-3 bombillas; en el resto, 0-1.
  El `en_texto` es la frase que nombra lo que se explica («dieta DASH»,
  «actividad física»), fuera de las negritas: la app la subraya.

### Texto del visor de imágenes (`info`)

- Frases completas: qué señala cada flecha o recuadro (con su color), qué
  significa y por qué importa para la conducta. «Flechas azules: ondas U, una
  onda pequeña después de la T. Flecha verde: descenso del ST. Son signos de
  potasio bajo; con menos de 3,5 mmol/L se repone a 10-20 mmol/h y se retrasa
  la insulina.»

## 5. Sin repetir

- La pill dice el dato, el título la acción, el contexto el porqué y el texto el cómo: ninguno repite a otro (§4).
- Si una imagen ya muestra una tabla, una lista de criterios o una secuencia, **se queda la imagen** y no se repite como `tabla` o `checklist` en el mismo nodo.
- La misma imagen no se pone en dos nodos seguidos de la misma vía. Sí puede ir en el paso equivalente de otra cadena (el ECG del potasio bajo en la CAD y en el EHH), con el `en_texto` y el `info` de ese paso, y la figura dice lo mismo que el nodo (cifras, umbrales, tiempos).
- Lo que dice el texto no se repite en la perla ni en la alerta.

## 6. Alcance

- Se trabaja **sólo sobre el algoritmo indicado**. No se crean algoritmos JSON nuevos; un algoritmo relacionado que no existe se deja como `TODO_LINK_` y se lista en el PR. Las calculadoras nuevas sí se pueden crear si la guía usa la escala.
- La marca es **Empirica** (Praxis es el nombre antiguo) en textos, imágenes y documentación.

## 7. De dónde sale cada cosa

- **Contenido clínico**: de la guía, con `referencias[].texto` = cita literal
  de 12 a 30 palabras y `paginas`. Nunca de memoria.
- **Recortes de evidencia (`imagen_evidencia`) sólo de guías que no son de
  pago** (decidido con el dueño en noviembre de 2026). Una guía es **de pago**
  si su texto completo pide suscripción, membresía o compra: la ACOG (sólo
  socios), las revistas de Elsevier, Wiley, Wolters Kluwer (LWW), Thieme o
  Springer sin acceso abierto, aunque se haya leído con un acceso
  institucional. De ella el algoritmo da **la cita textual** (`texto`,
  `paginas`, `fuente`, `anio`, `url`, `cita`) y **ningún recorte**: ni
  `imagen_evidencia` ni `TODO_EVIDENCIA` (a `galgo` una referencia sin la
  llave le parece una nota, no un pendiente), y no se pasa `galgo resolver
  --pdf` sobre su PDF. Tampoco van sus flujogramas como imagen fija en las
  fuentes. Se tratan igual las de **licencia no comercial** (CC BY-NC,
  CC BY-NC-ND, CC BY-NC-SA: la OMS, la OPS, la Revista Colombiana de
  Obstetricia y Ginecología): son gratis de leer, pero no dejan reproducir en
  una app de pago. Y las que sólo licencian el uso comercial en su país (NICE
  lo permite en el Reino Unido; fuera, pide licencia). Sí llevan recorte las que permiten el uso comercial:
  acceso abierto CC BY o CC BY-SA (WSES, BMC), dominio público (CDC) y las
  del Gobierno de Colombia (MinSalud, INS). Ante la duda, se mira la primera
  página del PDF: «© … Published by Elsevier», «All rights reserved» sin
  licencia CC, o una licencia con «NC» → sin recorte.
  Los que ya había de esas guías van **ocultos** como
  `imagen_evidencia_oculta` (diciembre de 2026): se dejan así, y antes del PR
  `python3 tools/recortes.py` sale sin error.
- **«Abrir fuente»: el PDF original, en la página exacta** (decidido con el
  dueño en noviembre de 2026). La app abre la `url` de cada referencia tal
  cual en el navegador, así que:
  - La `url` es, **siempre que se pueda, el PDF original de la guía**: el
    archivo oficial del ministerio, la sociedad o la revista, **el mismo
    PDF que se leyó** (si es otra edición o una reimpresión, las páginas no
    coinciden). No la página de aterrizaje, ni el DOI, ni el resumen de
    PubMed, ni una copia en un repositorio ajeno a la guía. Antes de
    ponerla se comprueba que la URL sirve el PDF (empieza por `%PDF`), no
    una página de bloqueo.
  - **Todo enlace a un PDF, sin excepción, termina en `#page=N`**, y N es
    la **página física** del archivo donde está la cita (la primera hoja
    del PDF es la 1), no la que lleva impresa: en la OMS el resumen va en
    romanos (la página 10 del PDF es la «viii»), las revistas numeran por
    volumen («1257», «e350») y las GPC de MinSalud tienen portadas sin
    número (la impresa 66 es la física 68). `paginas` se queda con el número
    impreso, como lo cita la guía. Si la cita empieza al pie de una página
    y sigue en la siguiente, N es la página donde empieza.
  - N no se calcula a ojo: `python3 tools/fuentes.py <algoritmo> --url
    <pdf> [--de <url vieja>] --aplicar` descarga el PDF, busca cada cita
    literal (`texto`) y le pone su `#page=N`; las que no encuentra las
    lista con una página sugerida para mirarla a mano. `--de` cambia a la
    vez las referencias que aún apuntan a la página de aterrizaje o al DOI
    de esa guía. `python3 tools/fuentes.py <algoritmo>` (y la lista «qué le
    falta» de `norma.py`) dice qué PDF quedan sin página.
  - **Excepciones a la primera regla, nunca a la segunda**: si la guía no
    tiene PDF libre (de pago, con captcha o con sesión, como el PDF de PMC),
    la `url` es el DOI o su página oficial, sin fragmento. Nunca un PDF
    pirata. Una referencia de la bibliografía general (sin `texto` ni
    `paginas`) abre el PDF en su portada, sin fragmento.
  - Vale igual para las `referencias` de las imágenes, fórmulas y burbujas,
    y para las de las calculadoras.
- **Imágenes**: ver la skill `imagenes-clinicas`. Primero imágenes reales
  con licencia que permite el uso comercial (figuras de la guía si son CC BY,
  como las de la WSES, y si no, fotos de internet: Commons, PMC CC BY),
  editadas y, cuando hay un recorrido que contar, animadas en GIF; después,
  ilustraciones propias (`tools/medios`), sólo de datos y de flujo: **nunca
  personas ni partes del cuerpo dibujadas** ni modelos 3D (si no hay foto
  real, el nodo va sin imagen). Las de © editorial no entran sin
  permiso. Crédito en `creditos.json`.
- **Calculadoras**: de su publicación original, con referencia. Ver la skill
  `crear-calculadora`.
