# STRATA · SIRISYS v13.17 — Guía técnica

[English](../en/EN_SIRISYS_Guide_v13.md)

El manual de STRATA: qué hace cada archivo, cada modo y cada opción, y qué contiene cada resultado. El [README](README.md) presenta el proyecto, el [glosario](ES_SIRISYS_Concepts_v13.pdf) define los conceptos y sus fuentes, la [guía de Mac](ES_SIRISYS_Mac_Guide_v13.pdf) acompaña paso a paso a quien instala por primera vez, y el [dosier](ES_SIRISYS_Dossier_v13.pdf) dice qué de TMC está implementado y cómo.

Algunos nombres conservan las fases de desarrollo del proyecto: los criterios de autoajuste se adoptaron en la Fase 3 (de ahí `measure_phase3.py`).

## Contenido

1. [Archivos](#1-archivos)
2. [Instalación y modelos](#2-instalación-y-modelos)
3. [Modo experimento](#3-modo-experimento)
4. [El visualizador](#4-el-visualizador)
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
| `Sirisys_Server.py` | Modo experimento: ejecuta el campo y lo sirve al visualizador; también vuelve a vivir una ejecución grabada (§3.3) |
| `Sirisys_Visualizer.html` | El visualizador: la vida en curso, servida por el servidor, y las guardadas, que también se abren directamente en el navegador (§4) |
| `sirisys_view.py` | Lo que el visualizador enseña de una vida: lee el campo después de cada ciclo y lo graba (§4.6) |
| `reference_lives.py` | Escribe en el visualizador las vidas de control con que se leen sus cifras (§4.5) |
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
| `docs/en/EN_SIRISYS_Concepts_v13.pdf`, `docs/es/ES_SIRISYS_Concepts_v13.pdf` | Glosario técnico: cada concepto con su fuente y cómo lo implementa el código, y qué enseña el visualizador (inglés, español) |
| `docs/en/EN_SIRISYS_History_v13.md`, `docs/es/ES_SIRISYS_History_v13.md` | Historia de las versiones: qué cambió cada una y por qué, con las pruebas que lo decidieron (inglés, español) |
| `docs/en/EN_SIRISYS_Dossier_v13.pdf`, `docs/es/ES_SIRISYS_Dossier_v13.pdf` | Dosier de implementación: qué de TMC está implementado y cómo, qué se midió, y las paredes que el software no puede cruzar, con sus motivos (inglés, español) |
| `docs/images/` | La imagen del visualizador que llevan las portadas |
| `LICENSE` | PolyForm Noncommercial 1.0.0 |

-----

## 2. Instalación y modelos

Python 3.10 o superior en macOS, Linux o Windows con WSL.

```bash
python3 -m pip install -r requirements.txt
```

Instala `numpy` y `psutil` (el campo y sus perceptos reales: sin `psutil` la máquina no se puede percibir, así que el framework lo dice en lugar de leer valores fijos, y no arrancan el modo experimento con perceptos reales, `live_c2.py` ni `run_report.py --percepts live`), `fastapi`, `uvicorn` y `websockets` (el modo experimento) y `anthropic` (el backend de la API). En un Python gestionado por Homebrew, pip puede negarse con `externally-managed-environment`; en ese caso usa `python3 -m pip install --break-system-packages -r requirements.txt`, o un entorno virtual.

### Qué hace un modelo

El modelo es opcional y, desde la v13.5, no cambia la dinámica: traduce. El campo nombra lo que produce (las claves de los constructos son suyas) y, una vez por respiración, en el ciclo en que empieza, el I se acerca al Sombunal, con modelo o sin él. Con modelo, un intermediario pone nombres legibles a los emergentes y a los conflictos, narra el campo y formula como pregunta cada acercamiento al Sombunal. Lo que dice se guarda como etiqueta del constructo (`label`), que muestran la consola, el visualizador y los informes, y ninguna ley la lee: una vida con modelo sella el mismo ledger que sin él, y se reproduce desde su historia aunque el motor del modelo no sea determinista. Cada petición lleva una semilla derivada de la cabeza del ledger y de la propia petición. Los nombres se piden sin memoria: la petición lleva solo lo que se nombra (con las etiquetas de sus padres, que guarda el campo) y no queda en ningún historial, así que un nombre depende de lo que traduce y no de los nombres anteriores. La pregunta de cada acercamiento y la narración llevan un hilo: cada petición envía los 12 últimos mensajes de ese hilo, y el intermediario guarda los 20 últimos. Hasta la v13.4 los nombres del modelo eran las claves de los constructos y sus preguntas entraban en el campo como constructos.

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
- El modo experimento vigila igual: si la vigilancia salta, el motor detiene la vida una vez, y el visualizador y la terminal dicen por qué; Resume la reanuda.

-----

## 3. Modo experimento

Para calibrar y refinar: el campo cicla en el servidor y el navegador lo muestra.

```bash
python3 Sirisys_Server.py                       # perceptos de esta máquina, detenido: pulsa Begin en el navegador
python3 Sirisys_Server.py --play                # empieza a ciclar al arrancar
python3 Sirisys_Server.py --stream 0 --play     # flujo sintético 0: la misma ejecución cada vez
python3 Sirisys_Server.py --profile minimal     # sin narración ni percepto de la hora del día
python3 Sirisys_Server.py --replay last         # la última ejecución, vivida otra vez (§3.3)
```

Después abre `http://127.0.0.1:8000` (una repetición, `http://127.0.0.1:8001`). `Ctrl+C` en la terminal detiene el servidor y guarda la instancia.

| Opción | Efecto |
|---|---|
| `--play` | Empieza a ciclar al arrancar |
| `--stream N` | Flujo sintético de perceptos N en lugar de los de la máquina (`live`, por defecto; necesita `psutil`) |
| `--profile minimal` | Sin narración ni percepto de la hora del día: el campo solo percibe la máquina en la que corre (`standard` por defecto) |
| `--delay-ms N` | Pausa entre ciclos, en milisegundos (80 por defecto; ninguna en una repetición) |
| `--replay EJECUCIÓN` | Vuelve a vivir una ejecución grabada y compara su ledger: su carpeta en `sirisys_runs/`, `last`, la última, o un informe de `live_c2.py` (§3.3) |
| `--host` | Dirección en la que escucha (por defecto `127.0.0.1`: solo esta máquina). Las páginas de otros sitios abiertas en el mismo navegador no pueden darle órdenes |
| `--port` | Puerto web (8000 por defecto; 8001 para una repetición) |

**No hay semilla.** El framework no tiene generador pseudoaleatorio: cada elección se deriva de la cabeza del ledger y de la cuestión que se decide. Con `--stream N` y sin modelo, dos ejecuciones son idénticas; con `live`, las lecturas de la propia máquina hacen única cada ejecución.

**Carpetas de ejecución.** Cada arranque, y cada vida que se empieza desde el navegador, es una instancia nueva en su propia carpeta, `sirisys_runs/<fecha-hora>_<live|streamN>[_minimal]/`. Nada se sobrescribe.

| Archivo | Qué guarda | Cuándo se escribe |
|---|---|---|
| `ledger.jsonl` | Cada prueba (§8) | Según se sella |
| `percepts.jsonl` | Lo que percibió la instancia, para poder volver a vivirla (§3.3, §5) | En cada ciclo |
| `answers.jsonl` | Con modelo, lo que respondió | En cada ciclo |
| `view.json`, `view.NNNNNN.jsonl.gz` | La grabación: lo que el visualizador enseña de la vida, medio megabyte por cada 1000 ciclos (§4.6) | Cada 1000 ciclos, y al terminar |
| `state.json`, `criteria.json` | La instancia y sus criterios, tal como estén | Al terminar |

**Sin navegador.** El servidor puede quedarse ciclando sin ninguno abierto: mirar no cambia nada en el campo, y la grabación se hace igual. Puede haber cualquier número de navegadores mirando a la vez, cada uno por donde vaya.

### 3.1 Criterios

El servidor juzga la instancia con los criterios de autoajuste, medidos como `run_report.py` mide una ejecución (§5), y los lee cada 200 ciclos. El veredicto necesita 1000. Cuando la instancia termina, la lectura tal como esté va a `criteria.json`. Medir no cambia nada en el campo; su registro crece con la instancia, unos 100 bytes por ciclo.

### 3.2 Interfaz

Lo que usa el visualizador, descrito también al principio de `Sirisys_Server.py`:

| Ruta | Uso |
|---|---|
| `GET /` | El visualizador |
| `GET /api/status` | La instancia: ciclo, flujo, carpeta de la ejecución, ledger, modelo; en una repetición, cómo va |
| `GET /api/life` | La vida hasta ahora: su cabecera, su resumen y las palabras del modelo |
| `GET /api/life/<j>` | Sus ciclos, de mil en mil, comprimidos; el último tramo, hasta donde llegue |
| `GET /api/since/<ciclo>?run=<ejecución>` | Los mensajes de los ciclos posteriores a uno, donde el WebSocket está bloqueado |
| `GET /api/proofs/<id>` | Las últimas pruebas de un constructo del campo |
| `GET /api/runs`, `GET /api/runs/<ejecución>/<archivo>` | Las ejecuciones guardadas, y los archivos de una que lee una vista: no se puede pedir ningún otro archivo de la máquina |
| `POST /api/control/<acción>` | `play`, `pause`, `step`, `reset` con `{"stream": "live" \| N}` (no en una repetición), `speed` con `{"cycle_delay_ms": N}` |
| `WS /ws` | Primero el estado, y otra vez cuando el motor arranca o se detiene. Tras `{"action": "follow", "run": <ejecución>, "from": <ciclo>}`, el mensaje de cada ciclo posterior a ese, según se vive; `{"type": "stale"}` si ya no se guardan (se guardan los últimos 1000). Cualquier otro `{"action": ...}` es una orden, que se responde con un acuse |

### 3.3 Repetición de una ejecución

Para volver a ver una ejecución no hace falta repetirla: el visualizador abre su grabación. Una repetición la vuelve a *vivir*, desde lo que grabó, y dice si es la misma vida:

```bash
python3 Sirisys_Server.py --replay last                          # la última ejecución
python3 Sirisys_Server.py --replay sirisys_runs/<ejecución>      # una en concreto
python3 Sirisys_Server.py --replay live_ollama.json              # la vida de un informe de live_c2.py (§5)
```

y abre `http://127.0.0.1:8001`. El servidor da al campo los mismos perceptos y las respuestas del modelo tal como las dio y en su orden, sin preguntar a ningún modelo.

- **La comprobación.** Al terminar cada ciclo, su ledger se compara con el de la ejecución, prueba a prueba. Al acabar, el visualizador dice *replayed: the same ledger*, o el ciclo en que se aparta. En la máquina que la grabó debe ser el mismo; en otra plataforma la aritmética de coma flotante difiere, y se aparta en los primeros ciclos.
- **Lo que deja.** Nada, salvo en un caso: si la ejecución no tiene grabación, porque es anterior a que STRATA las hiciera, y el ledger es el mismo hasta el final, la repetición le deja una. Desde entonces se ve entera.
- **Un informe de `live_c2.py`** guarda los perceptos y las respuestas, pero de su ledger solo la cabeza, así que solo el final dice si es el mismo. Si lo es, la vida pasa a `sirisys_runs/`, con su ledger y su grabación; si no, no queda nada. Pide el framework que la vivió.
- **Junto a la ejecución en vivo.** Escucha en el puerto 8001, así que puede correr en una segunda terminal mientras el servidor sigue en el 8000.
- **Ejecuciones antiguas.** Una grabada antes de `answers.jsonl` se repite con el mismo ledger, pero sin etiquetas, narración ni preguntas. Una grabada antes de `percepts.jsonl` no se puede repetir.
- **Criterios.** En una repetición, el criterio de coste mide el tiempo de la propia repetición.

-----

## 4. El visualizador

`Sirisys_Visualizer.html` enseña una vida del campo: para verla, para estar en ella y para medirla. Es un solo archivo, sin librerías ni conexiones propias, y se abre de dos maneras:

- **Servido** por `Sirisys_Server.py`, enseña la vida en curso y las ejecuciones que guarda el servidor.
- **Como archivo**, con doble clic y sin servidor, abre las vidas que le des. No envía nada a ninguna parte.

Necesita un navegador de 2023 o posterior (Safari 16.4 o superior), con WebGL para Field e Inside; sin él, Life y Measures funcionan igual. La interfaz está en inglés; aquí se citan sus nombres tal como aparecen.

### 4.1 Las vidas

El nombre de arriba a la izquierda (o la tecla O) abre el panel de las vidas, *Lives*.

**La vida en curso.** La vista va con ella, *live*. Pausar, volver atrás o cambiar de vista no la detiene: es la vista la que se pausa, y un botón junto al nombre de la vida la devuelve al presente (*back to now*). Las órdenes que sí tocan la vida están aparte, en este panel: detenerla o reanudarla, vivir un ciclo, o empezar otra, con los perceptos de esta máquina o con un flujo sintético; la de ahora termina ahí, y queda guardada. Si el servidor deja de responder, la vista dice desde cuándo, y lo que ha llegado se puede seguir viendo.

**Las guardadas.** Lo que enseña cada una depende de lo que guarda:

| Lo que abres | Field e Inside | Life | Measures |
|---|---|---|---|
| Una ejecución con su grabación, de la lista del servidor o de su carpeta; o una vida guardada desde aquí, en un archivo | Todos los ciclos | Entera | Todas |
| `ledger.jsonl` y `state.json`, sin grabación | El último instante | Los cristales en carriles, y lo que exigía el campo | Todas menos el I en BOTH |
| Solo `ledger.jsonl` | — | Lo mismo | Lo mismo |
| Solo `state.json` | Ese instante | — | Un recuento |
| Un informe de `live_c2.py` | — | — | Los criterios, los cristales duraderos y las palabras |

Elige los archivos, elige la carpeta o suéltalos en cualquier parte: cada archivo se reconoce por lo que hay dentro, no por su nombre. Lo que una vida no trae se dice en su sitio, y nunca se dibuja como si se supiera.

**La cadena.** Al leer un ledger, la página rehace la cadena entera de pruebas, y dice que está entera o qué prueba falla. Una ejecución que se ve desde su grabación ofrece la misma comprobación en Measures, *Check its ledger*, que además lleva a la ficha de cada constructo sus pruebas.

### 4.2 Las cuatro vistas

La página tiene tres sitios, uno por pregunta. Arriba, **qué** se ve: la vida, su momento si está en curso, y la vista. En la escena, **cómo** se mira: la leyenda a la izquierda; el zoom y el encuadre, a la derecha. Abajo, **cuándo**: de suceso en suceso, de ciclo en ciclo, la velocidad y la línea de tiempo.

| Vista | Para qué |
|---|---|
| **Field**, el campo | Verlo entero, dentro de su límite |
| **Inside**, dentro | Ir en el lugar del I: la mirada acompaña su vuelta alrededor del centro, y su negativo está siempre al otro lado |
| **Life**, la vida | Ver cada cristal a lo largo de los ciclos, según las respiraciones que le quedan, sobre la tensión de lo que no ha cristalizado. Con otra vida elegida, las dos con el mismo eje |
| **Measures**, las cifras | Juzgar una vida, compararla y saber dónde mirar (§4.5) |

Bajo la escena, la línea de tiempo: en magenta, lo que el campo exige para cristalizar, ciclo a ciclo; debajo, una marca por cristal. Una vida empieza por su génesis, paso a paso, del [000] al [1].

### 4.3 Cómo se dibuja el campo

El framework no tiene espacio, solo tensiones. Dónde se dibuja un constructo es la lectura que hace de ellas la vista (una decisión de diseño, que se calcula en `sirisys_view.py`): **cuanto más fuerte es una concordancia, más cerca están sus dos constructos**, según «Distance is a function of concordancy strength between Apparents» (Understanding TMC p.44, una interpretación). La misma vida se dibuja siempre en los mismos sitios.

- **El medio** es un cuerpo elástico, una red que solo se ve donde algo la tensa (TMC pp.44, 51 y 55). No tiene ejes, solo dentro y fuera: nervios que salen del centro y anillos que los cruzan, como en la lámina de la Umbragiac Radialization (TMC p.51). Sus pieles no son las capas del campo. Todo se contrae y se expande con la respiración.
- **El centro** es del Sombunal, y ahí no se dibuja nada; tampoco lo cruza nada: lo que lo haría, lo rodea. El I y su negativo dan vueltas a su alrededor, una por respiración, siempre en lados opuestos (TMC pp.4, 14 y 27). Una vez por respiración, una luz sale del I hacia él y se apaga antes de llegar.
- **La fuerza**, en azul, es un toro alrededor del bucle del I, que sale y entra a la vez (TMC p.98).
- **El límite** es [1], el círculo con dieciséis marcas (TMC pp.8 y 78–81): una luz le da una vuelta por respiración, y cada cristal deja una marca ámbar en la fase en que se formó.
- **Un constructo** de [0] es una luz entre humo; de [1], la misma luz abierta; un cristal, un ámbar tallado (TMC p.70). Tiene más caras cuantas más veces ha sido operando, gira según su quiralidad y pierde luz con las respiraciones que le quedan; el que sostiene un BOTH no envejece, y brilla en blanco. El que concluye se vuelve su propio negativo y abre en el medio un hueco que se cierra.
- **Un conflicto** son dos frentes que se empujan y no se unen.
- **Una concordancia** tiene el color y el signo de su estado: TRUE + cian, FALSE − granate, BOTH ± blanco, NEITHER ○ gris. Un BOTH se llena desde sus dos extremos hacia el centro según se acerca al cuanto en que se cierra; entonces va la mitad a cada extremo.
- **Los Zero Points** no se dibujan: son contenedores y medida, no constructos del campo.

La leyenda (**Legend**, L) nombra cada cosa y cuenta cuántas hay en el ciclo que se mira; al pulsar una, se queda sola en la escena.

### 4.4 Manejo

Arrastra para girar, usa la rueda o el pellizco para acercar, pulsa un constructo para elegirlo. Su ficha dice qué es, el estado que sostiene, la tensión que lleva frente a lo que le pide su capa o, en un cristal, las respiraciones que le quedan, cuántas veces ha sido operando y qué ha dado; sus concordancias, de la más fuerte a la más débil; sus padres; y botones para verlo nacer, cristalizar o concluir. La línea bajo la escena cuenta el último cristal o la última conclusión, y las flechas exteriores de los mandos van de suceso en suceso.

| Tecla | Acción |
|---|---|
| Espacio | Pausa la vista, o la deja seguir |
| ← → | Un ciclo atrás o adelante; con Mayús, una respiración |
| W A S D | Girar |
| + − | Acercar y alejar; 0, volver al encuadre |
| 1 2 3 4 | Field, Inside, Life, Measures |
| Q E | El suceso anterior, el siguiente |
| N | El siguiente cristal (Mayús+N, el anterior) |
| / | Buscar un cristal por su nombre o su clave |
| O | Las vidas |
| F | Pantalla completa |
| Esc | Soltar: los paneles, el constructo elegido, lo que aísla la leyenda, la pantalla completa |
| L | La leyenda |
| ? | Las teclas y los gestos; al pie, *Measure the frame rate*, que mide la fluidez |

Con modelo, lo que el I pregunta al acercarse al Sombunal aparece bajo el campo durante unos ciclos, y los constructos van por los nombres que les dio; la clave del campo queda en la ficha.

### 4.5 Las cifras

Una cifra suelta no dice nada. Cada una se lee frente a **24 vidas de control** sin modelo, del mismo perfil y la misma versión, cortadas donde acaba la vida que se mira; la franja es lo habitual, donde están nueve de cada diez. Las escribe en la página `reference_lives.py`, que se vuelve a ejecutar con una versión que cambie la dinámica (una media hora).

| Pregunta | Qué la responde |
|---|---|
| ¿Es una vida corriente? (*Is it an ordinary life?*) | Nueve medidas frente a las vidas de control: cristales duraderos, su media vida, la tolerancia, la población, los conflictos, las generaciones, el I en BOTH, la fase en que se forman los cristales y los ciclos de tolerancia baja |
| ¿Se mantiene? (*Does it last?*) | Desde 2000 ciclos, los cristales duraderos de cada 1000; desde 10 000, los tres últimos millares frente a los tres anteriores |
| ¿Se sostiene? (*Does it hold?*) | Los criterios de autoajuste (§3.1), con sus límites. Por debajo de 1000 ciclos, un recuento y ningún veredicto |
| ¿Cuánto viven sus cristales? | Su supervivencia (Kaplan–Meier: el que sigue vivo cuenta solo hasta donde se le ha visto), y adónde ha llevado el Halo of Umbrage lo que se disolvió |
| ¿Cuándo se forman? | Por octavos de la respiración, frente a lo que el campo pasa en cada uno |
| ¿Qué hay en este ciclo? | Un recuento del ciclo que se mira |
| Dónde mirar primero | Hasta once momentos, cada uno a un toque: el primer cristal, la sequía más larga, el primer conflicto… |
| Sus cristales | La lista entera, con buscador |
| ¿Qué dijo el modelo? | Sus preguntas y su narración, enteras |
| ¿De dónde viene? | Versión, máquina, perceptos, pruebas y cabeza, y la comprobación de la cadena |

Las tablas se copian a una hoja de cálculo, y una vida con su grabación se guarda en un archivo, que se abre en la misma página en cualquier máquina. Dos vidas sueltas no prueban una diferencia, y la página lo dice cuando las compara.

### 4.6 La grabación

`sirisys_view.py` lee el campo después de cada ciclo, no sella ninguna prueba y no cambia nada: una vida servida y grabada sella el mismo ledger que el ciclo solo. `view.json` guarda la cabecera, un resumen de toda la vida (cada cristal; y de cada ciclo la tolerancia, la respiración, la población y lo que sostiene el I) y las palabras del modelo; cada `view.NNNNNN.jsonl.gz`, 1000 ciclos: los constructos que hubo en ellos y después una fila por ciclo. Un corte pierde como mucho el último millar de la grabación, y nada del ledger. El formato está descrito al principio del módulo.

La grabación es derivada: el registro de la vida es el ledger, y la grabación se puede rehacer, en la máquina que la vivió, con una repetición (§3.3).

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

**Los criterios.** Cada ejecución se juzga con los criterios de autoajuste (`sirisys_measures.LifeCriteria`, el mismo código que usan `measure_phase3.py`, `live_c2.py` y el servidor):

- cristales duraderos (una vida de al menos una respiración) en cada ventana completa de 1000 ciclos;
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

$D_w$ son los cristales nacidos en la ventana $w$ de 1000 ciclos que viven al menos $B$ ciclos; $F$, los que concluyen antes de $B$ ciclos, y $A$, todas las cristalizaciones de la vida (sin los Zero Points, que son cristales antes de su primer ciclo); $C$, la población de cada ciclo (con menos de 2000 ciclos, la segunda mitad frente a la primera); $t$, el tiempo de un ciclo sin el del modelo; $E^{(3)}$, la energía de los tres constructos más energéticos, muestreada cada 100 ciclos. Con menos de 1000 ciclos no hay veredicto.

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

**Repetición.** `--replay ARCHIVO` da al campo, ciclo a ciclo, los perceptos que grabó otra vida, con toda su precisión, en lugar de leer la máquina; no necesita `psutil`. ARCHIVO es un informe de `live_c2.py` o el `percepts.jsonl` de una carpeta de ejecución del modo experimento (la cabeza del ledger con la que comparar sale del `state.json` de al lado). Sin modelo, una vida repetida sella el mismo ledger que la vida que repite (`ledger_head`, que toda ejecución registra), y lo dice cuando la repite entera. Con modelo, una vida con el modelo obtiene un control por pares: los mismos perceptos reales, sin el modelo. Para *ver* la vida de un informe, dáselo a la repetición del servidor (§3.3).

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
python3 tests/run_all.py                # una línea por suite y después TOTAL: 175/175 passed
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
| `test_tools.py` | Todo lo que rodea al campo: el motor del experimento, los backends del modelo, los perfiles, la capa web, la vigilancia del modelo, la repetición de una ejecución, `run_report.py` (cada una de sus comprobaciones de integridad frente a un mutante), `live_c2.py`, `soak.py` y `measure_phase3.py`, lo que se da al visualizador de una vida (los sitios, las fuerzas, las operaciones, la grabación), los nombres y constantes que comparte con el framework, sus vidas de control y, donde esté instalado Node.js, su lector del ledger (sin él, una comprobación menos) |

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
