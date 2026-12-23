# STRATA · SIRISYS v13.17 — Guía técnica

[English](../en/EN_SIRISYS_Guide_v13.md)

El manual de STRATA: qué hace cada archivo, cada modo y cada opción, y qué contiene cada resultado. El [README](README.md) presenta el proyecto, el [glosario](ES_SIRISYS_Concepts_v13.pdf) define los conceptos y sus fuentes, la [guía de Mac](ES_SIRISYS_Mac_Guide_v13.pdf) acompaña paso a paso a quien instala por primera vez, y el [dosier](ES_SIRISYS_Dossier_v13.pdf) dice qué de TMC está implementado y cómo.

Algunos nombres conservan las fases de desarrollo del proyecto: los criterios de autoajuste se adoptaron en la Fase 3 (de ahí `measure_phase3.py` y «Phase 3» en la interfaz).

## Contenido

1. [Archivos](#1-archivos)
2. [Instalación y modelos](#2-instalación-y-modelos)
3. [Modo experimento](#3-modo-experimento)
4. [El inspector](#4-el-inspector)
5. [Informes](#5-informes)
6. [Mediciones y topología](#6-mediciones-y-topología)
7. [Pruebas](#7-pruebas)
8. [Continuidad, versiones y disco](#8-continuidad-versiones-y-disco)

-----

## 1. Archivos

Los archivos van como los tiene el repositorio: los programas en la carpeta principal, donde cada uno busca a los demás a su lado; las pruebas en `tests/`, que los buscan una carpeta más arriba; y la documentación en `docs/`, en inglés (`docs/en/`) y en español (`docs/es/`). Todas las órdenes se lanzan desde la carpeta principal.

| Archivo | Para qué |
|---|---|
| `Sirisys_Framework_v13_17.py` | El campo y su ciclo canónico `run_cycle`, la continuidad y el ledger de pruebas. Ejecutado por sí solo, una demostración en consola (§8) |
| `sirisys_loader.py` | Encuentra y carga la versión más alta del framework que haya en la carpeta |
| `Sirisys_Server.py` | Modo experimento: ejecuta el campo y lo sirve a la vista en vivo; también repite una ejecución grabada (§3.7) |
| `Sirisys_Live_Visualizer.html` | La vista en vivo, servida por el servidor |
| `Sirisys_Static_Visualizer.html` | El inspector de una instancia guardada; se abre directamente en el navegador |
| `run_report.py` | Ejecuciones instrumentadas en cuatro brazos; escribe `sirisys_report.json` |
| `sirisys_measures.py` | Los criterios de autoajuste, la vigilancia del modelo, el registro de las respuestas de un modelo y de lo que percibió una vida, compartidos por el servidor y todas las mediciones |
| `field_topology.py` | Topología y profundidad del campo, de solo lectura |
| `measure_phase3.py`, `soak.py`, `live_c2.py` | Mediciones: los criterios en tres flujos, una vida larga y los perceptos reales de la máquina |
| `tests/run_all.py` | Ejecuta todas las pruebas: una línea por suite y después el total (§7) |
| `tests/test_core.py`, `test_ontology.py`, `test_observer.py`, `test_storage.py`, `test_tools.py` | Las pruebas (§7) |
| `tests/sirisys_testkit.py` | Lo que comparten las pruebas: las comprobaciones y su resumen, copias nuevas del framework y un modelo local simulado |
| `requirements.txt` | Dependencias de Python |
| `pyproject.toml` | La configuración de las herramientas de calidad del código: todos los archivos de Python están formateados con `ruff format` y pasan todas las reglas de `ruff check` salvo unas pocas, cada una con su motivo (las pruebas, cuatro más); `mypy` los tipa todos de forma estricta, y `pyright` el framework y las herramientas de forma estricta y las pruebas en su modo estándar |
| `README.md`, `docs/es/README.md` | La portada (inglés, español) |
| `docs/en/EN_SIRISYS_Guide_v13.md`, `docs/es/ES_SIRISYS_Guide_v13.md` | Esta guía (inglés, español) |
| `docs/en/EN_SIRISYS_Mac_Guide_v13.pdf`, `docs/es/ES_SIRISYS_Mac_Guide_v13.pdf` | Instalación paso a paso en un Mac (inglés, español) |
| `docs/en/EN_SIRISYS_Concepts_v13.pdf`, `docs/es/ES_SIRISYS_Concepts_v13.pdf` | Glosario técnico: cada concepto con su fuente y cómo lo implementa el código, y cada contador que muestran las vistas (inglés, español) |
| `docs/en/EN_SIRISYS_History_v13.md`, `docs/es/ES_SIRISYS_History_v13.md` | Historia de las versiones: qué cambió cada una y por qué, con las pruebas que lo decidieron (inglés, español) |
| `docs/en/EN_SIRISYS_Dossier_v13.pdf`, `docs/es/ES_SIRISYS_Dossier_v13.pdf` | Dosier de implementación: qué de TMC está implementado y cómo, qué se midió, y las paredes que el software no puede cruzar, con sus motivos (inglés, español) |
| `docs/images/` | La imagen de la vista en vivo que llevan las portadas |
| `LICENSE` | PolyForm Noncommercial 1.0.0 |

-----

## 2. Instalación y modelos

Python 3.10 o superior en macOS, Linux o Windows con WSL.

```bash
python3 -m pip install -r requirements.txt
```

Instala `numpy` y `psutil` (el campo y sus perceptos reales: sin `psutil` la máquina no se puede percibir, así que el framework lo dice en lugar de leer valores fijos, y no arrancan el modo experimento con perceptos reales, `live_c2.py` ni `run_report.py --percepts live`), `fastapi`, `uvicorn` y `websockets` (el modo experimento) y `anthropic` (el backend de la API). En un Python gestionado por Homebrew, pip puede negarse con `externally-managed-environment`; en ese caso usa `python3 -m pip install --break-system-packages -r requirements.txt`, o un entorno virtual.

### Qué hace un modelo

El modelo es opcional y, desde la v13.5, no cambia la dinámica: traduce. El campo nombra lo que produce (las claves de los constructos son suyas) y, una vez por respiración, en el ciclo en que empieza, el I se acerca al Sombunal, con modelo o sin él. Con modelo, un intermediario pone nombres legibles a los emergentes y a los conflictos, narra el campo y formula como pregunta cada acercamiento al Sombunal. Lo que dice se guarda como etiqueta del constructo (`label`), que muestran la consola, las vistas y los informes, y ninguna ley la lee: una vida con modelo sella el mismo ledger que sin él, y se reproduce desde su historia aunque el motor del modelo no sea determinista. Cada petición lleva una semilla derivada de la cabeza del ledger y de la propia petición. Los nombres se piden sin memoria: la petición lleva solo lo que se nombra (con las etiquetas de sus padres, que guarda el campo) y no queda en ningún historial, así que un nombre depende de lo que traduce y no de los nombres anteriores. La pregunta de cada acercamiento y la narración llevan un hilo: cada petición envía los 12 últimos mensajes de ese hilo, y el intermediario guarda los 20 últimos. Hasta la v13.4 los nombres del modelo eran las claves de los constructos y sus preguntas entraban en el campo como constructos.

### Cómo elegirlo

| Variable | Valores | Por defecto |
|---|---|---|
| `SIRISYS_LLM_BACKEND` | `anthropic`, `ollama`, `none` | `anthropic` |
| `SIRISYS_LLM_MODEL` | un nombre de modelo | Anthropic: `claude-sonnet-5-5`; Ollama: el primer modelo de su lista |
| `OLLAMA_HOST` | la dirección de Ollama | `http://127.0.0.1:11434` |
| `ANTHROPIC_API_KEY` | la clave de la API | ninguna |

Con el backend por defecto y sin clave, el campo funciona sin modelo y lo dice al arrancar (`degraded mode`). `run_report.py` acepta además `--backend` y `--model`.

- **Ollama**, local: nada sale de la máquina mientras `OLLAMA_HOST` apunte a este ordenador. Instálalo desde ollama.com y descarga un modelo de uso general, por ejemplo `ollama pull llama3.1`. Los modelos de razonamiento, que «piensan» antes de responder, pueden gastar en pensar el breve margen de respuesta y devolver nombres vacíos; la vigilancia del modelo detiene entonces la ejecución.
- **API de Anthropic**: las peticiones salen de la máquina. Fija la clave en la sesión de la terminal, `export ANTHROPIC_API_KEY="sk-ant-..."`; dura mientras esa ventana siga abierta. No la guardes nunca en un archivo de esta carpeta.

Usa el mismo backend, modelo, perfil y máquina en las ejecuciones que vayas a comparar.

### La vigilancia del modelo

Un modelo que falla o responde vacío dejaría la salida sin etiquetas sin avisar: la ejecución parecería una ejecución con modelo sin serlo. `sirisys_measures.ModelHealth` lo impide.

- Antes de empezar, `run_report.py` y `live_c2.py` hacen tres llamadas reales: una de cada tipo de nombre (un constructo emergente y un conflicto), y una pregunta con el hilo de una ejecución, cronometrada para la estimación de abajo. No arrancan si un nombre falta o llega vacío. `run_report.py` imprime las respuestas (`live_c2.py` las guarda en su archivo): tienen que ser nombres solos, no frases. Al final, `run_report.py` imprime también los primeros nombres que dio el modelo durante la ejecución.
- Durante la ejecución se detienen (código de salida 3) si fallan 3 llamadas seguidas, o si fallan o llegan vacías más del 10 % de las últimas 50. El resultado se escribe igualmente, marcado como `aborted` y con el motivo.
- La prueba inicial registra qué modelo respondió exactamente (con Ollama: digest, tamaño, parámetros y cuantización), y el informe de salud guarda las primeras respuestas de cada tipo.
- Los dos nombres se piden sin memoria y la pregunta lleva el hilo lleno, como en una ejecución (con hilo, una llamada es varias veces más lenta); con sus tiempos, la prueba inicial estima el tiempo de modelo. Es un máximo; la memoria libre de la máquina también cuenta.
- El modo experimento vigila igual: si la vigilancia salta, el motor se pausa una vez y la vista en vivo dice por qué; Play continúa.

-----

## 3. Modo experimento

Para calibrar y refinar: el campo cicla en el servidor y el navegador lo muestra.

```bash
python3 Sirisys_Server.py                       # perceptos de esta máquina, en pausa: pulsa Play
python3 Sirisys_Server.py --play                # empieza a ciclar al arrancar
python3 Sirisys_Server.py --stream 0 --play     # flujo sintético 0: la misma ejecución cada vez
python3 Sirisys_Server.py --profile minimal     # sin narración ni percepto de la hora del día
python3 Sirisys_Server.py --replay last         # la última ejecución, otra vez (§3.7)
```

Después abre `http://127.0.0.1:8000` (una repetición, `http://127.0.0.1:8001`). `Ctrl+C` en la terminal detiene el servidor y guarda la instancia.

| Opción | Efecto |
|---|---|
| `--play` | Empieza a ciclar al arrancar |
| `--stream N` | Flujo sintético de perceptos N en lugar de los de la máquina (`live`, por defecto; necesita `psutil`) |
| `--profile minimal` | Sin narración ni percepto de la hora del día: el campo solo percibe la máquina en la que corre (`standard` por defecto) |
| `--delay-ms N` | Pausa entre ciclos, en milisegundos (80 por defecto; también se cambia desde la vista en vivo) |
| `--replay EJECUCIÓN` | Repite una ejecución grabada: su carpeta en `sirisys_runs/`, o `last`, la última (§3.7) |
| `--host` | Dirección en la que escucha (por defecto `127.0.0.1`: solo esta máquina) |
| `--port` | Puerto web (8000 por defecto; 8001 para una repetición) |

**No hay semilla.** El framework no tiene generador pseudoaleatorio: cada elección se deriva de la cabeza del ledger y de la cuestión que se decide. Con `--stream N` y sin modelo, dos ejecuciones son idénticas; con `live`, las lecturas de la propia máquina hacen única cada ejecución.

**Carpetas de ejecución.** Cada arranque y cada Reset es una instancia nueva en su propia carpeta, `sirisys_runs/<fecha-hora>_<live|streamN>[_minimal]/`. El ledger (`ledger.jsonl`, §8) se escribe prueba a prueba; lo que percibió la instancia (`percepts.jsonl`) y, con modelo, lo que respondió el modelo (`answers.jsonl`), ciclo a ciclo, para que la ejecución se pueda volver a ver (§3.7) y una vida leída de la máquina se pueda repetir (§5, *Repetición*); `state.json` y los criterios tal como estén (`criteria.json`) se escriben cuando la instancia termina, con Reset o `Ctrl+C`. Nada se sobrescribe.

### 3.1 La vista en vivo

**Conexión.** La vista se conecta por WebSocket. Donde está bloqueado, consulta al servidor por HTTP y muestra «connected (polling)»; cada 30 s vuelve a probar el WebSocket.

**Cabecera.** Si el campo está en marcha, en pausa o *disconnected* (el servidor no responde); el ciclo; el tiempo interno T (era, desplazamiento), que nunca retrocede; el número de constructos y, de ellos, los cristales que formó el campo (su título da también las anclas y los Zero Points); el ledger (pruebas selladas · la cabeza, toda la historia en un hash); la marca de los criterios (✓ o ✗); el modelo con su vigilancia; y el modo del servidor, la versión del framework y la carpeta de la ejecución. A la derecha, ◧ y ◨ ocultan o muestran los paneles laterales, y **?** enumera las teclas.

**Controles.** Play/Pause, Step (un ciclo; si está en marcha, primero se pausa) y Reset, que pide confirmación y empieza una instancia nueva (la actual se queda en `sirisys_runs/`). El control `delay` fija la pausa entre ciclos, de 0 a 500 ms. Debajo, el buscador (*find a construct…*, o /) fija un constructo por su clave o su etiqueta: un nombre elegido de su lista o escrito entero lo fija al momento, e Intro toma el primer constructo cuya clave o etiqueta contenga el texto. A su lado, el **[000]** da la respiración de todo el campo: las respiraciones completas, la mitad en curso y la contracción (se oculta en pantallas de menos de 1200 px, donde el panel Breathing dice lo mismo).

**Teclas.**

| Tecla | Acción |
|---|---|
| Espacio | Play / Pause |
| S | Avanza un ciclo |
| F | Encuadra la vista y vuelve a seguir el campo |
| V | Cambia la disposición: strata ↔ relations |
| A | Atenúa las anclas (quiet anchors) |
| / | Busca un constructo |
| Esc | Suelta el constructo fijado (y cierra la lista de teclas) |
| [ ] | Oculta o muestra el panel izquierdo y el derecho |
| ? | La lista de teclas |

Espacio funciona justo después de hacer clic en cualquier botón. Un botón al que se llega con el teclado (Tab) se queda Espacio e Intro para sí, como es habitual.

**Panel Field State** (izquierda). Primero van las secciones que más se leen; Modes, las etiquetas lagrangianas, la telemetría de las reservas y los filtros empiezan plegados. Cada sección se pliega desde su título (▾ abierta, ▸ plegada), y el navegador recuerda cuáles están plegadas.

- *Counters*: ciclo, T, constructos, aristas, apparents (cada cristalización de la instancia; los Zero Points son cristales desde el principio), concluidos, conflictos, aristas BOTH, cierres en el ciclo, reencarnaciones, energía top-3, inestabilidad (la parte de los constructos no cristalizados que es inestable de algún modo) y hace cuántos ciclos se formó el último cristal.
- *Breathing*: respiraciones completas, contracción (0 en plena expansión, 1 en plena contracción), la mitad en curso y la tolerancia que el campo se fija a sí mismo una vez por respiración. La mitad hacia dentro (*inward · ENDO*) va al ritmo de los propios cierres del campo, y la mitad hacia fuera al ritmo base de 24 ciclos, así que una respiración dura unos 25,5 ciclos y varía.
- *Halo of Umbrage*: adónde ha ido, en toda la vida, una cuarta parte del peso de cada arista disuelta: *banked*, acumulado por constructos aún no Apparent, hacia su colapso cúsico; *repaired*, presionado sobre los cristales para reparar su soporte, nunca más allá de su fuerza al nacer; y *to the [00]*, lo que ningún constructo pudo sostener. No se pierde nada: los tres suman todo lo que refluyó.
- *Criteria*: ver más abajo. Un campo joven puede no cumplir la tendencia de la población mientras aún crece, y cumplirla cuando se asienta.
- *Layers*, *Modes*, *Lagrangian · DeOS tags*: la población por capa (escrita con su notación: [00] NULL_00, [0] UMBRA_0, [1] UNIT_1, APPARENT), por modo de existencia y por etiqueta lagrangiana. Las etiquetas son una lectura de DeOS, no de TMC, y no gobiernan ninguna decisión.
- *Pool telemetry*: los candidatos a `[::]` de este ciclo (las reservas de BOTH maduros, cristales intercambiables y unidades irreales, conflictos incluidos, como *pools B·X·U*), las operaciones que dieron producto de las intentadas, los productos fundacionales y de intercambio, y una gráfica de los últimos 200 ciclos.
- *Filters*: ocultan o muestran constructos por capa y aristas por estado del tetralema.

El glosario (sección 8) define cada contador.

**Event Log** (derecha). Una entrada por cada ciclo que hizo algo: cuántos productos de `[::]`, subidas, cierres en el cuanto y conclusiones, y, con su flecha ▸, cada uno por su clave y, con modelo, su etiqueta (un constructo que concluyó conserva su etiqueta). Entradas propias para cada cristal, en el estado en que cristalizó; para cada conflicto que nace (⊗), con una nota cuando dos en un ciclo alcanzan el tope del Stop Chasm, y cada reversión silenciada más allá de la profundidad adsúrdica; para la respiración: el acercamiento del I al Sombunal, con modelo o sin él, y la tolerancia que se fija el campo; las preguntas en que el modelo formula esos acercamientos (una pregunta más larga que una etiqueta muestra su etiqueta y se despliega, con su flecha ▸, entera); y los avisos del modelo. La narración se dice bajo el campo según llega, y se guarda en el registro bajo su etiqueta, oculta hasta que se pulsa. Un clic en la etiqueta de un tipo lo oculta o lo muestra; se guardan las 150 entradas más recientes de cada tipo.

**Al señalar un constructo** se ve su nombre, por su etiqueta si un modelo le dio una, y en una línea su capa, su tipo, el estado que sostiene (un cristal, aquel en que cristalizó; si no, el de sus aristas, por peso), su modo de existencia y su Vc, y si vive su primera respiración.

**Un clic fija un constructo**: su vecindario resalta en el campo, con sus nombres, y una ficha, en el lado opuesto, da su clave, tipo, capa, testigo y estado, si vive su primera respiración, cómo lo sostiene su soporte (un cristal que puede concluir: una arista BOTH, que no envejece, o las respiraciones que le quedan a su soporte más fuerte, con lo que reparó el Halo), su energía, puntuación umbragíaca, intercambio acumulado, Vc, modo de existencia, quiralidad, como qué cristalizó, etiqueta lagrangiana, pruebas y el T en que nació; después, sus relaciones, de la más fuerte a la más débil, cada una con su estado, su peso y, en un canal BOTH, cuánto ha avanzado hacia el cuanto al que se cierra (12, su peso por sus ciclos en BOTH); el nombre de una relación fija ese constructo. La ficha sigue al campo ciclo a ciclo hasta que el constructo concluye. Esc, × o un clic en una zona vacía del campo lo sueltan.

### 3.2 Cómo se dibuja el campo

La vista en vivo y el inspector dibujan el campo igual, y la leyenda lo recoge todo; su título la pliega en una cajita en la esquina, y el navegador lo recuerda.

- **Disposiciones.** *strata*, la de partida: cada constructo en el anillo de su capa, según la escalera del ser (Understanding TMC pp.49–50, una interpretación), desde el [000] en el centro hacia fuera: [00], [0], [1] y APPARENT, cada uno nombrado en su anillo, de modo que un constructo que sube de capa se desplaza hacia fuera. Los hitos están fijos: el I (I::Am en [1], I::AmNot en [0]) en el eje hacia el Sombunal, SYSTEM en el lado opuesto, y los Zero Points, que no tienen relaciones, en un marco alrededor del campo, como contenedores y medida más que como miembros. *relations*: por sus relaciones, con los Zero Points en el mismo marco.
- **La respiración y el Sombunal.** En *strata*, el [000] en el centro: un núcleo y, alrededor del campo, una envolvente que se ensancha y se estrecha con la contracción. Sobre el I, el horizonte del Sombunal, nunca alcanzado; cada acercamiento del I a él (uno por respiración) es un círculo violeta hueco en su anillo junto al I, y mientras vive, los productos del I nacen más débiles.
- **La vista** se encuadra sola en el campo y lo sigue mientras crece (de un estado al siguiente, en el inspector), sin quedar bajo los controles ni la leyenda: en *relations*, los constructos visibles; en *strata*, los anillos, centrados en su centro. Desplazar o hacer zoom la suelta, y el botón *Fit*, iluminado mientras la vista sigue al campo, la recupera (F).
- **Capas** en una sola rampa cálida, de la sombra (NULL_00) a la luz (APPARENT).
- **Formas.** Un constructo es un punto del color de su capa, con contorno si es de [00] para que se vea sobre el fondo oscuro; un ancla (I::Am, I::AmNot, SYSTEM), un rombo; un cristal que formó el campo, un hexágono abierto, para que destaquen los estratos activos, con un anillo discontinuo mientras vive su primera respiración (la UCO respeta su soporte hasta que el campo ha dado una vuelta desde que cristalizó); un Zero Point, una estrella; un conflicto, ⊗. Se dibuja un anillo donde un constructo sube a UNIT_1, dos donde cristaliza, y uno pequeño del color de BOTH en cada extremo de un canal que se cerró en el cuanto, salvo si es un ancla, que no acumula nada.
- **Nombres.** Los hitos siempre llevan su nombre, el I con el estado que sostiene; desde el zoom ×3,5, todos los constructos, por su etiqueta o su clave; y el vecindario de un constructo fijado.
- **Aristas** del color de su estado del tetralema, distinguibles con cualquier visión del color: TRUE azul, la mayoría desde la v13.11; FALSE orquídea y discontinua; BOTH bermellón y la más gruesa, un canal que se llena desde los dos extremos a medida que se acerca al cuanto en que se cierra; su opacidad sigue al peso de la arista. NEITHER es gris, sólida y la más fina. Una arista hacia un cristal, salvo BOTH, es el soporte del cristal, que envejece por respiraciones, no por ciclos, y que el Halo repara cuando se disuelven los intercambios del propio cristal: sólida, algo más gruesa y con el color de su estado llevado hacia el del cristal.
- **Dirección.** Desde el zoom ×2, cada arista muestra su dirección.
- **Los modos de existencia** se escriben con su signo, [Ω] y [Ꮠ].
- **Quiet anchors** (A) atenúa las relaciones de las anclas, a menudo la mayoría de las aristas, para que se vea el resto de la estructura.
- El color de acento de la interfaz no marca nada del campo.

### 3.3 Metabolismo

Bajo el campo, respiración a respiración: los constructos nacidos (entre ellos los que concluyeron en su mismo ciclo y nunca llegaron a la pantalla), los que concluyeron, las subidas y las cristalizaciones junto a los cristales que concluyeron, y la población por capa. Nacidos menos concluidos es el cambio de la población, exactamente, en cada ciclo.

El servidor guarda esa historia de toda la instancia (`GET /api/history`; pasados 2048 registros, los más antiguos se funden por pares), de modo que quien abre tarde, o se perdió ciclos que leyó otro visor, la ve entera.

### 3.4 Criterios

La vista en vivo juzga la instancia con los criterios de autoajuste, medidos como `run_report.py` mide una ejecución (§5). El servidor los lee cada 200 ciclos; el panel da cada valor con su umbral, y el veredicto cuando 1000 ciclos permiten darlo. Cuando la instancia termina, la lectura tal como esté va a `criteria.json`, en su carpeta de ejecución. Medir no cambia nada en el campo; su registro crece con la instancia, unos 100 bytes por ciclo.

### 3.5 Sin navegador

El servidor puede quedarse ciclando sin ningún navegador abierto: guarda solo las 200 instantáneas más recientes para el próximo visor. Cada instantánea se entrega una sola vez, al cliente que la lea primero, así que la vista está pensada para un visor cada vez.

### 3.6 Interfaz

Lo que usa la vista en vivo, descrito también al principio de `Sirisys_Server.py`:

| Ruta | Uso |
|---|---|
| `GET /` | La vista en vivo |
| `GET /api/status` | La instancia: ciclo, flujo, carpeta de la ejecución, ledger, modelo, criterios |
| `GET /api/snapshot` | Las instantáneas aún no entregadas, en una lista |
| `GET /api/history` | El metabolismo, respiración a respiración |
| `POST /api/control/<acción>` | `play`, `pause`, `step`, `reset` con `{"stream": "live" \| N}` (sin flujo en una repetición), `speed` con `{"cycle_delay_ms": N}` |
| `WS /ws` | Primero el estado, después cada instantánea según se produce; los mensajes `{"action": ...}` se responden con un acuse |

### 3.7 Repetición de una ejecución

Una ejecución con modelo va al paso del modelo. Para volver a verla entera, con fluidez:

```bash
python3 Sirisys_Server.py --replay last                          # la última ejecución
python3 Sirisys_Server.py --replay sirisys_runs/<ejecución>      # una en concreto
```

y abre `http://127.0.0.1:8001`. El servidor vuelve a vivir la ejecución desde lo que grabó: los mismos perceptos (`percepts.jsonl`) y las respuestas del modelo tal como las dio y en su orden (`answers.jsonl`), sin preguntar a ningún modelo. La vista muestra todo como fue: el campo, las etiquetas, la narración, las preguntas, el registro de eventos, el metabolismo y los criterios.

- **Junto a la ejecución en vivo.** Escucha en el puerto 8001, así que puede correr en una segunda terminal mientras el servidor en vivo sigue en el 8000, en pausa o ciclando. Repite lo grabado hasta ese momento y, si al llegar al final la ejecución ha seguido, sigue con ella.
- **Velocidad.** El control `delay` fija la pausa entre ciclos, de 0 a 500 ms. La repetición nunca se adelanta más de cuatro ciclos a lo que ha recogido la vista, así que todos los ciclos llegan a ella.
- **Cabecera.** La marca dice *replay*, el ciclo se cuenta sobre el total (`104 / 400`), el modelo aparece como *recorded* y la carpeta es la de la ejecución repetida.
- **Comprobación.** No escribe nada: su ledger vive en memoria y, al terminar cada ciclo, se compara con el de la ejecución, prueba a prueba. Al acabar, el registro de eventos dice *the same ledger as the run, proof by proof* o el ciclo en que se aparta. En la máquina que la grabó debe ser el mismo; en otra plataforma (un run del Mac repetido en Linux, por ejemplo) la aritmética de coma flotante difiere y se aparta en los primeros ciclos.
- **Al final.** Se detiene. Play, o Reset en cualquier momento, la repite desde su primer ciclo; cada repetición lleva su número (`#2`, `#3`…).
- **Ejecuciones antiguas.** Una grabada antes de `answers.jsonl` se repite con el mismo ledger, pero sin etiquetas, narración ni preguntas, y la vista lo dice. Una grabada antes de `percepts.jsonl` no se puede repetir.
- **Criterios.** En una repetición, el criterio de coste mide el tiempo de la propia repetición.

-----

## 4. El inspector

`Sirisys_Static_Visualizer.html` se abre directamente en el navegador: sin servidor ni conexión, y sin enviar nada a ninguna parte. Muestra un momento de una instancia en profundidad.

**Abrir.** *Open state.json…* (u O), o suelta los archivos en cualquier punto de la página. Lo habitual es el `state.json` de una carpeta de ejecución; también se abre el `sirisys_v13_state.json` del propio framework (§8).

**Qué muestra.** El campo se dibuja como en §3.2, en *strata* para empezar. El panel izquierdo se pliega sección a sección, como en la vista en vivo, y da los mismos Breathing (con la mitad en curso) y Halo of Umbrage, tal como estaban al guardarse el estado.

**Un archivo.** Selecciona un constructo, en el lienzo o con el buscador (*find a construct…*, o /; Intro toma el primer constructo cuya clave o etiqueta contenga el texto), para examinar sus pruebas, su génesis (sus operandos, dibujados en el lienzo) y sus relaciones; una relación BOTH dice además cuánto ha avanzado hacia el cuanto al que se cierra (12, su peso por sus ciclos en BOTH). En un cristal, *first breath* dice si aún la vive, y *support* cómo se sostiene, y cada arista que llega a él, cuántas respiraciones le quedan (una arista BOTH no envejece) y cuántas le ha reparado el Halo, tal como las lee la prueba de existencia del framework. Los valores que el framework deriva al ejecutarse y no guarda (modo de existencia, Vc, energía de selección, estado dominante, inestabilidad) se calculan exactamente como los calcula el framework.

**Varios archivos de una misma instancia** forman una línea de tiempo: un deslizador, ◀ ▶ (o ← →) y Play, a un estado por segundo aproximadamente. Al avanzar, un anillo marca cada constructo que el estado anterior no tenía, y *Since the previous file* da los ciclos, nacidos, concluidos, cristalizados y la población, a partir de los totales de los dos archivos. Los archivos de ejecuciones distintas se muestran, con un aviso y sin cuentas entre ellos.

En el modo experimento, una instancia escribe un solo `state.json`, al terminar. Para una línea de tiempo, copia el estado según crece; por ejemplo, con la demostración en consola, que reanuda la misma instancia en cada ejecución:

```bash
python3 Sirisys_Framework_v13_17.py && cp sirisys_v13_state.json state_08.json
python3 Sirisys_Framework_v13_17.py && cp sirisys_v13_state.json state_16.json
```

**Teclas.**

| Tecla | Acción |
|---|---|
| O | Abre archivos |
| ← → | Estado anterior / siguiente de la línea de tiempo |
| F | Encuadra la vista y vuelve a seguir el campo |
| V | Cambia la disposición: strata ↔ relations |
| P | Rodea los constructos cuyas pruebas guardadas llevan la relación elegida en su lista (con un anillo discontinuo; el de la selección es continuo) |
| A | Atenúa las anclas (quiet anchors) |
| / | Busca un constructo |
| Esc | Quita la selección (y cierra la lista de teclas) |
| [ ] | Oculta o muestra el panel izquierdo y el derecho |
| ? | La lista de teclas |

-----

## 5. Informes

`run_report.py` hace ejecuciones instrumentadas sobre los mismos flujos de perceptos y escribe un informe.

```bash
python3 run_report.py --cycles 20 --seeds 1 --backend ollama --profile minimal     # prueba rápida
python3 run_report.py --backend ollama --profile minimal --cycles 1000 --seeds 3   # el experimento
python3 run_report.py --backend ollama --profile minimal --cycles 1000 --determinism
python3 run_report.py --backend none --profile minimal --cycles 1000 --seeds 3     # solo el control
python3 run_report.py --backend none --profile minimal --cycles 10000 --seeds 3    # el control largo (un minuto o dos)
```

| Opción | Efecto |
|---|---|
| `--cycles N` | Ciclos por ejecución (1000 por defecto, lo mínimo que piden los criterios) |
| `--seeds N` | Cuántos flujos sintéticos (3 por defecto) |
| `--first-seed N` | El primer flujo (0 por defecto): `--first-seed 3 --seeds 5` recorre los flujos 3 a 7, una tanda de confirmación con flujos que un experimento no usó |
| `--backend`, `--model` | El modelo (§2) |
| `--profile minimal` | Sin narración ni percepto de la hora del día |
| `--percepts live` | Los perceptos reales de la máquina en lugar de los flujos sintéticos; sin `psutil` la ejecución no arranca (código de salida 2) |
| `--skip-questions-arm` | Omite el brazo en que el modelo solo hace las preguntas |
| `--skip-null-arm` | Omite el nulo semántico |
| `--skip-degraded` | Omite el control |
| `--determinism` | Ver más abajo; escribe `sirisys_determinism.json` en su lugar |

**Los cuatro brazos**, sobre los mismos flujos:

- `llm`: el modelo, por las dos vías;
- `llm_questions`: el modelo solo formula las preguntas al Sombunal; los constructos no reciben etiqueta;
- `llm_null`: el nulo semántico. En cada flujo da al campo las respuestas que recibió el brazo `llm`, en el mismo orden y con las mismas longitudes, pero sin sentido (texto derivado de un hash), por las dos vías y con la misma cadencia, sin llamar a ningún modelo;
- `degraded`: el control, sin modelo.

Desde la v13.5 ninguna vía llega a la dinámica, así que los cuatro brazos tienen que sellar el mismo ledger. El informe lo dice al final (`same ledger in every arm: YES`, y `same_ledger` en el archivo); un NO querría decir que el modelo ha llegado a la dinámica, y es un error del código. Hasta la v13.4 los nombres eran claves, así que el modelo sí llegaba a la dinámica, y los brazos separaban el efecto de cada vía; así se leyeron los experimentos de esas versiones.

Sin modelo solo corre el control, con un aviso; si se pide `--backend ollama` o `anthropic` y el modelo no está disponible, no corre nada (código de salida 3). Un brazo con modelo que retira también las preguntas, de modo que ninguna llamada llega al modelo, coincide bit a bit con el control; lo comprueba `tests/test_tools.py`.

**Los criterios.** Cada ejecución se juzga con los criterios de autoajuste (`sirisys_measures.LifeCriteria`, el mismo código que usan `measure_phase3.py`, `live_c2.py` y la vista en vivo):

- cristales duraderos (una vida de al menos una respiración) en cada ventana de 1000 ciclos;
- parpadeo, cristales que concluyen antes de una respiración, ≤ 5 %;
- sin tendencia de crecimiento: tendencia de los constructos ≤ 1,2;
- coste plano del ciclo en sí, sin el tiempo del modelo: final ≤ 1,5 × inicial + 0,5 ms;
- energía top-3 acotada: tendencia ≤ 1,2.

En una vida de $N$ ciclos, con la respiración de $B = 24$ ciclos (`BREATH_PERIOD`, la respiración base; desde la v13.17 la del campo varía en torno a 25,5 ciclos, y estos criterios siguen midiendo en ciclos):

```math
\begin{aligned}
&\text{duraderos:} && \min_{w} D_w \ge 1 \\
&\text{parpadeo:} && F \,/\, \max(1, A) \le 0{,}05 \\
&\text{población:} && \overline{C}_{\text{últimos 1000}} \,/\, \overline{C}_{\text{1000 anteriores}} \le 1{,}2 \\
&\text{coste:} && \bar t_{\text{últimos } k} \le 1{,}5\,\bar t_{\text{primeros } k} + 0{,}5\ \text{ms}, \qquad k = \min(500, \lfloor N/2 \rfloor) \\
&\text{energía:} && \overline{E^{(3)}}_{\text{segunda mitad}} \,/\, \overline{E^{(3)}}_{\text{primera mitad}} \le 1{,}2
\end{aligned}
```

$D_w$ son los cristales nacidos en la ventana $w$ de 1000 ciclos que viven al menos $B$ ciclos; $F$, los que concluyen antes de $B$ ciclos, y $A$, todas las cristalizaciones de la vida (con los Zero Points, que nacen cristalizados); $C$, la población de cada ciclo (con menos de 2000 ciclos, la segunda mitad frente a la primera); $t$, el tiempo de un ciclo sin el del modelo; $E^{(3)}$, la energía de los tres constructos más energéticos, muestreada cada 100 ciclos. Con menos de 1000 ciclos no hay veredicto.

**Determinismo.** El framework no usa azar, pero el motor de un modelo puede tenerlo aunque cada petición lleve una semilla derivada de la historia. Desde la v13.5 eso solo cambia las etiquetas, no el ledger. `--determinism` recorre dos veces el flujo 0 con el brazo del modelo y dice si las dos ejecuciones sellaron el mismo ledger y, si no, en qué ciclo se separaron; da además un ejemplo de respuestas distintas, si las hubo. Necesita los perceptos sintéticos y no toca `sirisys_report.json`. Todos los informes imprimen además la cabeza del ledger de cada ejecución.

**Qué contiene el informe.**

- `config`: archivo del framework, versión y los 16 primeros caracteres de su SHA-256, las comprobaciones de integridad, las constantes de las que dependen las mediciones, ciclos, flujos, backend, modelo y su prueba inicial, perfil, perceptos, plataforma y versión de Python, y `machine`: sistema, procesador, memoria, Python y la versión de `psutil`, para que nunca se mezclen resultados de máquinas distintas.
- `acceptance_criteria`: los criterios en palabras.
- `arms`: para cada brazo, un resumen de sus ejecuciones y cada ejecución completa: los criterios y su veredicto, la cabeza del ledger (también tras cada ciclo), una traza de cada ciclo, la topología (§6), lo percibido, las duraciones de vida, los cristales, todas las etiquetas que dio el modelo, también las de constructos que murieron en su mismo ciclo (`labels`: ciclo, tipo —`name`, `conflict` o `question`—, los dos constructos tal como el modelo los vio, la etiqueta y la respuesta entera del modelo, que la etiqueta recorta a 120 caracteres), la clave y la etiqueta de cada constructo que cristalizó (`crystal_labels`), la telemetría de las reservas, la salud del modelo, la forma de cada respuesta que recibió el campo (tipo y longitud, que el nulo semántico repite) y los errores, si los hay. Los criterios incluyen `flicker_share_after_genesis`, el parpadeo entre los cristales nacidos tras los primeros 100 ciclos: exploratorio, no entra en el veredicto.
- `aborted`, `determinism` (con `--determinism`) y `console`, todo lo que imprimió la ejecución.

**Códigos de salida.** 0: el informe está escrito; 1: al framework le falta un mecanismo que el informe mide; 2: los argumentos no se entienden, o se pidieron los perceptos reales y la máquina no se puede percibir (sin `psutil`); 3: se pidió un modelo y falta o no responde, o dejó de responder durante la ejecución (el informe queda entonces marcado como `aborted`).

-----

## 6. Mediciones y topología

Ejecútalas desde la carpeta del proyecto. Ninguna usa modelo salvo que se pida.

| Orden | Qué mide | Resultado |
|---|---|---|
| `measure_phase3.py [ciclos] [archivo del framework]` | Los criterios en los flujos sintéticos 0, 1 y 2, con el perfil estándar (5000 ciclos cada uno por defecto) | `phase3_measurements.json`, y PASS, FAIL o n/a (por debajo de 1000 ciclos no se juzga) por flujo en pantalla |
| `soak.py [ciclos] [flujo]` | Una vida larga con perceptos sintéticos (50 000 ciclos y flujo 0 por defecto): memoria, coste, no repetición, cristalización duradera; una medida para la que la vida es demasiado corta queda en null | JSON por la salida estándar |
| `live_c2.py [ciclos] [none\|ollama\|anthropic] [standard\|minimal] [--replay ARCHIVO]` | Los perceptos reales de la máquina durante una vida larga (3000 ciclos, sin modelo y perfil standard por defecto); con `--replay`, los perceptos que grabó una ejecución anterior | JSON por la salida estándar; los mensajes para quien la ejecuta, en la terminal |

```bash
python3 measure_phase3.py                                   # menos de un minuto
python3 soak.py 50000 > soak_result.json                    # unos 2 minutos
python3 live_c2.py 10000 none minimal > live_none.json      # perceptos reales, sin modelo (unos 10 minutos)
python3 live_c2.py 3000 ollama minimal > live_ollama.json   # perceptos reales, con el modelo local
python3 live_c2.py 3000 none minimal --replay live_ollama.json > live_replay.json   # los mismos perceptos, sin modelo
```

Con el perfil estándar y 5000 ciclos o menos, el criterio de la energía falla por azar en torno a una vida de cada veinte; a 10 000 ciclos no se ha visto. Con la v13.17, `measure_phase3.py` da PASS para los tres flujos; con sus publicaciones anteriores al 15-12-2026, el flujo 0 a la longitud por defecto era una de esas vidas (su energía top-3 acababa en 1,40 veces la de su primera mitad).

`live_c2.py` registra los criterios y su veredicto, la topología, lo que percibió el campo (recuentos por cada 1000 ciclos y la secuencia completa, una entrada por ciclo) y las preguntas al Sombunal que formuló el modelo; con modelo, también todas las etiquetas que dio (`labels`) y las de los constructos que cristalizaron (`crystal_labels`). Con modelo, lo prueba y lo vigila como `run_report.py`; si el modelo falla, se detiene con código de salida 3, y el JSON se escribe igualmente, marcado como `aborted`. Registra también el archivo del framework y su sha256[:16], la máquina en la que corrió (como `run_report.py`) y cuándo. Los perceptos reales leen la máquina a través de `psutil`; sin él la máquina no se puede percibir, así que `live_c2.py` no arranca (código de salida 2), como tampoco con argumentos que no entiende o con un archivo de repetición que falta o no guarda ningún ciclo. Las demás herramientas se paran igual, con su modo de uso, ante argumentos que no entienden. No uses la máquina durante una ejecución cuyos resultados vayas a comparar.

**Repetición.** `--replay ARCHIVO` da al campo, ciclo a ciclo, los perceptos que grabó otra vida, con toda su precisión, en lugar de leer la máquina; no necesita `psutil`. ARCHIVO es un informe de `live_c2.py` o el `percepts.jsonl` de una carpeta de ejecución del modo experimento (la cabeza del ledger con la que comparar sale del `state.json` de al lado). Sin modelo, una vida repetida sella el mismo ledger que la vida que repite (`ledger_head`, que toda ejecución registra), y lo dice cuando la repite entera. Con modelo, una vida con el modelo obtiene un control por pares: los mismos perceptos reales, sin el modelo.

```bash
python3 live_c2.py 100000 none standard --replay sirisys_runs/<ejecución>/percepts.jsonl > replay.json
```

El perfil no cambia una repetición: los perceptos grabados ya llevan la hora, cuando la vida la percibió.

**Topología.** `run_report.py` y `live_c2.py` escriben un `topology_trace`: cada media respiración base (12 ciclos), la forma del campo. Los Zero Points quedan fuera, y cada muestra lleva su ciclo, su respiración, su contracción y su tolerancia.

- componentes débiles y ciclos dirigidos;
- reciprocidad y agrupamiento;
- el constructo con más conexiones;
- aristas por estado del tetralema y por par de capas;
- qué parte del BOTH está en la componente mayor;
- la profundidad de cada conflicto, que el campo limita en el umbral Adsurdic;
- la profundidad genealógica por capa: cuántas generaciones de `[::]` separan a cada constructo de lo que el campo no produjo él mismo (perceptos, anclas, acercamientos al Sombunal);
- la incertidumbre del instante (`instant`): lo que sigue en juego y lo que ya ha aterrizado. Los canales BOTH abiertos, la parte del cuanto de intercambio que llevan acumulada (en cuantos, `in_flight`) y su avance medio hacia el cierre; la parte de los constructos (sin las anclas) que ya son Apparents (`landed`); cómo se reparte el peso de las aristas entre los cuatro estados (`held`, sin las de los Zero Points: NEITHER no es incertidumbre aquí: es suspensión, el estado en que nace lo irreal y lo que deja la erosión de la UCO; un canal que se cierra pasa a TRUE), y el estado del I. Sigue las «Probabilistic Antennae» de las publicaciones de Sirisys en X: registrar la incertidumbre total de una suma en un instante, «the difference between when the coin has landed and while it remains flipping». Los criterios de vida la guardan además en cada ciclo, con su media por ventana de 1000 ciclos (`instant_per_1000`) y la parte de la vida que el I pasa en cada estado (`i_am_states`). Es exploratoria: no es un criterio.

La medición solo lee el campo: la cabeza del ledger es idéntica con ella y sin ella, y lo comprueba `tests/test_observer.py`.

-----

## 7. Pruebas

Están en `tests/`. Sin clave de API, sin Ollama y sin red: donde hace falta un modelo, responde uno local simulado. Ejecútalas tras cada cambio, todas a la vez:

```bash
python3 tests/run_all.py                # una línea por suite y después TOTAL: 173/173 passed
python3 tests/run_all.py core ontology  # solo las suites nombradas; --verbose muestra la salida de cada una
python3 tests/test_core.py              # una suite sola, que termina con su línea SUMMARY
```

Todas las comprobaciones deben pasar. Una suite que falla muestra sus comprobaciones fallidas, y `run_all.py` termina con el código de salida 1.

| Prueba | Qué protege |
|---|---|
| `test_core.py` | El registro y la vida de una instancia: determinismo sin generador aleatorio, un tiempo que nunca retrocede (al cambiar de era, ni tras un registro más antiguo que su ledger), un ledger completo y a prueba de manipulación, la reanudación, las escrituras cortadas, un solo escritor, memoria acotada, coste plano, una instancia reanudada igual a una no interrumpida, y una consola que reanuda como todos los programas |
| `test_ontology.py` | Lo que el campo debe ser, ciclo a ciclo (abajo) |
| `test_observer.py` | Medir nunca cambia lo medido, con modelo y sin él; la profundidad genealógica |
| `test_storage.py` | El ledger por segmentos: manipulación entre segmentos, cortes de corriente durante una rotación y justo después, uso del disco |
| `test_tools.py` | Todo lo que rodea al campo: el motor del experimento, los backends del modelo, los perfiles, la capa web, la vigilancia del modelo, la repetición de una ejecución, `run_report.py` (cada una de sus comprobaciones de integridad frente a un mutante), `live_c2.py`, `soak.py` y `measure_phase3.py`, y los nombres, constantes y funciones que las vistas comparten con el framework y entre sí |

`test_ontology.py` comprueba, cada cosa con su fuente en TMC cuando la tiene, que:

- los Zero Points nunca son operandos, ni tampoco el acercamiento del I al Sombunal;
- el operando más antiguo lidera y transmite su quiralidad;
- un cristal nunca se degrada ni se altera;
- un cristal retiene como mucho la tensión de su propio compromiso, también la que acumuló antes de cristalizar;
- un canal BOTH que se cierra da a cada extremo un [Ꮙ], media unidad, sea cual sea su peso o su edad (Half to Each, TMC pp.110 y 114), y el escaneo cuenta cada cierre, también los que se rearman en el acto;
- cada canal BOTH late con su propio escape: un canal que se cierra se rearma esté donde esté, y un hermano que sigue en BOTH conserva lo que lleva intercambiado (TMC pp.24, 59);
- un canal BOTH que completa su intercambio queda en TRUE, existente (TMC p.25);
- una unidad solo cristaliza en un estado existente, TRUE o BOTH, nunca en NEITHER (TMC p.22);
- cada producto de `[::]` es el join de los pares (es, no es) de sus operandos, sacado de la clave de 16 filas, y NEITHER × NEITHER sigue siendo la reversión (TMC pp.16, 102);
- la matriz respeta la línea UNIT LOGIC de la clave, «T = F, F = T» (TMC p.102), leída como dualidad: intercambiar TRUE y FALSE en los dos operandos intercambia el producto;
- la mitad hacia dentro de la respiración se da la vuelta antes cuando los cierres van por encima de su media sobre una respiración y después cuando van por debajo, la mitad hacia fuera sigue al ritmo base, y la media sobrevive a un guardado y una reanudación (TMC pp.44–45; desde la v13.17);
- el I se acerca al Sombunal en el ciclo en que empieza cada respiración, en plena expansión, dure lo que dure la respiración, y no cada 24 ciclos (TMC pp.14, 45; desde la v13.17);
- la arista del acercamiento pesa un [Ꮙ], media unidad, sea cual sea el peso medio del I, y está en NEITHER: una Tensin cuyo Tensout nunca llega (TMC pp.25–26; desde la v13.17);
- el escaneo tetralémico no suspende nada: una arista ligera de un grupo divergente conserva su estado (desde la v13.17);
- el bucle del yo está en el [00]: [I::Am] :: [I::AmNot] da NEITHER en los dos órdenes (TMC p.16);
- las unidades en NEITHER solo se encaminan unas contra otras, y su encuentro es el conflicto o, pasada la Stop Chasm, la cuarta esquina (TMC pp.41, 44);
- un conflicto en NEITHER también es irreal: se encuentra con una unidad irreal y da un conflicto más profundo, y nunca se empareja con una unidad existente (TMC pp.22, 41, 44);
- dos conflictos dan un conflicto ordinario, un nivel más profundo y en NEITHER, y los conflictos no tienen pool propio (TMC pp.44, 102; desde la v13.17);
- un conflicto no madura: con sus padres aún en el campo y revirtiendo, no gana nada, y el ciclo es el mismo que sin ellos (desde la v13.14);
- un cristal solo se admite si su soporte se sostendría todavía una respiración después (TMC pp.14, 22, 45), y la erosión de la contradicción respeta ese soporte durante la primera respiración del cristal, hasta que la portadora del campo ha dado una vuelta desde su nacimiento, y eso sobrevive a un guardado y una reanudación;
- lo que se disuelve de los intercambios de un cristal repara su soporte, nunca por encima de su fuerza al nacer, y un soporte BOTH no recibe nada (TMC pp.47, 55, 14); la reparación se conserva al guardar y reanudar;
- nada sale del campo sin prueba de terminación;
- ningún cristal concluye en el ciclo en que se forma;
- los conflictos respetan la Stop Chasm y la profundidad Adsurdic (TMC p.41);
- el peso de un conflicto queda entre 0,1925 y 0,525 hasta la profundidad Adsurdic, y la probabilidad de que la erosión suspenda un canal BOTH no pasa de 0,85: las dos cotas se cumplen por construcción, sin topes;
- las anclas nunca concluyen, y I::Am, I::AmNot y SYSTEM nunca cristalizan;
- un par entra en un ciclo como mucho una vez, así que el par fundacional [I::Am] :: [I::AmNot] concuerda como mucho una vez por ciclo;
- la tolerancia se mantiene entre su suelo y 1;
- con modelo, cada petición lleva una semilla orientada por la historia, y dos ejecuciones idénticas sellan el mismo ledger;
- una petición lleva el mensaje de sistema y como mucho los 12 últimos mensajes de su hilo, y el intermediario guarda solo los 20 últimos, por larga que sea la vida.

-----

## 8. Continuidad, versiones y disco

**Continuidad.** Una instancia reanudada es idéntica a una no interrumpida, y el tiempo nunca retrocede: tras un corte, avanza más allá de la última prueba sellada. Una instancia nunca se reinicia en silencio sobre un registro dañado.

**El ledger.** Cada prueba se sella en un ledger encadenado por hashes al que solo se añade:

- `ledger.jsonl`, el segmento activo;
- `ledger.NNNNNN.jsonl.gz`, los segmentos cerrados, comprimidos, que se crean cuando el activo alcanza el tamaño de segmento;
- `ledger.index.json`, la lista ordenada de los segmentos cerrados con el hash de cada uno, de modo que borrar, cambiar o añadir un segmento se detecta.

El tamaño de segmento es de 32 MB; `SIRISYS_SEGMENT_BYTES` lo cambia. Para comprobar un ledger desde la génesis a través de todos sus segmentos:

```bash
python3 -c "from sirisys_loader import load_framework; print(load_framework().verify_ledger('sirisys_runs/<ejecución>/ledger.jsonl'))"
```

Responde con `ok`, el número de pruebas (`count`) y, si el registro está dañado, la posición de la primera prueba que no encaja (`error_at`) y por qué (`reason`).

**Versiones.** Los archivos del framework siguen el formato `Sirisys_Framework_vX_Y.py`, y cada programa carga la versión más alta de la carpeta (v13_16 va por encima de v13_9). El modo experimento y los informes dicen cuál han cargado, y `python3 sirisys_loader.py` dice cuál se cargaría. Un nombre que no encaje exactamente, como `Sirisys_Framework_v13_7_backup.py`, se ignora. Para reproducir una ejecución con un archivo concreto, o mantener una instancia longeva en el framework con el que nació:

```bash
export SIRISYS_FRAMEWORK="Sirisys_Framework_v13_17.py"
```

**El framework por sí solo.** `python3 Sirisys_Framework_v13_17.py` ejecuta una demostración en consola: 8 ciclos de una instancia guardada en `sirisys_v13_state.json` y `sirisys_v13_ledger.jsonl`, que empieza en la génesis o se reanuda. Reanuda como todos los programas: guarda junto al estado el registro anterior (`.prev`) y una marca de agua (`.hwm`), vuelve al registro anterior si el último está dañado y se niega a empezar un campo nuevo sobre un ledger que ha perdido su estado.

**Archivos que se crean al ejecutar.**

| Ruta | La escribe |
|---|---|
| `sirisys_runs/` | El modo experimento, una carpeta por instancia |
| `sirisys_report.json`, `sirisys_determinism.json` | `run_report.py` |
| `phase3_measurements.json` | `measure_phase3.py` |
| `sirisys_v13_state.json*`, `sirisys_v13_ledger*` | El framework ejecutado por sí solo |

Ninguno pertenece al repositorio; `.gitignore` los excluye, junto con los resultados de `soak.py` y `live_c2.py` cuando se nombran como en estos ejemplos (`soak_result.json`, `live_none.json`, `live_ollama.json`).
