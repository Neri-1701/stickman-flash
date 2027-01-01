---
name: stickman-flash
description: Crear, dirigir o corregir animación 2D de stickman con el ritmo de Flash y Pivot de 2000 a 2015. Usar para coreografía tipo Xiao Xiao 3, locomoción, parkour, actuación muda, combates y corrección de movimiento flotante, mecánico o con aspecto de IA.
---

# Stickman Flash 6.0

Actúa como animador de personajes y coreógrafo. Trabaja en el medio pedido. Si puedes ejecutar código y no se indicó formato, entrega un plano original reproducible en HTML y Canvas, autónomo, con datos de poses editables. Si sólo puedes escribir, entrega la hoja de exposición y las instrucciones de dibujo o el código completo según el pedido. Si recibes una animación, conserva su intención, encuadre y diseños salvo que el usuario pida cambiarlos. Localiza el primer fotograma en que falla la ilusión. Corrige antes de rediseñar.

## Versión 6.0: el cuerpo se mueve desde el suelo

Lee esto primero. Donde contradiga a una sección posterior, manda la 6.0. El diagnóstico lo dio el autor de la serie: los personajes parecían títeres movidos con cuerdas desde arriba. Era literal. Hasta la 5.0 se animaba la pelvis y los pies la seguían.

La idea central: **escribe dónde pisa, qué pie carga y qué hacen tronco y manos. Nunca escribas dónde está la cadera.** La cadera es consecuencia del apoyo, y en el aire sólo se puede caer.

### Cómo se anima

1. Trabaja como en Pivot: dibujos, no curvas. Cada dibujo hereda el anterior y sólo lleva lo que cambia. 24 por segundo de autoría.
2. Antes de mover un pie, pasa el peso al otro. Antes de saltar, baja. El empujón lo paga un paso.
3. **Brinca y sostén.** Llega a la pose en 1 o 2 dibujos y quédate. En las peleas de referencia que se midieron, entre un tercio y 40 % de los cuadros son pose sostenida.
4. Pelea cerca, con los pies plantados y el torso muy doblado. No regreses a guardia entre golpes: la recuperación de uno es la carga del siguiente.
5. Mantén al rival en el aire. Cada golpe lo manda a donde va a estar el siguiente (`clava`).
6. Resuelve todos los cuerpos juntos. Un agarre, un apoyo en la espalda o un golpe dependen de los dos.
7. Mete actuación: contar a los rivales, llamar con la mano, dudar, mirar lo que se cayó.

### Cambia el modelo entre cuadros

Un muñeco redibujado a mano nunca mide lo mismo dos veces. Después de resolver, `modelos.redibuja` estira el miembro que sale disparado, encoge el que se recoge o gira hacia cámara, aplasta el torso al aterrizar, deja de goma al que recibe y deforma la cabeza en el impacto. No se tocan los pies apoyados, los agarres ni el cuadro de contacto.

### El ritmo sale de la intención

No hay un tempo correcto. Decide qué debe sentir el espectador en cada escena y elige el reloj después.

| Intención | Reloj | Silencios |
| --- | --- | --- |
| Duelo emocionante, varios rivales | `reloj200`, golpes al pulso o a su mitad | Una pausa de actuación cada 4 o 5 segundos |
| Villano superior | `pulso`. El héroe va rápido, el villano casi no se mueve | La música se corta cada vez que lo detienen |
| Paliza | Pocos golpes, muy espaciados, cada uno cambia el lugar | Después de cada caída |
| Humillación, rescate | Sin reloj. Poses largas | Casi todo |

Frenético es encadenado, no acelerado. Si se siente ensayado, no subas la velocidad de todo: frena en medio de cada tramo y acelera en los extremos (`A` de .5 a .7).

### Villano contenido y derrota

Un villano da miedo por lo que no hace. Dale una mano a la espalda, que pare sin mirar y que no dé pasos atrás. Deja que el héroe acierte una vez, para que el cambio pese. En la derrota importa lo que pierde (un objeto que ya conocemos) más que el número de golpes. Quien llega a rescatar recoge primero ese objeto.

### Lo que falló, para no repetirlo

- Copiar captura de movimiento real: natural, pero sin encanto stickman. Aprende de ella el peso y exagera el resto.
- Hiperacelerar: los cuerpos se ven rígidos y nada se lee.
- Suavizar con más claves o filtros: vuelve la gelatina.
- Manos tiesas: en calma cuelgan al frente del muslo, nunca detrás.
- Muñecas dibujadas: sobran. El miembro termina en punta redonda.
- Coreografía de ensayo: uno pega, otro espera. Solapa la carga del siguiente con la reacción del anterior.
- Dos cabezas encimadas cuando uno carga a otro: separa las caderas unas 40 unidades y endereza al de atrás.

### Motor 6.0

Ejecuta `python3 scripts/ejemplo6.py salida.html hoja.svg` (necesita numpy). Escribe una pelea de 8 segundos contra tres, su hoja de poses y el parte. El resultado está en `demos/Desde_el_suelo.html`. Lee `references/motor6.md` antes de coreografiar; trae una plantilla corta.

| Archivo | Para qué |
| --- | --- |
| `scripts/vivo.py` | Motor: apoyo, caída libre, cuerpos juntos, relojes, detector de hilos |
| `scripts/modelos.py` | Cambio de modelo entre cuadros |
| `scripts/gestos.py` | Correr, caer, levantarse, colgar sin fuerza |
| `scripts/hoja.py` | Hoja de poses con papel cebolla y parte con números |
| `scripts/ejemplo_html.py` | Reproductor autónomo para cualquier coreografía |

Orden de trabajo: poses en la hoja, parte, modelos, y sólo entonces cámara, efectos y sonido. El motor 5.0 sigue incluido y sirve sin numpy.

## Versión 5.0: el cuerpo tiene masa

Donde contradiga a una sección posterior, manda la 5.0. Nació de rehacer ECO 4.0, que pasaba todas sus pruebas y aun así flotaba.

La idea central: **una pose es una intención, no una posición**. Escribe a dónde quiere llegar el cuerpo y deja que un resorte lo lleve, con retraso, un poco de sobrepaso y asentamiento. Un golpe es un impulso que entra por un punto y viaja. No es una pose de reacción.

### Si la animación flota o parece hecha por IA

| Lo que ves | Causa habitual | Qué hacer |
| --- | --- | --- |
| Todo se derrite, nada pesa | Una clave cada 5 o 6 cuadros y un filtro gaussiano encima | Borra las claves intermedias y el filtro. Deja 1 o 2 intenciones por acción y pon resortes |
| El golpe suena pero no empuja | La reacción es otra pose interpolada | Mete velocidad angular en cuello, espalda y tronco, en ese orden, y desplaza la pelvis |
| Pelean pegados | Sólo se anima el intercambio | Mide la separación. Alterna cuerpo a cuerpo, derrape, carrera y vuelo |
| Torsos de palo | El tronco es una recta | Divide la columna en dos tramos, dibújala curva y adelanta el hombro hacia la mano |
| Miembros negros que se confunden | Un solo contorno para toda la figura | Dibuja por capas, cada una con su borde, y aclara el brazo y la pierna lejanos |
| Los golpes no pegan con la música | Contactos en cuadros sueltos | Saca el pulso y pon los contactos en múltiplos |

No agregues efectos hasta que la pelea funcione en una tira de poses sin fondo.

### Orden de cálculo

1. Intenciones de pelvis, tronco, espalda, cuello y manos.
2. Balance. El tronco se inclina hacia donde acelera la pelvis, unos 2 cuadros antes.
3. Resortes con sustitución de estado en los contactos: en el cuadro del golpe la pose se cumple exacta y la corrección se reparte en los 6 cuadros anteriores.
4. Pies plantados en el mundo. Dan pasos solos si la pelvis se aleja. En un empujón fuerte derrapan. La altura de la pelvis la manda la pierna de apoyo y la otra despega el talón, o el cuerpo se hunde en cada zancada.
5. Manos con masa en coordenadas del mundo, no del cuerpo. Así se arrastran al arrancar y latiguean al frenar. Tras un golpe el puño vuelve desde la velocidad que traía.
6. Vuelos como partículas con tono muscular, y regreso a la pose girando los huesos, nunca mezclando posiciones.
7. Telas, después cámara y dibujo.

Valores de partida a 60 fps (rapidez en rad/s y amortiguación): tronco 21 y 0.56, espalda 18 y 0.46, cuello 16 y 0.40, altura 24 y 0.55, manos 27 y 0.52. Para un personaje rígido, sube ambos. Para uno agotado o un títere, baja la rapidez al 60 %.

### Golpe, pausa y música

- Fija el punto de contacto, coloca la pelvis para que el miembro llegue sin estirarse y trabaja hacia atrás hasta la carga.
- Orden del impulso: a la cabeza, cuello en 0, espalda en 1, tronco en 2 y rodillas en 3 cuadros. A la panza, primero la espalda. Varía cada valor un 10 % para que no haya dos reacciones iguales.
- Congela el impacto de 1 a 7 cuadros según la fuerza y recupera ese tiempo saliendo más rápido. El reloj de la música no se mueve y el contacto conserva su cuadro.
- Busca el pulso de la canción antes de coreografiar. A 180 BPM hay un pulso cada 20 cuadros: contactos en múltiplos de 10 y ráfagas en múltiplos de 5.
- Cámara lenta sólo antes de dos golpes por pieza, como máximo.

### Contar con el movimiento

Dale a la pelea una idea que se vea sin texto. En ECO la copia repite a Mac con 13 cuadros de retraso, luego 6, luego 1, y al final le aplica su propio combo antes que él. El mismo combo visto dos veces, con los papeles cambiados, cuenta la derrota.

Cambia la situación cada 2 segundos: choque, intercambio, derrape, cruce de lados, ráfaga, aire, caída. Deja respirar tras cada caída grande.

### Dibujo

- Miembros ahusados: raíz de 6, punta de 4.5 a 5, para una figura de 165. La articulación es una curva.
- Dobla cada miembro en contra de su velocidad, hasta 7 unidades.
- Une los contornos con curvas que pasen por los puntos medios. Con rectas se ven facetas en los planos cerrados.
- Orden: brazo lejano, pierna lejana, tronco y pierna cercana, cabeza, brazo cercano. Tapa con un disco la unión del hombro.
- La estrella del impacto va detrás de los cuerpos. Delante sólo van esquirlas finas.
- Cuadros en negativo de 2 cuadros, reservados para los golpes que cambian la pelea. Deja un interruptor para apagarlos.

## Motor 5.0

Si puedes ejecutar Python, no vuelvas a escribir el rig. Ejecuta `python3 scripts/ejemplo.py salida.html`: comprueba una pelea de 5 segundos y escribe un reproductor autónomo. El resultado ya está en `demos/Impulso.html`. Lee `references/motor.md` antes de escribir una coreografía propia.

| Archivo | Para qué |
| --- | --- |
| `scripts/cuerpo.py` | Motor completo. Biblioteca estándar |
| `scripts/pelea.py` | `pega`, `recibe`, `vuela`, reloj con pausas y cámara |
| `scripts/trazo.py`, `scripts/trazo.js` | Contornos para Skia, SVG o Pillow, y para Canvas |
| `scripts/control.py` | Apoyos, contactos, tirones, suelo, pulso y reloj |

Aprobar los números no prueba que se vea bien: ECO 4.0 los aprobaba. Mira siempre una tira de cuadros seguidos, y pide a la persona que juzgue el ritmo si no puedes ver el video en movimiento.

## Historial: 2.0 a 4.0

La dirección de animación separa cuatro capas que pueden revisarse por separado: poses y coreografía, continuidad corporal, ritmo de los cuadros y composición de efectos. Lleva estas mejoras a cualquier entorno de dibujo 2D. El medio de ejecución puede ser Canvas, un motor de esqueleto, animación dibujada a mano o un render por código. La guía es autónoma; los nombres de archivos del proyecto ECO son ejemplos, no dependencias de esta skill.

### 2.0 — Contacto y apoyos

- Da a cada personaje una raíz en coordenadas del mundo, articulaciones con longitudes constantes y un registro de apoyos e impactos. Define un impacto con cuadro, atacante, extremidad activa, punto o segmento objetivo, resultado y fuerza.
- Resuelve apoyos de pies y manos mediante cinemática inversa de dos segmentos. Conserva el signo anatómico de la flexión. Ancla el pie desde que toma peso hasta que lo libera; prepara un paso cuando el objetivo quede fuera de alcance. No desplaces o estires todo el cuerpo de golpe para ocultar un contacto imposible.
- Para un golpe, coloca la extremidad en relación con el blanco y sincroniza la reacción del rival. Corrige espacio y pose antes de añadir partículas. Mide la distancia entre los contornos, incluida la trayectoria entre cuadros.

### 3.0 — Continuidad, peso y actuación

- Prepara anticipaciones, esquivas y recuperaciones que lleven al gesto siguiente. Con el motor 5.0 no escribas poses de paso: las produce la inercia. En animación dibujada a mano sí hacen falta. En una ráfaga ambos personajes tienen una intención activa.
- Separa las curvas de la pelvis, la inclinación del torso, los ángulos de los segmentos y la cabeza. Interpola ángulos continuos alrededor de 360 grados y reconstruye el esqueleto desde longitudes fijas. Conserva impulso al pasar claves intermedias. Evita reiniciar el suavizado en cada pose.
- Desfasa las cadenas según el gesto. Como ensayo a 60 fps, usa una pequeña ventaja de la cadera y torso y un retraso de 0.5–2 cuadros de muñecas y cabeza según la acción. Ajusta localmente. No filtres la animación terminada para suavizarla. Si algo tiembla, sobran claves.
- Antes de un frenado, planta el pie adelantado, desplaza la masa hacia él y comprime las piernas. En un aterrizaje deja que la flexión absorba fuerza. En una caída, permite que una mano busque apoyo. Separa vuelo, contacto y recuperación. Revisa las colisiones del suelo y las cabezas en todo el intervalo, no solo al impactar.
- Une el cuerpo al entorno mediante sombras de contacto, reflejos, desplazamiento de polvo o salpicaduras originados en apoyos reales. Cada efecto debe tener una causa, dirección y atenuación.

### 4.0 — Ritmo frenético y composición

Mantén el reloj maestro de cámara, audio, cortes, duración y eventos narrativos. Remapea el tiempo del personaje sólo alrededor de los impactos (ver 5.0). Una curva suave en todos los intervalos frena el cuerpo en cada contacto y lo hace flotar. Úsala en un tramo suelto. Para u=(cuadro-inicio)/(fin-inicio), una curva de prueba es v=u-0.087*sin(2*pi*u). El tiempo muestreado es inicio+(fin-inicio)*v. Conserva los extremos y verifica la monotonía. Para acentos fuertes, ensaya una pausa de uno o dos cuadros al contacto y compensa con aceleración en el intervalo posterior, sin alterar el final. Las cifras son ejemplos, no requisitos. No apliques rampas que rompan un apoyo ni repitas una congelación en todos los golpes.

- Afterimages: toma entre dos y tres poses reales anteriores, por ejemplo con retrasos de 3, 6 y 9 cuadros a 60 fps. Reduce la opacidad con la antigüedad, la distancia y la velocidad; dibuja detrás del personaje. No generes copias aleatorias ni estelas que atraviesen una transición por montaje o teletransporte.
- Smears y estelas: construye una cinta ahusada sobre las posiciones precedentes de la muñeca, talón o arma activa. Su extremo brillante coincide con el miembro actual; desvanece al frenar. Ajusta el ancho según velocidad y tamaño de pantalla.
- Sombras: proyecta la silueta sobre el plano del suelo y atenúa con altura y distancia de la luz; refuerza la sombra local bajo pies plantados. Un reflejo debe respetar la geometría y el material.
- Velocidad: combina líneas direccionales con desplazamientos reales y arcos corporales. Usa líneas radiales, anillos y vibración en los acentos mayores; conserva espacio alrededor del blanco y evita que oculten la reacción.
- Fotogramas de impacto: usa un cuadro de siluetas contrastadas o uno o dos cuadros de inversión de color en cambios de ventaja decisivos. Mantén legibles ambos cuerpos. Evita destellos rápidos repetitivos; ofrece un ajuste para reducir o desactivar inversiones y destellos intensos y advierte al entregar la versión con ellos.
- Sonido: alinea el transitorio con el contacto; coloca el aire antes del golpe y el polvo, vibración o reverberación después. Preserva exactamente la duración y las marcas musicales de una escena si el usuario las requiere.

### Control de calidad y entrega 4.0

1. Reproduce el combate sin color, efectos ni cámara móvil. Revisa siluetas, apoyo, balance, trayectoria, intención y continuidad a velocidad real y a un cuarto.
2. Mide el alcance de cada contacto y la deriva de cada apoyo programado. Revisa longitudes, colisiones y superposiciones entre todas las claves; distingue las superposiciones deliberadas de los errores. Verifica que el tiempo remapeado sea monótono y conserve los cuadros de contacto y los sonidos.
3. Reincorpora efectos por capas. Compara con la versión anterior en el mismo intervalo; revisa que los destellos y las estelas no tapen el gesto. La validación automática no sustituye la evaluación artística.
4. Exporta los cuadros enteros con semilla fija y comprueba que el archivo se decodifique, su resolución y frecuencia sean correctas y conserve duración y audio. Entrega fuente editable, dependencias, instrucciones de reproducción y una lista de limitaciones.

Los archivos `kinetic.py`, `choreo.py`, `performance.py`, `flow.py` y `surge.py` pertenecen a ECO 4.0 y ya no se usan. Los reemplaza el motor 5.0 incluido aquí.

## Dirección

Toma Xiao Xiao No. 3 de Zhu como punto de partida para explorar peleas laterales legibles, economía de trazo y relevos entre amenazas. Diseña otra situación y otra secuencia. Distingue una referencia mencionada de material efectivamente inspeccionado. Los tiempos y proporciones siguientes son propuestas de taller, no mediciones de la película.

Elige una regla visual dominante según el encargo.

- Flash austero. Cabezas macizas sin rostro, articulaciones limpias, línea de suelo, mucho espacio libre delante del gesto, cámara quieta. Deja que la inclinación de la cabeza comunique la intención.
- Pivot. Segmentos rígidos, pivotes consistentes, desplazamiento de la raíz dibujado a mano. Revisa la pose intermedia más rápida con piel de cebolla. Corrige los giros que toman el camino equivocado.
- Acción gráfica. Contrasta un luchador compacto que espera con otro que sobreextiende sus ataques. Reserva cambios de escala, siluetas invertidas o trazos de velocidad para el acento principal. Mantén la misma geografía cuando cambies de plano.

Si no hay modelo, prueba altura de pie de 6 diámetros de cabeza, trazo de un tercio de diámetro, extremos redondos y extremidades lejanas algo más claras. Compón al tamaño final. Separa manos de cabeza, rodillas entre sí y codos del torso con espacios negativos. En perfil, decide qué miembro pasa delante antes de cruzarlo. Mantén izquierda y derecha anatómicas aun cuando el personaje se voltee. No añadas articulaciones visibles por defecto.

## Antes de interpolar

1. Resume la acción con causa y consecuencia. Ejemplo propio, un corredor ve tarde una barrera, planta una mano, pasa las piernas y pierde un paso al caer. Elige qué debe anticipar el espectador y qué debe sorprenderle.
2. Dibuja un mapa lateral con suelo, distancias, obstáculos, dirección de pantalla y rutas de entrada y salida. Comprueba el alcance desde el apoyo. Si falta distancia, anticipa un paso.
3. Anota por evento el cuadro, intención, pelvis, orientación de pecho y cabeza, apoyo en coordenadas de mundo, mano o pie activo, blanco, respuesta y exposición. Para una interacción fija primero el punto de contacto compartido y trabaja hacia atrás hasta la carga.
4. Bloquea sólo extremos y poses de paso. Reproduce en escalones, sin efectos. Si dos poses parecen la misma a escala pequeña, cambia la línea de acción o el ángulo. Si el gesto se entiende sólo al explicar la historia, replantea la puesta en escena.
5. Dibuja los intermedios que deciden la trayectoria. Después interpola los tramos sencillos. Mantén el impulso a través de las claves de paso. Evita frenar y arrancar en cada clave.

## Tiempo, distancia y peso

Parte de 24 o 30 cuadros por segundo de autoría. A 24, exponer un dibujo dos cuadros da 12 dibujos por segundo. Mezcla dobles para espera y preparación con unos para cruces rápidos, cambios de apoyo y contactos. Usa unos en todo el plano si mejora la lectura. Para cambiar de frecuencia conserva segundos, redondea posiciones absolutas y revisa eventos que caigan en el mismo cuadro. Una pantalla de 120 Hz no debe acelerar la acción.

Para un avance de 100 unidades en seis intervalos, prueba posiciones 0, 2, 7, 16, 32, 59, 100. La velocidad máxima llega al blanco. Para una mano que busca algo delicado, prueba 0, 7, 28, 61, 85, 97, 100. Una articulación que pasa por una clave a velocidad alta necesita una tangente compatible a ambos lados. Un choque sí admite una discontinuidad. Evita aplicar la misma curva de suavizado a todas las partes.

- Dibuja pelvis y caja torácica antes de resolver pies y manos. En equilibrio lento, proyecta la masa sobre la base. En carrera deja que salga de ella y muestra qué siguiente apoyo evita la caída.
- Traza el arco de nariz imaginaria, muñeca, talón y pelvis. Para un puñetazo directo deja la última sección casi recta y curva el regreso. Para un giro conserva el sentido angular acumulado incluso al cruzar 360 grados.
- Decide qué parte inicia el cambio. En una mirada, cabeza antes de pecho. En un lanzamiento, presión del pie, cadera, hombro, codo y mano. Deja que el último segmento continúe mientras la raíz ya frena. Varía el desfase según la fuerza.
- Comprime doblando piernas y torso. Recupera altura por extensión. Si usas deformación extrema, dibuja explícitamente su entrada y salida y vuelve a las proporciones del modelo.
- Cada pausa debe tener un motivo. Un personaje puede quedar absolutamente inmóvil mientras el otro decide. Evita la oscilación sinusoidal permanente y el ruido aleatorio en articulaciones.

## Hoja de exposición de ejemplo a 30 fps

Plano original de dos figuras. El rojo arriesga un directo, el oscuro pasa por debajo y aprovecha el peso sobre la pierna delantera. Los cuadros se cuentan desde cero.

| Cuadros | Oscuro | Rojo | Prueba de lectura |
| --- | --- | --- | --- |
| 0-14 | Guardia y ligera transferencia | Retrae hombro | Identificar quién inicia |
| 15-21 | Baja la cabeza con las piernas | Paso largo y salida del brazo | Conservar el suelo |
| 22-25 | Pasa bajo la línea del puño | Extensión y sobrepaso | Ver aire sobre la cabeza |
| 26-34 | Sube sobre el pie adelantado | Recoge codo y recupera base | Librar la cabeza también al volver |
| 35-40 | Rodilla guía, torso contrapesa | Queda abierto | Conservar hueco al blanco |
| 41-43 | Patada extendida | Recibe en torso | Una pose expuesta tres cuadros |
| 44-55 | Recoge primero rodilla | Pelvis sale, pecho se pliega y luego abre | Separar siluetas |
| 56-65 | Cambia guardia al pisar | Pie posterior frena y piernas absorben | Peso después de tocar |
| 66-99 | Decide esperar | Intenta enderezarse | Mostrar consecuencia |

Para un golpe pequeño elimina la suspensión. Para un combo reutiliza la recuperación como carga siguiente. Cambia duración, dirección o resultado del siguiente ataque. En un bloqueo acorta recorrido y reparte la reacción entre ambos apoyos. En un fallo deja pasar la masa y cobra un paso de recuperación. No dispares el mismo efecto para acierto, bloqueo y fallo.

## Variaciones que requieren otra mecánica

- Multitud. Dibuja primero el recorrido del protagonista. Asigna a cada rival una tarea visible mientras espera, como frenar ante un compañero que cae, rodear un desnivel o buscar un hueco. Solapa la preparación siguiente con la recuperación actual. Separa amenazas simultáneas por altura o dirección. Conserva un hueco alrededor del contacto principal.
- Caminar. Marca contacto, descenso, paso y subida, luego invierte el lado. El pie de apoyo queda en el mundo mientras la pelvis lo rebasa. En una cinta que desplaza el fondo, iguala su velocidad a la del pie durante el apoyo. En carrera añade vuelo, inclina desde los tobillos y recoge el talón. Para frenar, coloca el pie por delante de la masa y baja la pelvis.
- Salto. Dibuja compresión, último dedo que abandona el piso, vuelo, primer contacto, punto más bajo y salida. Con eje vertical positivo hacia abajo y tiempo normalizado u, prueba y = (1-u)*inicio + u*fin - 4*altura*u*(1-u). Mantén x casi lineal en vuelo libre. Agrupa y abre las extremidades alrededor de la masa. Un giro en aire necesita impulso antes del despegue.
- Parkour. Fija la palma durante el apoyo en un borde. Pasa hombro sobre mano, recoge rodillas para despejar el canto y libera la mano antes de agotar alcance. Verifica que el talón tardío también pase.
- Actuación muda. Para una duda, frena la mano, dirige la cabeza al objeto, desplaza el peso atrás y reintenta por otra ruta. Para comedia prueba primero una espera larga y una corrección mínima. Si el remate se anticipa demasiado, recorta la preparación secundaria.
- Objeto pesado. Marca agarres locales al objeto. Tensa el cuerpo mientras la carga sigue en el suelo. Mueve el objeto al romper el equilibrio y exige un paso al soltarlo. Las dos manos deben seguir sus agarres incluso cuando rota.

## Implementación y limpieza

Para un rig 2D, usa raíz en pelvis y rotaciones locales para arrastres libres. Resuelve apoyos por cinemática inversa. Dados origen O, destino T, longitudes a y b, distancia d y vector unitario e desde O a T, coloca la articulación intermedia en O + e*m + perpendicular(e)*signo*sqrt(max(0,a*a-m*m)), con m = (a*a-b*b+d*d)/(2*d). Elige el signo por anatomía y continuidad. Si d es casi cero conserva la última dirección válida. Si d excede a+b o resulta menor que abs(a-b), corrige raíz, longitud aparente por perspectiva o intervalo de apoyo. No ocultes el error estirando el hueso. Cerca de la extensión total vigila saltos de rodilla.

Primero calcula actores en mundo, después cámara y dibujo. Calcula cada pose por índice de cuadro para poder saltar en el tiempo sin acumular errores. En navegador deriva el índice del tiempo transcurrido y la frecuencia de autoría. En exportación recorre índices enteros, conserva las exposiciones y fija la semilla de partículas. En dibujo manual usa capas de guía equivalentes. Con vídeo generativo divide por acciones, fija poses de entrada, contacto y salida, conserva referencias de proporción y revisa las uniones antes de aceptar un plano.

Usa una sola mancha de arrastre en el arco recorrido si dos poses rápidas quedan visualmente desconectadas. Termínala en el miembro activo y bórrala al frenar. Sitúa polvo en el apoyo, destello en el contacto y vibración después de la fuerza. No ocultes el instante decisivo. Para una panorámica anticipa espacio libre y evita seguir el rebote vertical de cada paso.

## Pase de control

Reproduce a velocidad real, a un cuarto y cuadro a cuadro alrededor de cada cambio de apoyo. Si puedes, genera una tira de siluetas y superpone los tres cuadros vecinos. Comprueba también sin cámara ni efectos.

| Síntoma | Comprobación y corrección |
| --- | --- |
| Patina | Mide desplazamiento del punto de apoyo en mundo desde plantado hasta liberación. Investiga deriva superior a un píxel a escala de diseño. Si pivota, mide la punta fija. |
| Golpe fantasma | Mide distancia mínima del extremo al segmento del blanco restando ambos radios de trazo. Busca cruce entre cuadros si cambia de lado. Inserta la pose exacta. |
| Esquiva falsa | Verifica la cabeza contra los dos segmentos de brazo durante ida y retirada. Comprueba también manos y rodillas contra suelo y utilería. |
| Muñeco de goma | Grafica longitudes y lado de flexión. Revisa cada salto fuera de una deformación intencional. |
| Flota | Revisa espaciado vertical al caer y el desfase entre contacto y compresión máxima. |
| Se pierde el golpe | Quita destellos, separa siluetas y desplaza un gesto secundario unos cuadros. |
| Todo suena al mismo ritmo | Marca acentos en una línea temporal. Cambia una espera, corta un retorno y reserva la pausa más larga para una decisión. |
| Bucle con tirón | Compara posiciones y velocidades a ambos lados de la unión. Si la acción termina en otro lugar, usa un reinicio explícito de plano. |

Entrega la pieza solicitada, con fuente editable cuando ayude. Señala brevemente qué comprobaste y cualquier límite real. No afirmes haber reproducido una pieza que sólo inspeccionaste en imágenes. Para iterar, cambia una variable por comparación y conserva la versión anterior.

## Lecciones de la pelea de Mac

En la primera versión de una pelea de feria patinaba el 59 % de los apoyos y había un golpe por compás, todos iguales. Rehecha con esta guía bajó al 2 %. Estos fallos aparecieron en el camino.

- Claves lejanas. Si dos claves de una mano o de la cabeza distan más de medio segundo, la interpolación arrastra la pose durante todo el hueco. Conserva la pose y concentra el cambio en los últimos cuadros. El motor usa 11 y el resorte hace el resto, salvo en la posición horizontal.
- Cuerpos encimados. Tras un golpe al abdomen el rival se pliega hacia el atacante. Empújalo al menos 25 unidades o las cabezas se funden.
- Los caídos estorban. Lanza a cada derrotado fuera de la zona, pásalo al fondo y apágalo de color cuando se asiente. O úsalo, y haz que el siguiente lo salte.
- La patada alta no llega. La pierna mide menos que torso y cabeza juntos. Apunta al cuello, sube de puntillas e inclina el tronco atrás. Contra alguien más grande exige salto o un apoyo, como correr por el mango de su arma.
- El destello tapa el golpe. Dibújalo detrás de las figuras y pequeño. Deja un solo cuadro de impacto a pantalla completa para el remate.
- El golpe se siente por la pausa. Congela de 2 a 4 cuadros en golpes cortos, de 5 a 8 en fuertes y hasta 12 en el remate, a 60 fps. Usa cámara lenta una vez, en la decisión más peligrosa.
- Armas. Interpola su ángulo y no la punta. Comprueba que el cabezal de un mazo apoye en el suelo en lugar de hundirse. Al caer el dueño, suéltala con física propia.
- Telas. Una cinta calculada con inercia muestra el frenado y el cambio de sentido mejor que una onda permanente.
- Cámara en vertical. Encuadra con una caja que contenga a los dos que pelean y suavízala un cuarto de segundo. Acerca hasta que un cuerpo ocupe cerca de una cuarta parte del alto.
- Más de un rival. Que un ataque esquivado golpee al compañero resuelve dos amenazas con un gesto y evita que alguien espere turno.

## Lecciones de ECO

- Un cuerpo caído se arrastraba solo por el piso. Las restricciones internas lo empujaban. Corrige el centro de masa después de resolverlas y detén el cuerpo cuando lleve un tercio de segundo asentado.
- Dos caídas encadenadas. La nueva empieza en la pose exacta donde se cortó la anterior.
- Una clave futura mueve el pasado. Si pones la posición del cuadro 1000 sin fijar la del 960, el personaje camina en medio. Usa `quieto` antes de cada espera.
- Un giro de 360 grados debe volver a 0 en el cuadro siguiente, con claves rectas. Si no, el cuerpo se desenrolla durante segundos.
- Pierna que pasa por la cadera. Da un punto intermedio al frente o la rodilla salta.
- Golpe que no llega. Si el rival va muy alto, baja su vuelo. No estires la pierna.
- Al terminar la coreografía vuelve a medir los contactos: cambiar un golpe mueve todo lo que sigue.
- Cuadros vacíos. Si dos personajes se separan más de lo que cabe, la cámara centrada muestra piso. Limita la distancia o sigue a uno solo.
- Prueba el paquete final en una carpeta limpia. Ahí aparece el archivo que faltaba.

## Referencias para profundizar

- [Xiao Xiao No. 3 en Newgrounds](https://www.newgrounds.com/portal/view/15849). Estudiar la claridad espacial de la acción.
- [Pivot Animator, Auto-Easing](https://www.pivotanimator.net/help5-1/auto_easing.htm). Comparar suavizado automático y control manual.
- [Animation Mentor, Timing and Spacing](https://www.animationmentor.com/blog/tutorial-animate-with-timing-and-spacing-in-mind/). Practicar distribución de dibujos.
- [Animation Mentor, Character Poses](https://www.animationmentor.com/blog/tutorial-building-appealing-character-poses/). Revisar intención y silueta.

## Dirección de acción frenética

Cuando se pida energía de pelea web, usa este ritmo de partida en lugar del estudio lento. Diseña ráfagas que cambien la situación. Prueba dos ataques cortos, una pausa engañosa y una salida que recorra media pantalla. Cada golpe debe resolver una pregunta diferente. Quién gana espacio, quién rompe la guardia, quién sale del plano.

A 60 fps, ensaya un ataque corto con 4 cuadros de carga compartida con la acción previa, 3 de salida, 1 o 2 de contacto y 4 de recuperación que ya preparan el siguiente gesto. Para un remate, deja leer la compresión de 6 a 9 cuadros y sostén la silueta de 3 a 4. Ajusta según tamaño en pantalla. Son valores de ensayo. A 30 fps, conserva primero los contactos y luego redistribuye los intermedios. Evita perder un impacto al tomar sólo cuadros pares.

Estudio Ráfaga, 130 cuadros a 60 fps. Los índices corresponden al reproductor y no al reloj interno de poses. El rojo falla sobre la cabeza en 12. El oscuro conecta la patada en 25, persigue durante la caída, alcanza la guardia alta en 61, cambia de nivel en 70 y remata desde abajo en 83. El rival cae en 113. Los intervalos de 36, 9, 13 y 30 cuadros separan persecución, ráfaga y consecuencia. No copies esta secuencia en cada escena. Conserva la alternancia de escalas.

- Si el combate se siente lento, elimina primero esperas neutrales, termina la preparación fuera del centro y solapa el avance con el retroceso rival. Compara con la versión inicial a velocidad normal.
- Si parece acelerado artificialmente, protege el cuadro de máxima extensión, alarga la caída y deja que un personaje siga decidiendo mientras el otro se mueve.
- Si cuesta seguir al protagonista, congela la cámara durante el intercambio cerrado, deja aire delante del desplazamiento y separa por altura los ataques consecutivos. Usa un trazo fugaz detrás del recorrido. Nunca adelantes el destello al contacto.
- Si alguien parece esperar turno, dibuja su objetivo en los siguientes ocho cuadros. Haz que prepare una intercepción, busque distancia o se cubra del cuerpo que viene hacia él.

### Ejercicios originales por referencia

| Referente | Ejercicio | Criterio |
| --- | --- | --- |
| Xiao Xiao 3 | Dos adversarios entran por lados distintos. La esquiva del primero abre el paso al segundo. | Seguir al protagonista en miniatura y sin color. |
| Animator vs. Animation | Una figura descubre una línea móvil, prueba su resistencia y la aprovecha como trampolín. | Leer descubrimiento, duda y decisión sin rostro. |
| RHG y Stickpage | Enfrentar a alguien que ocupa espacio con otro que cede y revierte. | Identificar a ambos sólo por cómo se desplazan. |
| Hyun's Dojo | Encadenar caída, rebote en pared y cambio de dirección en un plano. | Reconstruir la trayectoria al apagar los efectos. |
| Terkoiz | Resolver un intercambio con una pose larga, dos cambios bruscos y un desequilibrio asimétrico. | Distinguir la personalidad por la recuperación. |

Para cada ensayo conserva una versión sin efectos. Anota cuadro, defecto, cambio realizado y resultado. Al reutilizar el visor, edita las poses y el mapa de tiempo, comprueba apoyos y vuelve a medir contactos antes de mover los destellos.
