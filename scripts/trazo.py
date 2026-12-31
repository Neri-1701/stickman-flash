"""trazo.py: contornos de los cuerpos como listas de puntos. Sirve para Skia, SVG, Cairo o Pillow. trazo.js es lo mismo para Canvas.
Une los puntos con curvas cuadráticas que pasan por los puntos medios; con rectas se notan las facetas de cerca."""
from cuerpo import *
def contorno(P, W_):
    """polígono de grosor variable con puntas redondas alrededor de una línea central"""
    L, R = [], []; n = len(P)
    for i in range(n):
        a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; m = math.hypot(dx, dy) or 1; w = W_[i]; L.append((P[i][0] - dy / m * w, P[i][1] + dx / m * w)); R.append((P[i][0] + dy / m * w, P[i][1] - dx / m * w))
        if i == 0: t0 = math.atan2(dy, dx)
        if i == n - 1: t1 = math.atan2(dy, dx)
    cap = lambda p, w, t: [(p[0] + math.cos(t + q) * w, p[1] + math.sin(t + q) * w) for q in (1.1, .55, 0, -.55, -1.1)]
    return L + cap(P[-1], W_[-1], t1) + R[::-1] + cap(P[0], W_[0], t0 + math.pi)
def camino_svg(pts):
    """atributo d de un <path> con el borde curvo"""
    m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); o = 'M%.1f %.1f' % m(pts[-1], pts[0])
    return o + ''.join('Q%.1f %.1f %.1f %.1f' % (*p, *m(p, q)) for p, q in zip(pts, pts[1:] + pts[:1])) + 'Z'
def linea(A, B, C_, k, v=(0, 0), q=.62):
    """hueso, articulación y hueso como una sola línea; v dobla los tramos en contra del movimiento"""
    vx, vy = v; m = math.hypot(vx, vy)
    if m > 1e-3: g = min(7 * k, m * .10) / m; vx *= -g; vy *= -g
    p1 = (lerp(A[0], B[0], q), lerp(A[1], B[1], q)); p2 = (lerp(C_[0], B[0], q), lerp(C_[1], B[1], q)); out = []
    for u in (0, .34, .68): b = 4 * u * (1 - u) * .35; out.append((lerp(A[0], p1[0], u) + vx * b, lerp(A[1], p1[1], u) + vy * b))
    for i in range(6): u = i / 5; w = 1 - u; b = .5 + .5 * math.sin(u * math.pi); out.append((w * w * p1[0] + 2 * u * w * B[0] + u * u * p2[0] + vx * b, w * w * p1[1] + 2 * u * w * B[1] + u * u * p2[1] + vy * b))
    for u in (.32, .66, 1): b = (1 - u) ** 1.2 * .8; out.append((lerp(p2[0], C_[0], u) + vx * b, lerp(p2[1], C_[1], u) + vy * b))
    return out
BR = (6.0, 5.7, 5.3, 5.0, 4.9, 4.9, 4.9, 5.0, 5.0, 4.8, 4.5, 5.0); PI = (6.4, 6.4, 6.0, 5.5, 5.3, 5.3, 5.4, 5.5, 5.4, 5.0, 4.6, 4.9)
def partes(a, J, Jp):
    """contornos de cada parte; Jp = articulaciones un instante antes, para la curva por arrastre"""
    k = a.k; f = J['f']; near = f >= 0; NA, FA_, NL, FL = ('a', 'b', 'l', 'm') if near else ('b', 'a', 'm', 'l'); out = {}
    vel = lambda q: (J[q][0] - Jp[q][0], J[q][1] - Jp[q][1])
    hv = vel('hip')
    for nm, q, root, W_ in (('bl', FA_, 's', BR), ('pl', FL, 'h', PI), ('pc', NL, 'h', PI), ('bc', NA, 's', BR)):
        v = vel(q + '2'); P = linea(J['s' + q] if root == 's' else J['hip'], J[q + '1'], J[q + '2'], k, (v[0] - hv[0], v[1] - hv[1])); out[nm] = (P, [w * k for w in W_])
    h, m, n = J['hip'], J['mid'], J['neck']; cx, cy = 2 * m[0] - (h[0] + n[0]) / 2, 2 * m[1] - (h[1] + n[1]) / 2; T = []
    for i in range(9): u = i / 8; w = 1 - u; T.append((w * w * h[0] + 2 * u * w * cx + u * u * n[0], w * w * h[1] + 2 * u * w * cy + u * u * n[1]))
    out['t'] = (T, [q * k for q in (6.6, 6.4, 6.2, 6.3, 6.7, 7.0, 6.8, 5.8, 5.0)]); return out
def capas(a, f, borde=2.4):
    """de atrás hacia adelante: (nombre, contorno del borde, contorno del relleno). La cabeza va después de 'pc' y antes de 'bc'"""
    J = a.at(f); D = partes(a, J, a.at(max(f - 1, a.f0)))
    return [(q, contorno(D[q][0], [w + borde * a.k ** .5 for w in D[q][1]]), contorno(*D[q])) for q in ('bl', 'pl', 't', 'pc', 'bc')]
