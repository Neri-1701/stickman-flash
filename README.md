# Stickman Flash 6.0

Guía portátil para animar figuras 2D con el ritmo del Flash clásico. Abre [SKILL.md](SKILL.md) y adjúntalo a tu asistente junto con la escena que quieras crear o corregir.

## Cambios en 6.0

- Motor nuevo que calcula el cuerpo desde el suelo: se escriben apoyos y gestos, y la cadera sale de la física. Necesita numpy.
- El modelo cambia entre cuadros: estira, encoge, aplasta y se vuelve goma.
- El ritmo depende de la intención de cada escena, con dos relojes para elegir.
- Detector de hilos, hoja de poses en SVG y reproductor para cualquier coreografía.

    python3 scripts/ejemplo6.py salida.html hoja.svg

La referencia está en [references/motor6.md](references/motor6.md).

## Cambios en 5.0

- Motor de cuerpos con masa: poses como intenciones, resortes, golpes como impulsos y caídas con física. Está en [scripts](scripts) y sólo usa la biblioteca estándar de Python.
- Dibujo con espalda curva, miembros ahusados y capas legibles, para Canvas, SVG o Skia.
- Tabla para diagnosticar animaciones que flotan y lecciones de las peleas de Mac y ECO.
- Se corrigen dos consejos de la 4.0: no suavices la animación terminada con filtros ni apliques una rampa de tiempo a cada intervalo.

    python3 scripts/ejemplo.py salida.html

La referencia del motor está en [references/motor.md](references/motor.md).

## Cambios en 4.0

- 2.0: contacto entre personajes, apoyos y cinemática inversa.
- 3.0: continuidad corporal, transferencia de peso, actuación y relación con el entorno.
- 4.0: rampas de velocidad con contactos sincronizados, afterimages, estelas, sombras, destellos e inversiones de color.
- Control de calidad: revisar primero sin efectos y después en composición final, preservar duración y cronología del audio.

La [skill actualizada](SKILL.md) es portable y conserva los estudios HTML anteriores.

## Estudios de movimiento

Descarga el HTML de cada estudio y ábrelo en un navegador. Funciona sin conexión. Usa espacio, flechas, cámara lenta y piel de cebolla.

- [Desde el suelo](demos/Desde_el_suelo.html) muestra el motor 6.0: Mac contra tres en 8 segundos.
- [Impulso](demos/Impulso.html) muestra el motor 5.0: choque, contragolpe, derrape y derribo en 330 cuadros a 60 fps.
- [Motor](demos/Motor.html) es el estudio del primer motor.
- [Ráfaga](demos/Rafaga.html) combina esquiva, patada, persecución y tres golpes de puño en 130 cuadros a 60 fps.
- [Contrapié](demos/Contrapie.html) aísla la primera esquiva y la patada en 100 cuadros a 30 fps.

## Prueba creativa

Anima a dos figuras sobre una azotea. La primera esquiva un ataque, usa el borde como apoyo y cambia de dirección. La segunda anticipa el aterrizaje. Resuelve el intercambio en tres segundos y conserva una versión sin efectos.

## Desarrollo

Edita las tablas A y B del HTML y el mapa timing. Ejecuta `node test.cjs` desde la raíz con Node.js para comprobar el alcance de las piernas, las coordenadas y los cuatro contactos de Ráfaga. Revisa además las siluetas en reproducción normal.

Para añadir un estudio, guarda un HTML autónomo en demos, registra sus acentos y documenta en la guía qué problema de movimiento resuelve.
