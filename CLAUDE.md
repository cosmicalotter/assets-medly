# assets-medly

Contenido de la app **Empirica** (antes Praxis; el repositorio de la app sigue llamándose `praxis`): algoritmos clínicos (`data/Adultos`,
`data/Pediatria`), calculadoras (`data/calculadoras`), imágenes de nodo
(`data/imagenes/algoritmo/<carpeta>`), recortes de evidencia
(`data/imagenes/evidencia/<carpeta>`) y el dataset de interacciones
(`data/interactio`).

**`main` es producción.** La app descarga de
`raw.githubusercontent.com/cosmicalotter/assets-medly/main/…` y el workflow de
`.github/` avisa a Firebase en cada push. Lo que entra en `main` lo ven los
usuarios. Se trabaja en una rama y se pasa a `main` solo con el trabajo
validado (`galgo validar` sin errores, `tools/norma.py`, revisores); el dueño
autorizó (octubre de 2026) que Claude haga ese paso a `main` él mismo.

## Índices: qué algoritmos y calculadoras enseña la app

Los menús de la app salen de Firebase Remote Config, y Remote Config sale de
**`indices/`**: `index_adultos.json`, `index_pediatria.json`,
`index_calculadoras.json` y `json_banners.json` (un archivo por parámetro).
En cada push a `main`, el workflow (`update_firebase_date.js`) los valida,
los publica y pone la fecha `ultima_actualizacion_app`; la app los recibe al
abrirse.

- Algoritmo o calculadora nueva → su entrada en `indices/` en el mismo commit
  (URL raw completa de `main`). Si el archivo no está en `main`, el workflow
  no publica nada.
- No se editan los índices en la consola de Firebase: si alguien lo hace, el
  workflow no pisa ese parámetro y falla; se copia el valor de Firebase al
  archivo y se vuelve a subir.
- **Cómo se ve cada algoritmo en la biblioteca:** `titulo` es el nombre,
  conciso («Patología biliar aguda», «ACV isquémico»); `descripcion` son las
  guías principales en que se basa, separadas por « · » («Tokio 2018 · WSES
  2020 · ASGE · ESGE»). Debajo, la app enseña las definiciones de la portada
  (el `texto` del nodo raíz) en tres líneas como mucho: por eso la portada
  empieza por las definiciones. Dentro de cada especialidad van en orden
  alfabético.
- Lo que se publica no es el archivo tal cual: el workflow quita los
  algoritmos ocultos y añade a cada entrada `definiciones` (la portada en una
  línea). `definiciones` no se escribe a mano en `indices/`.
- **`"oculto": true`** en el JSON de un algoritmo lo saca de la app por
  completo: no se publica en el índice (ni biblioteca, ni buscador, ni
  recientes, ni Nodo) y la app no lo abre aunque se llegue por un enlace o
  una nota. Su entrada se queda en `indices/` para volver a enseñarlo con sólo
  quitar la llave. **Desocultar lo decide el dueño**: se le pregunta antes,
  aunque el algoritmo ya esté terminado. Hoy (6 de diciembre de 2026) hay
  52 visibles. Adultos (37): patología biliar, crisis hiperglucémicas,
  atención del parto y distocias, cardiotocografía, anemia, lesión renal
  aguda, asma, ACV isquémico, ACV hemorrágico, cefalea, diabetes tipo 2,
  dengue, enfermedad renal crónica, EPOC, insuficiencia cardíaca,
  hemorragia digestiva alta, exposición rábica y rabia, fracturas abiertas
  (`fracturas_abiertas.json`), vacunación según
  el PAI 2026, hemorragia posparto, hemorragias de la primera mitad del
  embarazo, hipertensión arterial, infección de vías urinarias, infecciones de piel
  y tejidos blandos (`infecciones_piel_tejidos_blandos.json`), infecciones osteoarticulares
  (`infecciones_osteoarticulares.json`), neumonía adquirida
  en la comunidad, pancreatitis aguda, parto pretérmino, ruptura prematura de membranas,
  sepsis y choque séptico, síndrome coronario agudo, trastornos hipertensivos del embarazo
  (`trastornos_hipertensivos_embarazo.json`), abordaje inicial del paciente con trauma
  (`trauma_inicial.json`), tromboembolismo pulmonar, tuberculosis, VIH
  (`vih.json`, adolescentes y adultos, con gestantes) y violencia sexual
  (`violencia_sexual.json`,
  todas las edades).
  Pediatría (16): hipoglucemia, sepsis neonatal (`sepsisneonatal.json`), falla de medro (`falla_medro.json`), infección urinaria (`itupediatrica.json`), neuroinfección (`neuroinfeccion_pediatrica.json`), líquidos y electrolitos (`deshidratacion.json`),
  enfermedad diarreica aguda, infecciones
  respiratorias altas (`Amigdalitis_bacteriana_pediatricos.json`), asma,
  neumonía y bronquiolitis, epilepsia, desnutrición aguda, síndrome
  nefrótico y nefrítico, displasia del desarrollo de la cadera, vacunación
  según el PAI 2026 y violencia sexual (los dos, el mismo archivo que en
  Adultos). El resto espera la reforma a la
  norma nueva.
- `node update_firebase_date.js --validar` comprueba los índices sin tocar
  Firebase (y dice cuántos quedan visibles); `--mostrar` imprime lo que se
  publicaría. Sin argumentos publica (lo hace el workflow); con cualquier
  otro argumento se niega. `data/*/disponibles.json` es antiguo: la app no lo lee.

## La pregunta del día

`data/preguntas/`: el banco (`banco/<id>.json`), el `calendario.json` y sus
`imagenes/`. El contrato es `praxis/docs/preguntas_json.md`; lo comprueba
`tools/preguntas.py` en cada envío (`.github/workflows/preguntas.yml`). **No va
en `indices/`.** Lo pidió el dueño el 1 de enero de 2027:

- **Propias**: nunca copiadas ni parafraseadas de un banco, un curso o un
  examen; casos inventados; **nada clínico de memoria**: salen de un algoritmo
  publicado, con cada cita comprobada en su PDF (`--citas`), también la que
  explica por qué las otras opciones no van.
- **Un médico las revisa antes de programarlas.** Claude las deja en
  `borrador` con sus `dudas`; a `revisada` sólo pasan con el nombre de quien
  dio el visto bueno, y si algo clínico cambia vuelven a borrador. La hoja para
  revisarlas: `--hoja salida.html`. **No se lanza con menos de 30.**
- Fotos **reales**, sin retoque de IA (tampoco de sus autores), de dominio
  público, CC0 o CC BY (aquí **no** CC BY-SA), sin caras. La del enunciado, sin
  rótulos y sin que su texto dé la respuesta. Las de PMC se bajan de su canal
  libre (`pmc-oa-opendata.s3.amazonaws.com`); las del PDF suelen ser más
  grandes.
- Que no se adivine: las falsas no comparten algo que la correcta no tiene.
- **El formato lo pidió el dueño** (1 de enero de 2027, con ejemplos): un caso
  con buen contexto (quién es, qué le pasó, qué se encontró), interesante e
  importante para un médico interno; **todas con pista**; la explicación dice
  cuál era y por qué (`explicacion`), por qué no cada una de las otras tres
  (`porque`, sólo en las falsas) y termina en el **«Punto de aprendizaje
  clave»** (`aprendizaje`): lo que uno se lleva. Con su `categoria`.
- Internado; los domingos, una de residencia.
- **Con foto antes de responder** en casi todas (siete de cada diez, al menos);
  los **laboratorios, plegados** (`laboratorios`, aparte de `datos`), y una
  **pista** que dice dónde mirar sin dar la respuesta: la da la doctora de
  Empirica, quieta. El fondo de la pregunta es neutro, sin el color de la
  especialidad (sólo su franja).
- La foto muestra lo que dice el caso: se comprueba en el pie original de su
  artículo. Si es de otra enfermedad que se ve igual, va como `duda`.

## Repositorios hermanos

- `praxis` — la app. **El contrato del formato** es
  `praxis/docs/algoritmos_json.md` (+ `algoritmo.schema.json`): qué llaves
  existen y cómo se dibujan; el de las calculadoras,
  `praxis/docs/calculadoras_json.md`. Es la fuente de verdad; ante la duda, se lee ahí
  y, si hace falta, el parser en `lib/models/algoritmo.dart` y
  `lib/features/algoritmos/modelos/contenido_nodo.dart`.
- `galgo-empirica` — la herramienta `galgo` (validar, auditar, resolver
  recortes). Su copia del contrato en `contrato/` está atrasada respecto a la
  de praxis; el hook de inicio apunta `GALGO_ESQUEMA` a la de praxis.

## Comandos

```bash
galgo validar -a <algoritmo> --nivel error   # ¿se rompe algo? (esquema, grafo, imágenes)
galgo auditar --listar -a <algoritmo>        # ¿está completo lo que hay? nota 0-100
python3 tools/norma.py [<algoritmo>]         # ¿usa todo lo que la app dibuja? nota 0-100
python3 tools/norma.py --chequeo <algoritmo> # lo que la app no denuncia y se rompe
python3 tools/norma.py --vocabulario [<alg>] # español de España que se cuela (--corregir)
python3 tools/calculadoras.py [<escala>]     # calculadoras: errores y nota 0-100
python3 tools/preguntas.py [<número>]        # la pregunta del día: errores, avisos y calendario
python3 tools/medios/editar_foto.py [<escala>] # las imágenes de las calculadoras: láminas, créditos y JSON
python3 tools/fuentes.py [<alg>]             # «Abrir fuente»: PDF sin #page, fuentes que no son PDF
python3 tools/fuentes.py <alg> --url <pdf> --aplicar  # ancla cada cita en su página física
python3 tools/recortes.py [--aplicar]        # recortes que no se pueden enseñar: los señala y los oculta
node tools/medios/capturar.js …              # HTML → PNG o cuadros de GIF
python3 tools/medios/armar_gif.py …          # cuadros → GIF
```

`galgo publicar` y `galgo indice` no se usan desde Claude: publican en
Firebase directamente, saltándose `indices/`.

## Reglas que no se saltan

1. **Nada clínico sin fuente.** Cada dosis, umbral, criterio o conducta sale
   de la guía, con `referencias[].texto` (cita literal, 12-30 palabras) y
   `paginas`. Nunca de memoria. Si no hay guía a mano, no se añade contenido
   clínico.
2. **Calculadoras y enlaces a otros algoritmos por URL raw completa.** Con
   nombre suelto la app busca dentro del paquete y no lo encuentra (el botón
   no abre). `tools/norma.py --hook` lo vigila tras cada edición.
3. **Los ids de nodo existentes no se renombran ni se borran**: las notas de
   los usuarios se guardan por id.
4. **Imágenes sólo propias, de la guía, o con licencia que permita uso
   comercial**, con su `creditos.json`. Ver la skill `imagenes-clinicas`.
   Primero **fotos reales libres** (Commons, PMC CC BY) editadas en español
   (`tools/medios/commons_buscar.py` las busca y descarga). Lo propio:
   gráficos de datos y de flujo y **animaciones de fisiología** en esquema
   plano (flujos, cavidades, curvas); **nunca personas dibujadas** ni modelos
   3D.
5. **Los PDF de las guías no entran en este repositorio** (copyright). Se
   leen desde `guias-praxis` o desde el scratchpad.
6. **De una guía de pago, cita textual y sin recorte.** Si el texto completo
   pide suscripción, membresía o compra (ACOG, revistas de Elsevier, Wiley,
   Wolters Kluwer, Thieme o Springer sin acceso abierto), sus `referencias`
   llevan la cita literal (`texto`, `paginas`, `fuente`, `url`) pero **ni
   `imagen_evidencia` ni `TODO_EVIDENCIA`**: el recorte reproduce la página
   en una app de pago. Igual con las de licencia **no comercial** (CC BY-NC,
   como la OMS, la OPS o la Revista Colombiana de Obstetricia) y con NICE, que
   sólo licencia el uso comercial en el Reino Unido. Sí llevan
   recorte las CC BY o CC BY-SA, el dominio público (CDC) y las del Gobierno
   de Colombia (MinSalud). Detalle en `NORMA.md` §7. **Los que había de
   antes están ocultos, no borrados** (lo decidió el dueño el 23 de diciembre
   de 2026): la llave se llama `imagen_evidencia_oculta`, que nada lee, y la
   imagen sigue en su carpeta. No se vuelven a enseñar sin permiso escrito de
   la guía; `tools/recortes.py` los cuenta, los oculta y los devuelve.
7. Un marcador `TODO_EVIDENCIA:` / `TODO_IMG:` / `TODO_CALC_` / `TODO_LINK_`
   es trabajo pendiente, no un error: la app lo oculta. Se resuelve o se deja
   y se lista en el PR; nunca se rellena con algo inventado.
8. **«Abrir fuente» abre el PDF original en la página de la cita.** La `url`
   de cada referencia es, siempre que exista, el **PDF oficial de la guía**
   (el del ministerio, la sociedad o la revista, el mismo que se leyó), no la
   página de aterrizaje ni el DOI. Y **todo enlace a un PDF, sin excepción,
   termina en `#page=N`**, con N la **página física** del archivo donde está
   la cita (la 1 es la primera hoja), no el número impreso: romanos de la
   OMS, «e350» de las revistas, portadas sin numerar. N no se copia de
   `paginas`: `python3 tools/fuentes.py <alg> --url <pdf> --aplicar` busca
   cada cita en ese PDF y la ancla. Sólo si no hay PDF libre (guía de pago,
   captcha, sesión) va el DOI o la página oficial. Detalle en `NORMA.md` §7.

## Cómo se trabaja

- **Las guías que no se pueden descargar se piden al empezar.** Antes del
  plan, Claude comprueba que puede leer cada guía principal del tema (las
  más recientes, internacionales y colombianas). Si alguna no se puede
  descargar (de pago, con bloqueo anti-bots o Cloudflare, sin copia libre en
  PMC o Europe PMC), **se la pide al usuario de entrada**, en la primera
  pregunta y antes de diseñar nada: que la adjunte al chat o la suba a
  `guias-praxis/<carpeta>/`, diciéndole cuál es y qué aportaría. Con la guía
  en mano, el algoritmo se construye a partir de ella, con todo lo que trae
  (definiciones, metas, dosis, tablas, discrepancias). No se sustituye por
  fuentes secundarias sin que el usuario lo decida, ni se intenta saltar el
  bloqueo. Lo mismo con la publicación original de una calculadora (o el
  suplemento con sus coeficientes). **Si el dueño aporta una guía en el chat**
  (y no en el repositorio), Claude la sube él mismo a
  `guias-praxis/<carpeta_evidencia>/` al terminar el trabajo: con nombre
  descriptivo en ASCII (autor, año, sociedad y tema), en un commit propio y
  con su push, para que las sesiones siguientes la encuentren ahí.
- **La portada define.** En el nodo raíz, `titulo` es el nombre del tema y
  `texto` es la lista de definiciones explícitas y técnicas que da la guía de
  cada entidad del algoritmo (`- **Colangitis aguda:** …`): dos a cinco
  viñetas, completas pero breves, sin conducta, cada una con su cita literal
  en las `referencias` de `nodo_raiz`. Cada definición incluye, resumido, lo
  técnico que da la guía: los criterios simples (que el algoritmo desarrolla
  después), los límites de tiempo (cuándo es agudo o crónico, los minutos que
  definen un estado) y demás datos que delimitan la entidad.
- **La entradilla presenta.** `descripcion` es un párrafo natural y general
  («En este algoritmo se abordan…»): qué problema cubre, en qué contexto y qué
  partes recorre (diagnóstico, gravedad, tratamiento…), y a quién no cubre.
  Complementa las definiciones y no las repite: ni define ni enumera las
  entidades con sus criterios. **Breve: una o dos frases, unas 25-35
  palabras** (ejemplo en `NORMA.md` §1). Detalle en `NORMA.md` §1.

- Sólo sobre el algoritmo que se pide. **Primero se reforman los que ya
  existen**: si el tema pedido ya tiene algoritmo (aunque esté oculto o con
  otro nombre), se mejora ese, sin crear otro. **Si el dueño pide uno que no
  existe, se crea**, con la misma norma, su entrada en `indices/` y
  `"oculto": true` hasta que él decida mostrarlo.
- La marca es **Empirica** (Praxis es el nombre antiguo).

- Mejorar un algoritmo existente: skill **`mejorar-algoritmo`**. Su
  `NORMA.md` es la definición de terminado (Norma Empirica v2).
- Escalas nuevas, mejorar las que hay o conectarlas: skill
  **`crear-calculadora`**. Su `NORMA.md` es la definición de terminado de una
  calculadora (modelos tabla / fórmula / reglas); el formato está en
  `praxis/docs/calculadoras_json.md`. Desde el 27 de diciembre de 2026 (lo
  pidió el dueño) **toda calculadora lleva**: la **conducta completa** en
  cada resultado, que **sugiere según la guía y nunca ordena** («La ESGE
  recomienda…», «Se sugiere…»; NORMA §7), con sus `fuentes`; y en «Cómo
  funciona», la **fórmula en LaTeX** (`formulas`), la **validación
  estadística** con cifras y cita (`validacion`) y las `tablas` que aporten
  (NORMA §2b). **Y toda calculadora muy visual lleva imágenes reales y libres**
  (ese mismo día): fotos o imágenes diagnósticas que ya existen, de su propia
  bibliografía si la licencia lo permite, editadas y rotuladas en español, con
  su crédito en la burbuja de la (i). **Nunca una imagen creada por Claude ni
  una que repita los criterios**; sólo dominio público, CC0, CC BY o CC BY-SA
  comprobadas en la ficha, porque la app es comercial y con suscripción. Las
  arma `tools/medios/editar_foto.py` (NORMA §9). «Algoritmos donde se usa» lo calculan el workflow y la web; no
  se escribe a mano.
- Imágenes, galerías y GIF: skill **`imagenes-clinicas`**. **El modelo de
  imágenes es `data/Adultos/sindromecoronario.json` (noviembre de 2026): todo
  algoritmo que se crea o se reforma lleva imágenes como las suyas, en
  cantidad y en diseño.**
  - **Cantidad:** unos **4 de cada 10 nodos clínicos con imagen**. SCA tiene
    16 de 42 (38 %) con 19 imágenes; `pancreatitisad.json`, 23 de 53 (43 %).
    El mínimo que mide `norma.py` es el **38 %**. Galerías de dos donde se
    compara o se ve un antes y un después.
  - **Diseño:**
    - la mayoría, **fotos o imágenes diagnósticas reales libres** rotuladas
      en español con **señaladores de varios colores** (amarillo, cian, rosa)
      y una **caja de leyenda por color**;
    - **fotos de la escena** del procedimiento (la sala, el equipo, el
      dispositivo);
    - **esquemas de decisión** con una tarjeta de color por categoría y sus
      criterios;
    - **al menos dos GIF**: uno sobre una imagen real y otro **de flujo**,
      una línea de tiempo cuyo marcador avanza mientras se encienden los
      pasos (`sindromecoronario/farmacoinvasiva.html`).
    - **animaciones propias de fisiología** siempre que el tema tenga algo
      que se entienda en movimiento (flujos entre cavidades, el trombo que
      viaja, curvas): son uno de los fuertes de Empirica.
  - La imagen **llena el lienzo**, sin huecos en blanco.

  Toda imagen lleva título, pie (`descripcion`) e
  **`info`**: el texto del visor a pantalla completa, con cada flecha teñida
  con su color exacto (`{#hex:…}`). Si el `info` da cifras, criterios o
  conducta, la imagen lleva sus propias `referencias` (sólo las que respaldan
  ese texto), que el visor abre con el botón del libro.
- Revisión antes del PR: subagentes **`revisor-clinico`** (cifra por cifra
  contra la guía) y **`revisor-legibilidad`** (claridad y uso de la app).
- **ABCDE sólo en las urgencias** en que el paciente puede llegar
  inestable (nunca en VIH ni en algoritmos crónicos o de consulta), y
  **propio de cada patología**: cada letra con lo que esa enfermedad cambia,
  sin copiar el de otro algoritmo (`NORMA.md` §2).
- **El modelo es `data/Adultos/crisishiperglicemica.json`** (noviembre de
  2026): todo algoritmo que se crea o se reforma tiene que parecerse a él en
  estructura, piezas y estilo. Su mapa está en `NORMA.md` §1. **El segundo
  modelo es `data/Adultos/patologia_biliar.json`**: un paso común (el
  antibiótico) dentro del flujo, saltos laterales a pasos con rama, un paso
  al que se llega desde lejos escrito para entenderse solo y nodos-enlace con
  `contexto` (`NORMA.md` §1). **El tercer modelo es
  `data/Adultos/sepsis.json`** (noviembre de 2026), el de las urgencias
  completas: un ABCDE cuya pregunta reparte por el dato, plazos según el
  grado de sospecha, una escalera de tratamiento con su bucle de vigilancia
  (pregunta de dos datos que devuelve al peldaño que toca), un paso que
  sirve a dos entradas, saltos laterales desde el bucle a las medidas de
  todo el ingreso y la guía internacional como eje con los esquemas
  colombianos y los de otros algoritmos de la app (`NORMA.md` §1).
- **Texto de los enlaces:** a otro algoritmo, sólo el nombre («Sepsis y
  choque séptico»; la app antepone «Algoritmo»); a una calculadora, la acción
  («Calcular el índice de Charlson»), que se ve igual que la calculadora
  principal (`NORMA.md` §3).
- **Ramas (`NORMA.md` §1):** cada sección es un algoritmo de verdad, no una
  lista. **Dividir se hace sólo cuando la patología lo amerita** y la
  pregunta que divide tiene lógica en ese punto del recorrido, en cualquier
  sección; no es una regla que se aplique a todo tratamiento. Si la guía
  trata distinto a cada entidad durante varios pasos, el tratamiento empieza
  con una pregunta como «¿Cuál es el trastorno que vas a tratar?» y cada entidad sigue **su
  propia cadena**, con su `color` fijo y sus criterios en la `descripcion`
  de la opción; las cadenas se juntan donde el tratamiento es común. **Las
  separaciones van en cualquier sección**, no sólo en el tratamiento: el
  diagnóstico, la gravedad o la hospitalización se parten igual donde la
  guía trata distinto a cada grupo (en el ACV isquémico, el diagnóstico por
  vaso y déficit, y la hospitalización por la reperfusión recibida). No hay
  un número fijo de cadenas: las que distinga la guía, repartidas para que
  el camino sea cómodo y cubra toda la enfermedad. Dentro
  de cada cadena, los pasos en el orden en que se hacen. Cada decisión es
  una pregunta con **todas sus respuestas** (ningún «Sí» sin su «No»;
  opciones sin huecos ni solapes, con los límites de la guía). La
  vigilancia es un paso con su pregunta de ritmo y las complicaciones una
  pregunta del bucle; «Aún no» vuelve al paso que se repite de su cadena,
  nunca al principio de la sección; un paso compartido pregunta «¿Qué
  crisis estás tratando?» y devuelve a cada una a la suya. Cada rama
  hermana sale en su propio color, que heredan sus pasos. Las calculadoras,
  con las mismas unidades que los algoritmos. **Un salto lateral («Ver
  también en este algoritmo») lleva a un paso al que llega alguna rama**: la
  app lo abre en su flujo, y un paso al que sólo se llega por enlaces no
  tiene sitio y aparece colgado donde no se espera (`norma.py --chequeo` lo
  denuncia). **Un paso al que se llega desde lejos** (saltos de varias
  secciones o cadenas, un paso común) se escribe general y explicativo: no
  da por sabidos grados ni escalas de otros pasos; los nombra en llano con
  la categoría entre paréntesis («infección **grave** (grado III de
  Tokio)», no «grado III» a secas). El nodo-enlace se lee como una rama: la respuesta en el rótulo de
  la línea y, en la píldora, el título del paso al que lleva. Si no se
  entiende solo, su opción lleva `contexto`: una o dos viñetas, sólo donde
  hace falta, en lenguaje natural con la fuerza de la guía («Se recomienda…»,
  «Se debe…», «Se sugiere…»), no en infinitivo (`NORMA.md` §4).
- Estilo de redacción (octubre de 2026): cada nodo se entiende solo, también
  para un estudiante. La pill dice el dato, el `titulo` la acción, el
  `contexto` (1-2 frases, **sólo en los nodos que lo necesitan**: un porqué
  que no es obvio, nunca para repetir el título o el texto) el porqué y el
  `texto` el cómo, en viñetas completas
  pero breves (que no se sature: unas **60-70 palabras visibles por nodo**,
  90 como mucho; lo opcional a la perla, los criterios a una tabla), con verbos en infinitivo y cifras en negrita. Preguntas clínicas
  completas; perlas y alertas con el porqué y qué hacer; siglas sin
  desarrollar, porque las explica el glosario (`data/glosario.json`). Frases
  sin elipsis («es mejor que…», no «mejor que…»); «infusión», no «perfusión»,
  para los fármacos; «solución salina 0,9 %» y «lactato de Ringer» (no
  «salino» ni «Ringer lactato»); secciones de una palabra («Diagnóstico»,
  «Tratamiento»); negritas también en las palabras clave de cada viñeta
  («**hipovolemia grave**»), del `contexto`, de la perla y de los datos extra,
  **dos o tres por frase** y alguna en cada pieza de texto (perla, alerta,
  dato extra, `info`, discrepancias, dosis); la app pinta en color sólo las
  cifras y las palabras clave, en negrita del color del texto; **español de Colombia**
  (acetaminofén, cloruro de potasio, líquidos IV, remitir, hospitalización,
  gases…; tabla en `NORMA.md` §4 y `tools/norma.py --vocabulario`);
  textos de enlace cortos (caben en media tarjeta) y, en un paso sin ramas, el
  salto principal primero (va al pie como «Ir al…»); subviñetas (dos espacios, numeradas si son pasos
  en orden) para partir las viñetas con varios pasos; «Si hay X → acción»;
  unidades de Colombia: glucosa, creatinina, BUN, calcio, fósforo y magnesio
  en **mg/dL** y sodio, potasio, cloro y bicarbonato en **mEq/L** aunque la
  guía dé mmol/L (tabla en `NORMA.md` §4); negritas también en las alertas;
  criterios por entidad (CAD, EHH…) en `tabla`, **cada criterio en su viñeta**
  (también dentro de las celdas: `- …` separadas por `\n`; nunca una lista
  encadenada con comas, en ningún sitio del algoritmo), y «la tabla» del texto como
  `tabla.en_texto`, que la abre; **grado de evidencia** con campos, no con
  texto libre: GRADE como `{"fuerza": "fuerte", "certeza": "moderada",
  "texto": "…"}` (la app enseña «Fuerte · B»: A alta, B moderada, C baja,
  D muy baja) y AHA/ESC como `{"clase": "I", "nivel": "A"}` («I · A»); el
  detalle de la guía va en `texto` y se lee al pasar el ratón (`NORMA.md`
  §3); `discrepancias` sólo si cambian lo que se
  hace (dosis, destino, momento, umbral de conducta), nunca por redondeos o
  unidades: la app las enseña como un aviso en la cabecera de la tarjeta.
  Las fórmulas no se escriben en notación plana: se nombran y se declaran en
  `formulas` (la app las dibuja); el dato extra interesante va, con mesura, en
  `burbujas` (la frase va subrayada con una bombilla pequeña). **Uso inteligente de las
  bombillas:** si una viñeta resume demasiado algo con contenido propio (una
  dieta, una meta de peso o de ejercicio, un esquema que sólo se nombra), una
  bombilla explica en qué consiste, con la cifra y la cita de la guía («¿En
  qué consiste la dieta DASH?»); sin exagerar, sólo donde hace falta. Detalle
  y ejemplos en `NORMA.md` §3-§4.
- Todo en español, con tildes. Ids, nombres de archivo y carpetas en ASCII
  minúscula con guion bajo.
