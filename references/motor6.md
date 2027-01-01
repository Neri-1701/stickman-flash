# Motor 6.0, referencia

Necesita Python con numpy. Figura de 165 unidades. Al escribir, y crece hacia arriba; al dibujar, las articulaciones salen con y hacia abajo y el suelo en 0. El tiempo se escribe en veinticuatroavos de segundo y se calcula a 60 cuadros.

## Un dibujo

`a = Vivo(x, f, kind, k, **pose)` crea un cuerpo en x mirando a f (1 o -1), con tamaño k. `a.d(t, **cambios)` escribe un dibujo en el instante t. `a.dd(t, (dt, cambios), ...)` escribe varios seguidos. Todo lo que no se escribe se hereda.

| Clave | Qué es |
| --- | --- |
| `f` | Hacia dónde mira |
| `h` | Altura de la cadera. De pie 76, guardia 66, agachado 30 |
| `L=(tronco, curva, cabeza)` | Grados. Positivo es hacia delante. Suma 360 por cada voltereta |
| `a`, `b` | Mano cercana y lejana desde el hombro: `(adelante, arriba)` |
| `l`, `m` | Pies. Un número es un pie plantado en esa x. `(x, y)` es un punto del mundo. `('h', adelante, arriba)` cuelga de la cadera |
| `('w', x, y)` | Mano clavada en un punto del mundo |
| `('j', otro, 'head', dx, dy)` | Miembro pegado a una articulación de otro cuerpo: golpes y agarres |
| `w` | Parte del peso sobre `l`, de 0 a 1 |
| `s` | Punto de apoyo cuando no hay pies plantados: caído, sentado |
| `tw` | Giro de hombros, de -1 a 1 |
| `ac='h'`, `ac='r'` | Llega a máxima velocidad; sale disparado (reacción) |
| `ea`, `eb` | Lado del codo |

La posición horizontal de la cadera no existe como dato. Sale del apoyo.

## Aire, empujones y reloj

- `a.vuela(t0, t1, alto=40)`: caída libre entre los dos instantes.
- `a.empuja(t, velocidad, d=2)`: impulso horizontal repartido en d veinticuatroavos.
- `a.clava((t, x), ...)`: en el aire, el centro de masa pasa por x en t. Sirve para mantener a alguien a golpes.
- `a.tempo(fn)`: cambia el reloj de todo lo escrito. `pulso(golpes, fin, A=.5)` conserva los instantes y frena en medio de cada tramo. `reloj200(golpes, fin, pulso=7.2)` además lleva los golpes al pulso; 7.2 es 200 por minuto y la fórmula es 1440 / ppm.
- `Mundo(N, *cuerpos).resuelve()` calcula todo junto. El último cuerpo va al frente.
- `modelos.redibuja(a, [(cuadro, miembro)], [(cuadro, fuerza, en_la_cabeza)])` cambia el modelo entre cuadros. Se llama después de resolver.
- `gestos.py` trae `corre`, `cae`, `levanta` y `sueltas`; `vivo.py` trae `camina`.

## Plantilla

    import sys; sys.path.insert(0, 'scripts')
    from gestos import *
    import modelos, ejemplo_html
    from hoja import hoja, parte
    A = Vivo(-44, 1, 'mac', h=68, L=(8, 14, -12), a=(28, -2), b=(14, -12), l=-22, m=-68)
    B = Vivo(60, -1, 'kro', k=1.1, h=74, L=(2, 6, -4), l=46, m=76)
    # carga atrás, pisa, conecta y se queda en la pose
    A.dd(4, (3, dict(w=.15, L=(-4, 10, -6), b=(-30, 6), tw=.8)), (2, dict(l=8, w=.6, h=64, L=(16, 12, -14))), (1, dict(w=.9, L=(30, 12, -20), b=('j', B, 'head', -12, -2), tw=-1, ac='h')), (6, dict(b=(40, 2))), (5, dict(L=(10, 14, -12), w=.5, b=(14, -12), tw=0)))
    B.d(10, ac='r'); B.dd(10, (2, dict(L=(-18, -16, -30), w=.1)), (3, dict(m=104, L=(4, 10, 0))), (6, dict(l=62, L=(2, 6, -4), w=.5)))
    B.empuja(10, 160)
    N = 72; G = [(10, A, 'b2', B, 1.2, 'head')]
    W = Mundo(N, B, A).resuelve(); parte(W, N, G)
    modelos.redibuja(A, [(25, 'b2')]); modelos.redibuja(B, [], [(25, 1.2, True)])
    ejemplo_html.escribe('pelea.html', W, G, N); hoja(W, range(0, N, 3), 'hoja.svg')

## Qué dice el parte

- **hilos**: porcentaje de cuadros con un pie en el suelo en que el movimiento exige un apoyo fuera de los pies. Es la medida del títere. La 5.0 daba entre 69 y 87 %. En el ejemplo, Mac queda en 28 %; quien recibe golpes sube, porque lo empujan de verdad.
- **quieto**: cuadros en que la cabeza casi no se mueve. En las referencias medidas ronda 36 a 39 %.
- **fuera de alcance**: cuadro y unidades que le faltan a un miembro. Corrige el apoyo, no estires el brazo.
