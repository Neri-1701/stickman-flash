# Motor 5.0: referencia

Unidades: figura de 165. El suelo es 0 y arriba es negativo. 60 cuadros por segundo. `d` es el sentido del golpe: 1 derecha, -1 izquierda.

## Receta

    from control import *
    A = Cuerpo(-120, 1, 'guardia', 'azul'); B = Cuerpo(40, -1, 'guardia', 'rojo', fase=.4)
    def C(n): A.compile(n); B.compile(n)
    C(60)
    pega(A, B, 40, 'cruz', 1, 'cabeza')      # quien ataca
    recibe(B, 40, 1, 'cabeza', push=40)      # quien recibe
    C(90)                                    # recalcula antes de leer otra pose
    viste(A); viste(B); M = reloj(90)
    informe([A, B], 90, 10, M)
    J = A.at(M[n])                           # articulaciones del cuadro de salida n

Escribe en orden de tiempo. `pega`, `recibe` y `desde` borran lo que estaba previsto después: una acción nueva interrumpe la anterior. `pega` lee la pose ya calculada del rival, así que llama a `C` antes con margen de unos 20 cuadros.

## Cuerpo

| Llamada | Efecto |
| --- | --- |
| `pose(f, 'guardia', h=62)` | Intención que llega en `f`. Las demás claves la modifican |
| `key(f, lean=, bend=, head=, h=, a=(x, y), b=, st=(adelante, atrás))` | Ángulos en grados, adelante positivo. Manos desde el hombro. `l` y `m` son las piernas en el aire |
| `ir(f0, f1, x)`, `quieto(f)`, `x(f)` | Desplazar, fijar y leer la pelvis |
| `gira(f, face)`, `salta_a(f, x)` | Dar la vuelta pasando por el frente. Teletransporte |
| `brinca(f0, f1, x, altura)` | Salto con parábola |
| `empuja(f, distancia, tau)` | Sale disparado y frena por fricción. Más de 30 unidades: derrapa |
| `golpe(f, head=, bend=, lean=, h=, manos=(vx, vy))` | Impulso directo a los músculos |
| `guion(miembro, f0, f1, claves)` | Trayectoria exacta de un miembro |
| `airs.append((f0, f1))` | Sin apoyo: tú escribes `T['x']` y `T['h']` |
| `T['tono']`, `T['vida']` | 0.55 títere, 1 normal. Respiración: 0 inmóvil |

Poses: pie, guardia, baja, resorte, esprint, freno, derrape, chico, arco, cansado, rodilla, altivo, cubre, lista, fuera. Agrega las tuyas a `PZ`.

Puntos de un guion: `('w', x, altura)` mundo, `('s', x, y)` desde el hombro, `('h', x, y)` desde la cadera, `('p', x)` pisar, `('o',)` pose base. Modos de llegada: `s` suave, `h` a máxima velocidad, `f` frenando, `l` recta. Un cuarto valor curva el arco.

## Pelea

| Llamada | Notas |
| --- | --- |
| `pega(A, V, f, tipo, d, zona)` | tipos: jab, cruz, gancho, sube, codo, palma, frontal, lateral, giro, barrido, rodilla, hacha, alza |
| | zonas: cabeza, menton, pecho, panza, espalda, guardia |
| | `en=(x, y)` contacto fijo, `falla=True` sin impacto, `aire=True` coloca también la altura, `antes` cuadros de carga, `pw` fuerza, `pausa` cuadros congelados, `sigue=None` si encadenas otro golpe |
| `recibe(V, f, d, zona, push, pw, luego)` | Impulsos y retroceso, sigue de pie |
| `vuela(V, f, vx, vy, spin, gs, hasta, vuelve)` | Sale volando. `gs` menor que 1 lo suspende. `hasta` y `vuelve` lo regresan a sus poses |
| `EV` | Golpes y sonidos con cuadro, lugar y fuerza, para dibujar y sonorizar |
| `RAMPAS.append((a, b, fn))` | Cámara lenta entre dos cuadros sin mover el resto |
| `toma(a, b, quien=[A, B])`, `camara(n, M)` | Encuadre por caja suavizada |

Choque de puños: dos `pega` con el mismo `en`, el segundo con `falla=True`.

Combo aéreo: `vuela` hacia arriba, el atacante entra en `airs`, `pega(..., aire=True)` en cada golpe y otro `vuela` después de cada uno.

Levantarse: fija `x`, `h=36`, `rot=0` y la pose `rodilla` durante la caída, y da a `vuela` un `hasta` con `vuelve` de 20 a 40.

## Dibujo

`capas(a, f)` devuelve los contornos de atrás hacia adelante. `camino_svg(contorno)` da el trazado para SVG o Skia. En Canvas usa `cuerpo(c, J, anterior, estilo)` de `trazo.js`, como hace `ejemplo.py`.

## Límites

- `control.py` tolera 9 unidades de error en el contacto y 2 % de patinaje. No detecta cuerpos encimados ni poses feas.
- Un codo que cruza de lado se acorta unos cuadros. Se lee como giro en profundidad.
- Las armas se dibujan aparte: el motor sólo calcula su dirección en `J['wd']` desde la pista `wd`.
