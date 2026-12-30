# Stickman Flash

Guía portátil para animar figuras 2D con el ritmo del Flash clásico. Abre [SKILL.md](SKILL.md) y adjúntalo a tu asistente junto con la escena que quieras crear o corregir.

## Estudios de movimiento

Descarga el HTML de cada estudio y ábrelo en un navegador. Funciona sin conexión. Usa espacio, flechas, cámara lenta y piel de cebolla.

- [Ráfaga](demos/Rafaga.html) combina esquiva, patada, persecución y tres golpes de puño en 130 cuadros a 60 fps.
- [Contrapié](demos/Contrapie.html) aísla la primera esquiva y la patada en 100 cuadros a 30 fps.

## Prueba creativa

Anima a dos figuras sobre una azotea. La primera esquiva un ataque, usa el borde como apoyo y cambia de dirección. La segunda anticipa el aterrizaje. Resuelve el intercambio en tres segundos y conserva una versión sin efectos.

## Desarrollo

Edita las tablas A y B del HTML y el mapa timing. Ejecuta `node test.cjs` desde la raíz con Node.js para comprobar el alcance de las piernas, las coordenadas y los cuatro contactos de Ráfaga. Revisa además las siluetas en reproducción normal.

Para añadir un estudio, guarda un HTML autónomo en demos, registra sus acentos y documenta en la guía qué problema de movimiento resuelve.
