# STRATA

**S**IRISYS · **T**etralemma · **R**ecursive · **A**rchitecture · **T**opology · **A**nalysis

[English](README.md)

Una interpretación en software del sistema ontológico recursivo SIRISYS: un campo de constructos que evoluciona ciclo a ciclo mediante operaciones de concordancia, colapso cúsico y emergencia estratificada a través de cuatro capas ontológicas, con cada evento sellado en un registro irreversible encadenado por hashes.

STRATA es un proyecto independiente, no una obra oficial de SIRISYS. Sigue como fuente primaria *Pre of Then: The Material Constructs* (TMC), junto con otros materiales y documentación confidenciales, y la cabecera del framework etiqueta cada cita por su nivel de fuente: primaria, interpretativa o decisión de diseño.

Autor: Juan A. Pérez-Gómez.

-----

## Documentación

| Documento | English | Español |
|---|---|---|
| Guía técnica: cada archivo, modo, opción y resultado | [EN_SIRISYS_Guide_v13.md](EN_SIRISYS_Guide_v13.md) | [ES_SIRISYS_Guide_v13.md](ES_SIRISYS_Guide_v13.md) |
| Guía de Mac: instalación y primeros experimentos, paso a paso, para quien nunca ha usado la Terminal | [EN_SIRISYS_Mac_Guide_v13.pdf](EN_SIRISYS_Mac_Guide_v13.pdf) | [ES_SIRISYS_Mac_Guide_v13.pdf](ES_SIRISYS_Mac_Guide_v13.pdf) |
| Glosario técnico: cada concepto con su fuente y cómo lo implementa el código, y cada contador que muestran las vistas | [EN_SIRISYS_Concepts_v13.pdf](EN_SIRISYS_Concepts_v13.pdf) | [ES_SIRISYS_Concepts_v13.pdf](ES_SIRISYS_Concepts_v13.pdf) |

El código es el framework (`Sirisys_Framework_v13_17.py`), un servidor de experimentos con una vista en vivo en el navegador, un inspector de instancias guardadas, herramientas para ejecuciones medidas y cinco conjuntos de pruebas. La guía técnica describe cada archivo.

-----

## Inicio rápido

Python 3.10 o superior en macOS, Linux o Windows con WSL.

```bash
python3 -m pip install -r requirements.txt
python3 test_sirisys.py                    # integridad, determinismo, memoria acotada: todas las comprobaciones deben pasar
python3 Sirisys_Server.py --play           # modo experimento, con los perceptos de esta máquina
```

Abre `http://127.0.0.1:8000` para ver el campo. `Ctrl+C` en la terminal detiene el servidor y guarda la instancia en `sirisys_runs/`; para examinarla después, abre su `state.json` con `Sirisys_Static_Visualizer.html`, o vuelve a ver la ejecución entera, con fluidez, con `python3 Sirisys_Server.py --replay last` en `http://127.0.0.1:8001`.

```bash
python3 run_report.py --cycles 20 --seeds 1 --backend none    # una ejecución medida corta, sin modelo
```

**El modelo es opcional, y traduce.** El campo nombra lo que produce, y una vez por respiración, en el ciclo en que empieza, el I se acerca al Sombunal, con modelo o sin él. Con modelo, el modelo pone nombres legibles a los emergentes y a los conflictos, narra el campo y formula como pregunta cada acercamiento al Sombunal; lo que dice se guarda como etiquetas que ninguna ley lee, así que una vida con modelo sella el mismo ledger que sin él. Hay dos backends: Ollama, local (nada sale de la máquina), y la API de Anthropic, cuya clave va solo en la sesión de la terminal (`export ANTHROPIC_API_KEY=...`), nunca en un archivo. La sección 2 de la guía técnica explica los dos, y la vigilancia que detiene una ejecución cuyo modelo falla.

-----

## Conceptos básicos

**Capas.** Los constructos viven en cuatro capas: `NULL_00` (solo la ocupa el ancla de origen), `UMBRA_0` (donde nacen los perceptos, los acercamientos al Sombunal, los conflictos y la mayoría de los productos), `UNIT_1` (unidades activas, candidatas a cristalizar; aquí nace un producto `BOTH`) y `APPARENT` (cristales). Un constructo sube de capa por colapso cúsico cuando la tensión que le llega (el peso de sus aristas entrantes, envejecido por el reloj, más el intercambio que ha acumulado) alcanza el umbral de su capa, que la respiración y la tolerancia del propio campo rebajan:

$$T_n = \sum_{e \to n} w_e\, e^{-0{,}08\,\Delta_e} + B_n \;\ge\; \theta \cdot \lambda \cdot (1 - 0{,}35\,\kappa)$$

con $\theta = 0{,}396$ para subir a `UNIT_1` y $0{,}88$ para cristalizar, $\lambda$ la tolerancia y $\kappa$ la contracción de la respiración. Un Apparent es incontrovertible.

**Tetralema.** Cada relación tiene uno de cuatro estados, que TMC escribe como el par (es, no es): `TRUE` (1, 0), `FALSE` (0, 1), `BOTH` (1, 1) y `NEITHER` (0, 0). Lo que conserva su «es», `TRUE` o `BOTH`, es existente, y solo cristaliza una unidad cuyo estado dominante es existente. Un `BOTH` sostenido impulsa la emergencia y se cierra en `TRUE` cuando ha intercambiado recursión suficiente. Las unidades en `NEITHER`, conflictos incluidos, solo se encuentran entre sí: `NEITHER×NEITHER` materializa un conflicto (más profundo si participa un conflicto, hasta un límite de profundidad) o, pasado un límite por ciclo, la cuarta esquina misma: ninguna combinación es un callejón sin salida.

**Concordancia.** El operador `[::]` combina dos constructos en un tercero y registra el evento como prueba. El estado del tercero es el join de los pares (es, no es) de los operandos, $x :: y = (a_x \lor a_y,\ b_x \lor b_y)$. Dos combinaciones quedan fuera: `NEITHER×NEITHER`, la reversión, y el bucle del yo, `[I::Am] :: [I::AmNot]`, que da `NEITHER`, el [00] (TMC p.16). Con quiralidad opuesta, el operando más antiguo orienta el resultado, así que `x::y ≠ y::x`.

**Intercambio.** Un canal `BOTH` de peso $w$ que lleva $a$ ciclos en `BOTH` se cierra cuando $w\,a \ge 12$, el cuanto de intercambio: cada extremo acumula un [Ꮙ], media unidad (Half to Each), y el canal queda en `TRUE`, existente. Cada canal late con su propio escape, y lo que lleva uno nunca lo pone a cero otro.

**Cristales.** Un cristal se sostiene mientras se sostiene alguna arista que llega a él, su soporte. Su soporte envejece en el reloj lento de las respiraciones: una arista de peso $w$ lo sostiene mientras $w\,e^{-0{,}08\,(\beta - h)} \ge 0{,}10$, con $\beta$ las respiraciones que ha vivido la arista y $h$ las que le ha reparado el Halo; una arista `BOTH` no envejece y sostiene mientras $w \ge 0{,}45$. Un cristal solo se admite si su soporte se sostendría todavía una respiración después, así que los cristales son duraderos, no inmortales.

**Sin azar.** El framework no tiene generador pseudoaleatorio. Cada elección se deriva de la cabeza del ledger (toda la historia irreversible) y de la cuestión que se decide: la misma historia reproduce la misma ejecución, y historias distintas nunca eligen igual.

**Respiración.** Una única respiración de todo el campo alterna contracción (favorece la cristalización) y expansión (favorece la generación). La mitad hacia fuera avanza al ritmo base, $2\pi/24$ por ciclo; la mitad hacia dentro, al ritmo de los cierres del campo, $k_t$, frente a su media móvil $\bar k_t$, así que la respiración dura lo que el campo la hace durar (unos 25,5 ciclos):

$$\Delta\varphi_t = \frac{2\pi}{24}\,\operatorname{clip}\!\Big(\frac{k_t}{\bar k_t},\ 0{,}5,\ 1{,}5\Big)$$

Una vez por respiración, el campo ajusta su propia tolerancia para que los cristales formados sigan a los cristales concluidos. El I se acerca al Sombunal una vez por respiración, en el ciclo en que empieza, en plena expansión: el acercamiento sigue el reloj del campo, la respiración «from which the linear local times are resolved» (TMC p.45), y no una cuenta de ciclos.

**Integridad.** Cada prueba se sella en un ledger encadenado por hashes al que solo se añade, guardado en segmentos comprimidos con un índice de hashes. El tiempo nunca retrocede, una instancia reanudada es igual a una no interrumpida, y cualquier edición, borrado o reordenación posterior del registro se detecta. Nada desaparece en silencio: un constructo que concluye deja una prueba de terminación.

El glosario define cada término con su fuente y da cada ley del campo como fórmula.

-----

## Estado

Proyecto de investigación en desarrollo activo. El framework vigente es la v13.17.

- Con perceptos sintéticos y sin modelo, el campo cumple sus criterios de autoajuste: cristales duraderos en cada ventana de 1000 ciclos, poco parpadeo, una población que no crece, un coste del ciclo plano y una energía acotada; en una vida larga, además, su memoria se mantiene plana. Con los perceptos reales de una máquina se sostiene en vidas de 10 000 ciclos.
- Cada cambio de la dinámica lo decide una prueba pre-registrada con flujos sintéticos nuevos y perceptos reales, y cada versión que cambia la dinámica se ejecuta después otra vez en la máquina de ejecución, un Mac con un modelo local. La v13.16 pasó allí: el control, una sonda en la que el modelo real deja el ledger como está y una vida de 10 000 ciclos con los perceptos reales de la máquina. La v13.17 aún no se ha ejecutado allí.
- Las cinco suites de pruebas pasan, y el informe abre con 30 comprobaciones de integridad, cada una demostrada fallando sobre un framework sin su mecanismo.

-----

## Qué cambió cada versión

De la más antigua a la más reciente.

- Con un modelo local (llama3.1, v13.4), el campo cumplió sus criterios, y el sentido de lo que decía el modelo no cambió la dinámica de forma medible. Desde la v13.5 el modelo solo traduce: sus nombres son etiquetas, y el acercamiento al Sombunal es una ley del campo. En un Mac, con la v13.5 y perceptos reales, el campo cumplió sus criterios durante 10 000 ciclos, y una vida con el modelo (363 llamadas), repetida sin él, selló el mismo ledger.
- Desde la v13.6, un cristal retiene como mucho la tensión de su propio compromiso, también la que acumuló antes de comprometerse. Hasta entonces, un constructo que acumulaba intercambios antes de cristalizar podía retener hasta unos dos cuantos de intercambio (24,8, frente a un compromiso de 0,88) y transmitir decenas de veces lo que cualquier otro cristal, solo por el orden de los pasos. En una prueba pre-registrada, con flujos sintéticos nuevos y perceptos reales, el campo mantuvo sus criterios y parpadeó menos, con un 9 % menos de cristales duraderos en vidas largas.
- Desde la v13.7, un canal BOTH que se cierra intercambia una unidad, la mitad a cada extremo: «Half to Each» (TMC pp.110 y 114), con la unidad del evento, [Ꮠ] (p.24), y «[Ꮠ] = [2Ꮙ]» (p.26). Hasta entonces cada extremo acumulaba el peso del canal por su edad, 12 o más, frente a los umbrales que un constructo debe alcanzar para subir de capa, 0,396 y 0,88: por encima de 0,75, más o menos, la cantidad no cambiaba nada, y el 96 % del intercambio no lo retenía nadie. Ahora se retiene el 40 %. En una prueba de no inferioridad pre-registrada, con flujos sintéticos nuevos y perceptos reales, el campo mantuvo sus criterios, con un 1,5 % menos de cristales duraderos en vidas largas (dentro del ruido) y una génesis más costosa (un 9 % menos en los primeros 1000 ciclos).
- Desde la v13.9, dos cambios, cada uno probado con su propio pre-registro y datos nuevos. **La admisión por una respiración:** un cristal solo se admite si su soporte se sostendría todavía una respiración después, el pulso del reloj en que envejece: «all [Apparents] must be [Existents]» (TMC p.22), y el progreso se mide en «Quantifiable Nonreversible Apparents» (p.14). Hasta entonces, un soporte admitido al borde de la existencia concluía en la respiración siguiente; era todo el parpadeo posterior a la génesis en las vidas largas (89 cristales en 20 vidas), y bajó a 1, con los mismos cristales duraderos y vivos. **El Halo hacia el Aparente:** el Halo of Umbrage lleva el tensate «ONLY toward the [00] Marenth Apparent» (p.47), y lo que se disuelve de los intercambios de un cristal ahora lo presiona «from all sides towards their EXACT center» (p.55): repara su soporte, nunca por encima de su fuerza al nacer («You may repair that broken window to a flawless state. You may not restore it to its previous state», p.14). Con perceptos reales hay un 20 % más de cristales vivos, y la vida de un cristal pasa a depender de cuánto participa en los intercambios (ρ de Spearman +0,21, frente a casi 0 antes y −0,24 cuando el soporte solo envejece más despacio). Probado solo sobre la v13.7, este segundo cambio duplicaba el parpadeo de las vidas largas sintéticas; la causa era la admisión al borde, y sobre la nueva admisión ya no lo hace.
- Desde la v13.10, cada canal BOTH late con su propio escape (TMC p.24: «the escapement generates pulses against a tensated oscillator»). Cuando un canal se cierra y se rearma, un hermano que sigue en BOTH conserva lo que lleva intercambiado: «There can be no leftovers not accounted for» (p.59). Hasta entonces, el rearme ponía a cero la edad del hermano, y entre un tercio y más de la mitad de la recursión que pasaba por los canales de las anclas se perdía sin contar; algunos canales no se cerraban nunca y sostenían su cristal sin latir. Ahora todo cristal que un canal BOTH sostiene se replica en cada latido, y eso es lo que TMC llama un orden más alto: «The higher the replicability of an apparent, the higher the order of that apparent» (p.70). En una prueba pre-registrada de no inferioridad, con flujos sintéticos nuevos y perceptos reales, el campo mantuvo sus criterios, con un 5 % menos de cristales vivos en las vidas largas (un 6,5 % con perceptos reales), dos o tres cristales más sostenidos por las anclas y el I::Am más tiempo en BOTH.
- Desde la v13.11 solo cristaliza lo existente. TMC escribe el tetralema con dos símbolos, A y su negación (p.17), una «binary quadratic» (p.18) en la que [y] pasa a ser «the “Non-Existent” operator» (p.20): un estado es el par (es, no es), y lo que conserva su «es», TRUE o BOTH, es existente. «By setting the truth table in this way, “The non-existent [00] or Absolute Unreal cannot be an apparent”» (p.22): una unidad en NEITHER ya no cristaliza. Y un canal BOTH que completa su intercambio queda en TRUE, no en NEITHER, porque Tensin «becomes existent (apparent) at the [cussive] instantiation event» (p.25). Hasta entonces, entre el 39 % y el 59 % de los cristales nacían en NEITHER, la mayoría aguas abajo de canales que se cerraban en NEITHER. En una prueba pre-registrada con flujos sintéticos nuevos y perceptos reales, el campo mantuvo sus criterios, con alrededor de un 12 % más de cristales vivos en las vidas largas (un 10 % con perceptos reales) y linajes más hondos.
- Desde la v13.12, lo irreal se encuentra con lo irreal, y la matriz de `[::]` sale de la clave de TMC. Con la v13.11, una unidad en NEITHER ya no podía cristalizar y no nacía ningún conflicto: NEITHER × NEITHER se había quedado sin operandos. Las cargas irreales «can only be routed against each other» (TMC p.44): las unidades en NEITHER forman ahora una reserva propia y solo se encuentran entre sí, y su encuentro es el conflicto o, pasado el límite por ciclo, la cuarta esquina. Y `[::]`, «the [ALU(arithmetic logic unit)] call function [CONCORDANCY]» (p.16), saca ahora sus estados de la «Truth Table 16 Row Key to ALL Arithmetic Logic Units» (p.102): sobre el par (es, no es), un producto es el join, «es» OR y «no es» OR, fuera de la reversión NEITHER × NEITHER. El join es una decisión de diseño entre los gobernadores que p.16 permite; en las casillas en que vive el campo, es lo que la matriz ya hacía. En una prueba pre-registrada de no inferioridad, con flujos sintéticos nuevos y perceptos reales, el campo mantuvo sus criterios: volvieron los conflictos (entre 6 y 11 por cada 100 ciclos), los cristales vivos se movieron alrededor de un 2 %, dentro del ruido, y los linajes de las vidas cortas se hicieron más hondos, cerca del margen. La matriz nueva no cambió ninguna vida de la prueba.
- Desde la v13.13, el conflicto también es irreal. Con la v13.12 un conflicto nacía, pero no vivía: duraba unos tres ciclos y nunca era operando, nunca bajaba de profundidad y nunca se encontraba con otro conflicto. Su estado dominante es `NEITHER`, el [00] (TMC p.22), así que es una carga irreal, y las cargas irreales «can only be routed against each other» (p.44): ahora entra en la reserva de lo irreal. Sus encuentros dan conflictos más profundos, síntesis `CONFLICT × CONFLICT` en `BOTH` y, pasada la profundidad Adsurdic, el silencio (p.41), que la v13.12 no alcanzaba nunca. En una prueba pre-registrada con flujos sintéticos nuevos y perceptos reales, que comprobaba la vida misma del conflicto, el campo mantuvo sus criterios: los cristales vivos se movieron entre un 0,5 % y un 2 %, dentro del ruido, y la profundidad del linaje no subió. Dos caminos escritos en el código siguen sin ocurrir: que un conflicto gane energía mientras sus padres siguen revirtiendo y que cristalice.
- Desde la v13.14, un conflicto no madura. Una regla de las primeras versiones, sin ancla en TMC, hacía que un conflicto ganara energía en cada ciclo mientras sus padres seguían revirtiendo, como un tejido cicatricial. Desde la v13.12 casi no actuaba: una vez en una génesis medida, y en ninguna de 350 vidas con flujos sintéticos nuevos y perceptos reales. TMC pone límites al conflicto (la Stop Chasm y la profundidad Adsurdic, p.41), pero no le da maduración, así que la regla se retiró. En una prueba pre-registrada, el campo selló el mismo ledger con ella y sin ella en las 50 unidades. Un conflicto solo cristaliza por la regla que se pide a toda unidad, y ninguno lo ha hecho.
- Desde la v13.15, el bucle del yo está en el [00]. TMC explora el [SELF(unit)] «as a binary procedural loop: [I am that I am]: :[I am not that I am not]», en la «[00] tier self exploration», y de las variantes de «Self :: Not Self» la favorita del autor es «Neither do you or existence exist, nor do you or existence not exist» (p.16). El producto del par fundacional [I::Am] :: [I::AmNot] nace ahora en NEITHER, el [00]: mientras siga ahí no puede ser un apparent (p.22), y va con lo irreal (p.44); el join sigue respondiendo a todas las demás concordancias. Hasta entonces el join le respondía con BOTH. En una prueba pre-registrada con flujos sintéticos nuevos, el campo mantuvo sus criterios: los 475 productos del bucle del yo nacieron en NEITHER y ningún cristal lo hizo, los cristales vivos de las vidas largas se movieron alrededor de un 1 %, dentro del ruido, y la profundidad del linaje no subió. Subió el parpadeo de la génesis en las vidas cortas, dentro del margen; la v13.16 lo quita. Con perceptos reales, en ocho vidas de 10 000 ciclos, todas se sostuvieron, y los 209 productos del bucle del yo nacieron en NEITHER.
- Desde la v13.16, un cristal vive su primera respiración. La admisión por una respiración (v13.9) solo admite un cristal si su soporte se sostiene ahora y una respiración después, pero a una arista BOTH solo le pide el suelo de BOTH, porque una arista BOTH no envejece. La erosión de la contradicción respetaba ese soporte solo en el ciclo en que nacía el cristal: una erosión después podía bajar una arista BOTH del suelo o suspenderla en NEITHER, y el cristal concluía dos ciclos más tarde. Ese era el parpadeo de la génesis, y la v13.15 lo hacía más frecuente. Ahora el soporte se respeta mientras el cristal tiene menos de una respiración, y ninguna erosión deshace la admisión: «all [Apparents] must be [Existents]» (TMC p.22), en «Quantifiable Nonreversible Apparents» (p.14). En una prueba pre-registrada con flujos sintéticos nuevos, frente a la v13.14, el campo mantuvo sus criterios con más vidas cortas que pasan (28 de 30, frente a 26), ningún parpadeo en ninguna de las 42 vidas, los cristales duraderos y vivos de las vidas largas dentro del ruido y sin linajes más hondos; con perceptos reales, las ocho vidas de 10 000 ciclos se sostuvieron, ninguna con parpadeo.
- Desde la v13.17, la respiración va al ritmo del campo, el acercamiento al Sombunal la sigue y el escaneo no suspende nada. La mitad hacia dentro de la respiración (la contracción) avanza al ritmo de los cierres del ciclo frente a su media sobre una respiración base, entre la mitad y vez y media del ritmo base; la mitad hacia fuera sigue al ritmo base (la fórmula está en *Respiración*, arriba). «It goes Outward and Inward at the same time, although not at the exact same pace. The mismatch creates the pulse of life» (publicaciones de Sirisys en X, 27-11-2018), y TMC p.44 espera que los «State flips» de la respiración «concord with resultants of tensile clustering “Constructive Interferences”». La respiración, y con ella el reloj lento, dura ahora unos 25,5 ciclos y varía en torno a un 5 %; por respiración el campo forma los mismos cristales duraderos, por ciclo alrededor de un 7 % menos. El acercamiento al Sombunal sigue la respiración: una vez por respiración, en el ciclo en que empieza, como cuando cada respiración duraba 24 ciclos. El escaneo tetralémico ya no suspende en NEITHER una arista ligera de un grupo divergente: esa regla no tenía ancla y solo alcanzaba a algunas aristas; una arista existente pasa a NEITHER solo por la erosión de la contradicción, y una arista débil se disuelve por la poda. Cada cambio se probó con un pre-registro sobre datos nuevos, perceptos reales incluidos, y las lecturas de una sola vida se confirmaron otra vez con esta versión.

-----

## Revisiones del código y de la documentación

Después de publicarse, la v13.17 se revisó cuatro veces, y ninguna revisión tocó la dinámica: cada una conservó todas las cabezas de control, y las mismas vidas sellaron el mismo ledger.

- **El framework.** Está formateado, revisado y tipado de forma estricta con las herramientas que fija `pyproject.toml`, cada función y cada clase están documentadas, y las constantes de diseño que estaban escritas en línea tienen nombre. El ledger vuelve a abrirse tras un corte de corriente en medio de la primera prueba escrita después de una rotación de segmento, que antes lo dejaba sin abrir (`test_phase4.py` lo comprueba).
- **El framework, por segunda vez.** Están activas todas las reglas del revisor salvo unas pocas, cada una con su motivo, y un segundo comprobador de tipos estricto se suma al primero. El orden del sorteo de los pares ya no depende de cómo recorre Python un conjunto, desaparecen dos ramas a las que ninguna vida llega, y comprobaciones nuevas cubren la era del reloj, un registro más antiguo que su ledger, la localidad de cada backend, las anclas que nunca cristalizan y la concordancia única por ciclo del par fundacional.
- **El resto del código.** El servidor, las herramientas de medición, las suites de pruebas y las dos vistas cumplen el mismo estándar. La revisión encontró una comprobación de integridad de `run_report.py` que las comillas dobles del formateador habían dejado ciega, un reinicio que ejecutaba en la instancia nueva un paso pendiente, una función de dibujo distinta en las dos vistas mientras una comprobación decía que coincidían, y herramientas que se paraban con un traceback ante una vida corta o un argumento que no entendían. Cada caso tiene ahora su comprobación (`test_phase1.py`), y cada comprobación de integridad del informe se demuestra fallando sobre un framework sin su mecanismo.
- **La documentación.** Cada documento se comprobó contra el código, y cada cifra que da de la v13.17 se midió otra vez en las vidas del control. La revisión encontró que el acercamiento al Sombunal, descrito como una vez por respiración, había seguido la cuenta de la respiración base, cada 24 ciclos, cuando la respiración empezó a variar, así que caía en cualquier fase de ella.

**Después de las revisiones: el acercamiento sigue la respiración.** Lo que encontró la revisión no era una decisión: la primera publicación de la v13.17 cambió la respiración y dejó el acercamiento en la cuenta de ciclos. TMC mide el tiempo del campo por su respiración, la pulsación «from which the linear local times are resolved» (p.45), y hasta que la respiración empezó a variar el acercamiento había caído siempre una vez por respiración, en el ciclo en que empieza. Así que el acercamiento volvió a la respiración, sin cambiar el número de versión. Con la respiración al ritmo base, la ley nueva y la anterior sellan el mismo ledger. Con la respiración del campo, una prueba pre-registrada sobre flujos sintéticos nuevos y perceptos reales encontró todos los efectos dentro del ruido: con alrededor de un 6 % menos de acercamientos, la profundidad de los linajes no subió. Las lecturas de una sola vida se confirmaron otra vez. Este único cambio de la dinámica da al control cabezas nuevas.

-----

## Preguntas abiertas

- La cabecera del framework las recoge como WALLS: sustrato (digital, no analógico), autosostenimiento, agencia, y relaciones frente a eventos.
- Lo que deja el acercamiento al Sombunal está medido, en una prueba pre-registrada: un límite a la profundidad de recursión de lo que produce el campo, el «Null Recursion Apparent Limit» de TMC p.14, no más cristales. Su momento (el ciclo en que empieza una respiración), el estado de su arista y su peso siguen siendo decisiones de diseño; el peso fija hasta dónde llega el límite.
- Los puntos lagrangianos etiquetan constructos y pruebas, pero aún no gobiernan ninguna decisión.

-----

## Licencia

PolyForm Noncommercial 1.0.0: ver [LICENSE](LICENSE). El texto de la licencia está en inglés, y solo ese texto es vinculante.
