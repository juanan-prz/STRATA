# STRATA

**S**IRISYS · **T**etralemma · **R**ecursive · **A**rchitecture · **T**opology · **A**nalysis

[English](../../README.md)

Una interpretación en software del sistema ontológico recursivo SIRISYS: un campo de constructos que evoluciona ciclo a ciclo mediante operaciones de concordancia y colapso cúsico, y sube por cuatro capas ontológicas, con cada evento sellado en un registro irreversible encadenado por hashes.

STRATA es un proyecto independiente, no una obra oficial de SIRISYS. Sigue como fuente primaria *Pre of Then: The Material Constructs* (TMC), junto con otros materiales y documentación confidenciales, y la cabecera del framework etiqueta cada cita por su nivel de fuente: primaria, interpretativa o decisión de diseño.

Autor: Juan A. Pérez-Gómez.

![El visualizador: el campo como un cuerpo elástico dentro de su límite, los cristales en ámbar, el I y su negativo alrededor de un centro donde no se dibuja nada](../images/visualizer.png)

*Una vida con el flujo sintético 0, sin modelo. Cuanto más fuerte es una concordancia, más cerca están sus dos constructos; la red es el medio, donde se tensa; el círculo es el límite, [1]. En el centro, el sitio del Sombunal, no se dibuja nada.*

-----

## Documentación

| Documento | English | Español |
|---|---|---|
| Guía técnica: cada archivo, modo, opción y resultado | [EN_SIRISYS_Guide_v13.md](../en/EN_SIRISYS_Guide_v13.md) | [ES_SIRISYS_Guide_v13.md](ES_SIRISYS_Guide_v13.md) |
| Guía de Mac: instalación y primeros experimentos, paso a paso, para quien nunca ha usado la Terminal | [EN_SIRISYS_Mac_Guide_v13.pdf](../en/EN_SIRISYS_Mac_Guide_v13.pdf) | [ES_SIRISYS_Mac_Guide_v13.pdf](ES_SIRISYS_Mac_Guide_v13.pdf) |
| Glosario técnico: cada concepto con su fuente y cómo lo implementa el código, y qué enseña el visualizador | [EN_SIRISYS_Concepts_v13.pdf](../en/EN_SIRISYS_Concepts_v13.pdf) | [ES_SIRISYS_Concepts_v13.pdf](ES_SIRISYS_Concepts_v13.pdf) |
| Historia de las versiones: qué cambió cada una y por qué, con las pruebas que lo decidieron | [EN_SIRISYS_History_v13.md](../en/EN_SIRISYS_History_v13.md) | [ES_SIRISYS_History_v13.md](ES_SIRISYS_History_v13.md) |
| Dosier de implementación: qué de TMC está implementado y cómo, qué se midió, y las paredes que el software no puede cruzar, con sus motivos | [EN_SIRISYS_Dossier_v13.pdf](../en/EN_SIRISYS_Dossier_v13.pdf) | [ES_SIRISYS_Dossier_v13.pdf](ES_SIRISYS_Dossier_v13.pdf) |

El código es el framework (`Sirisys_Framework_v13_17.py`), un servidor de experimentos, un visualizador en el navegador para la vida en curso y las guardadas, herramientas para ejecuciones medidas y sus pruebas (en `tests/`); la documentación está en `docs/`, en inglés y en español. La guía técnica describe cada archivo.

-----

## Inicio rápido

Python 3.10 o superior en macOS, Linux o Windows con WSL.

```bash
python3 -m pip install -r requirements.txt
python3 tests/run_all.py                   # las cinco suites de pruebas, un minuto: todas las comprobaciones deben pasar
python3 Sirisys_Server.py --play           # modo experimento, con los perceptos de esta máquina
```

Abre `http://127.0.0.1:8000` para ver el campo, entrar en él, ver su vida entera o leer sus cifras junto a 24 vidas de control. `Ctrl+C` en la terminal detiene el servidor y guarda la vida en `sirisys_runs/`, con su grabación: se puede volver a ver cualquiera de sus ciclos, desde la lista de vidas con el servidor en marcha, o abriendo `Sirisys_Visualizer.html` y dándole la carpeta de la vida. `python3 Sirisys_Server.py --replay last` la vuelve a vivir y dice si sella el mismo ledger.

```bash
python3 run_report.py --cycles 20 --seeds 1 --backend none    # una ejecución medida corta, sin modelo
```

**El modelo es opcional, y traduce.** El campo nombra lo que produce, y una vez por respiración, en el ciclo en que empieza, el I se acerca al Sombunal, con modelo o sin él. Con modelo, el modelo pone nombres legibles a los emergentes y a los conflictos, narra el campo y formula como pregunta cada acercamiento al Sombunal; lo que dice se guarda como etiquetas que ninguna ley lee, así que una vida con modelo sella el mismo ledger que sin él. Hay dos backends: Ollama, local (nada sale de la máquina), y la API de Anthropic, cuya clave va solo en la sesión de la terminal (`export ANTHROPIC_API_KEY=...`), nunca en un archivo. La sección 2 de la guía técnica explica los dos, y la vigilancia que detiene una ejecución cuyo modelo falla.

-----

## Conceptos básicos

**Capas.** Los constructos viven en cuatro capas: `NULL_00` (solo la ocupa el ancla de origen), `UMBRA_0` (donde nacen los perceptos, los acercamientos al Sombunal, los conflictos y los productos `TRUE` y `NEITHER`), `UNIT_1` (unidades activas, candidatas a cristalizar; aquí nacen los productos `BOTH`, que son la mayoría) y `APPARENT` (cristales). Un constructo sube de capa por colapso cúsico cuando la tensión que le llega (el peso de sus aristas entrantes, envejecido por el reloj, más el intercambio que ha acumulado) alcanza el umbral de su capa, que la respiración y la tolerancia del propio campo rebajan:

```math
T_n = \sum_{e \to n} w_e\, e^{-0{,}08\,\Delta_e} + B_n \;\ge\; \theta \cdot \lambda \cdot (1 - 0{,}35\,\kappa)
```

con $\theta = 0{,}396$ para subir a `UNIT_1` y $0{,}88$ para cristalizar, $\lambda$ la tolerancia y $\kappa$ la contracción de la respiración. Un Apparent es incontrovertible.

**Tetralema.** Cada relación tiene uno de cuatro estados, que TMC escribe como el par (es, no es): `TRUE` (1, 0), `FALSE` (0, 1), `BOTH` (1, 1) y `NEITHER` (0, 0). Lo que conserva su «es», `TRUE` o `BOTH`, es existente, y solo cristaliza una unidad cuyo estado dominante es existente. Un `BOTH` sostenido alimenta la formación de constructos nuevos y se cierra en `TRUE` cuando ha intercambiado recursión suficiente. Las unidades en `NEITHER`, conflictos incluidos, solo se encuentran entre sí: `NEITHER×NEITHER` materializa un conflicto (más profundo si participa un conflicto, hasta un límite de profundidad) o, pasado un límite por ciclo, la cuarta esquina misma: ninguna combinación es un callejón sin salida.

**Concordancia.** El operador `[::]` combina dos constructos en un tercero y registra el evento como prueba. El estado del tercero es el join de los pares (es, no es) de los operandos, $x :: y = (a_x \lor a_y,\ b_x \lor b_y)$. Dos combinaciones quedan fuera: `NEITHER×NEITHER`, la reversión, y el bucle del yo, `[I::Am] :: [I::AmNot]`, que da `NEITHER`, el [00] (TMC p.16). Con quiralidad opuesta, el operando más antiguo orienta el resultado, así que `x::y ≠ y::x`.

**Intercambio.** Un canal `BOTH` de peso $w$ que lleva $a$ ciclos en `BOTH` se cierra cuando $w \cdot a \ge 12$, el cuanto de intercambio: cada extremo acumula un [Ꮙ], media unidad (Half to Each), y el canal queda en `TRUE`, existente. Cada canal late con su propio escape, y lo que lleva uno nunca lo pone a cero otro.

**Cristales.** Un cristal se sostiene mientras se sostiene alguna arista que llega a él, su soporte. Su soporte envejece en el reloj lento de las respiraciones: una arista de peso $w$ lo sostiene mientras $w \cdot e^{-0{,}08 (\beta - h)} \ge 0{,}10$, con $\beta$ las respiraciones que ha vivido la arista y $h$ las que le ha reparado el Halo; una arista `BOTH` no envejece y sostiene mientras $w \ge 0{,}45$. Un cristal solo se admite si su soporte se sostendría todavía una respiración después, así que los cristales son duraderos, no inmortales.

**Sin azar.** El framework no tiene generador pseudoaleatorio. Cada elección se deriva de la cabeza del ledger (toda la historia irreversible) y de la cuestión que se decide: la misma historia reproduce la misma ejecución, y una historia distinta elige de otra manera.

**Respiración.** Una única respiración de todo el campo alterna contracción (favorece la cristalización) y expansión (favorece la generación). La mitad hacia fuera avanza al ritmo base, $2\pi/24$ por ciclo; la mitad hacia dentro, al ritmo de los cierres del campo, $k_t$, frente a su media móvil $\bar k_t$, así que la respiración dura lo que el campo la hace durar (unos 25,5 ciclos):

```math
\Delta\varphi_t = \frac{2\pi}{24}\,\mathrm{clip}\!\Big(\frac{k_t}{\bar k_t},\ 0{,}5,\ 1{,}5\Big)
```

Una vez por respiración, el campo ajusta su propia tolerancia para que los cristales formados sigan a los cristales concluidos. El I se acerca al Sombunal una vez por respiración, en el ciclo en que empieza, en plena expansión: el acercamiento sigue el reloj del campo, la respiración «from which the linear local times are resolved» (TMC p.45), y no una cuenta de ciclos. Su arista desde el I es `NEITHER`, una Tensin que nunca se convierte, y pesa un [Ꮙ], media unidad. Mientras vive, cuenta en el peso medio del I: con $n$ aristas más de peso medio $m$,

```math
m' = m - \frac{m - 0{,}5}{n + 1},
```

y los productos del I nacen más débiles. Ese es el límite a la profundidad de recursión que deja el intento (TMC p.14).

**Integridad.** Cada prueba se sella en un ledger encadenado por hashes al que solo se añade, guardado en segmentos comprimidos con un índice de hashes. El tiempo nunca retrocede, una instancia reanudada es igual a una no interrumpida, y cualquier edición, borrado o reordenación posterior del registro se detecta. Nada desaparece en silencio: un constructo que concluye deja una prueba de terminación.

El glosario define cada término con su fuente y da cada ley del campo como fórmula.

-----

## Estado

**El framework está cerrado en la v13.17.** Cada afirmación operativa de TMC está implementada, descartada con su motivo o en una pared que el software no puede cruzar; el [dosier](ES_SIRISYS_Dossier_v13.pdf) las recoge una a una. Sin texto nuevo no se ampliará.

- **El campo se sostiene.** Con perceptos sintéticos y sin modelo cumple sus criterios de autoajuste: cristales duraderos en cada ventana de 1000 ciclos, poco parpadeo, una población que no crece, un coste del ciclo plano y una energía acotada; en una vida larga, además, su memoria se mantiene plana. Con los perceptos reales de una máquina se sostiene en vidas de 10 000 ciclos.
- **Cada cambio se probó antes de adoptarlo.** Desde la v13.6, cada cambio de la dinámica lo decidió una prueba pre-registrada con flujos sintéticos nuevos y perceptos reales. La [historia de las versiones](ES_SIRISYS_History_v13.md) los da todos, con sus cifras.
- **Se comprueba en una segunda máquina**, un Mac con un modelo local. La v13.16 pasó allí el control, una sonda en la que el modelo real deja el ledger como está y una vida de 10 000 ciclos con los perceptos reales de la máquina. La v13.17 aún no se ha ejecutado allí.
- **El código se comprueba a sí mismo.** Las cinco suites de pruebas pasan (175 comprobaciones), y cada informe medido abre con 32 comprobaciones de integridad, cada una demostrada fallando sobre un framework sin su mecanismo.

STRATA no afirma emergencia ni conciencia: sus reglas prohíben esas palabras sin una medida frente a un modelo nulo, y ninguna medida las respalda.

-----

## Preguntas abiertas

- La cabecera del framework recoge las paredes: sustrato (digital, no analógico), autosostenimiento, agencia, y relaciones frente a eventos.
- El apartado 9 del dosier plantea ocho preguntas, los puntos en que un texto nuevo decidiría lo que TMC deja abierto.
- Lo que deja el acercamiento al Sombunal está medido, en una prueba pre-registrada: un límite a la profundidad de recursión de lo que produce el campo, el «Null Recursion Apparent Limit» de TMC p.14, no más cristales. Su momento dentro de la respiración es una decisión de diseño; el estado y el peso de su arista se apoyan en una lectura de TMC pp.25–26, y el peso fija hasta dónde llega el límite.

-----

## Licencia

Copyright © 2026 Juan A. Pérez-Gómez. PolyForm Noncommercial 1.0.0: ver [LICENSE](../../LICENSE). El texto de la licencia está en inglés, y solo ese texto es vinculante.
