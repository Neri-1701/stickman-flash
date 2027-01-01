"""hoja.py: los ojos del animador. Hoja de poses en SVG con papel cebolla, y parte con números. Biblioteca estándar."""
import math
from vivo import Q, hilos
COL = dict(mac='#25dafa', maton='#ff5a72', kro='#ff264c', novia='#ff8ac0')
def figura(a, n, al=1.):
    J = a.at(n); k = a.k; c = COL.get(a.kind, '#dddddd'); p = lambda *q: ' '.join('%.1f,%.1f' % J[z][:2] for z in q); far, near = (('b', 'm'), ('a', 'l')) if J['f'] > 0 else (('a', 'l'), ('b', 'm')); o = ['<g opacity="%.2f" fill="none" stroke="%s" stroke-linecap="round" stroke-linejoin="round" stroke-width="%.1f">' % (al, c, 9.5 * k)]
    o += ['<polyline opacity=".45" points="%s"/>' % p(*q) for q in (('s' + far[0], far[0] + '1', far[0] + '2'), ('hip', far[1] + '1', far[1] + '2'))] + ['<polyline points="%s"/>' % p(*q) for q in (('hip', near[1] + '1', near[1] + '2'), ('hip', 'mid', 'neck'), ('s' + near[0], near[0] + '1', near[0] + '2'))]
    return ''.join(o) + '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="none"/></g>' % (*J['head'], 17 * k, c)
def hoja(M, ns, out, cols=8, w=240, h=190, ancho=420, x=None, cebolla=3):
    """una viñeta por cuadro; detrás, los mismos cuerpos 'cebolla' cuadros antes"""
    z = w / ancho; o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" style="background:#1c1e2c">' % (cols * w, -(-len(ns) // cols) * h)]
    for i, n in enumerate(ns):
        cx = M.A[-1].at(n)['hip'][0] if x is None else x; X, Y = i % cols * w, i // cols * h; o.append('<svg x="%d" y="%d" width="%d" height="%d"><g transform="translate(%.1f %.1f) scale(%.3f)"><path d="M-9999 0H9999" stroke="#667" stroke-width="2"/>' % (X, Y, w - 2, h - 2, w / 2 - cx * z, h - 22, z) + ''.join(figura(a, max(0, n - cebolla), .25) for a in M.A) + ''.join(figura(a, n) for a in M.A) + '</g><text x="5" y="16" fill="#0f6" font-family="sans-serif" font-size="13">%d</text></svg>' % n)
    open(out, 'w', encoding='utf-8').write(''.join(o) + '</svg>')
def parte(M, N, G=()):
    """hilos = cuadros apoyados en que el suelo no podría sostener el movimiento. G = (t, quién, miembro, a quién, fuerza, zona)"""
    for a in M.A:
        h = hilos(a.at, N, a.k); print('%-6s hilos %2.0f%%  quieto %2.0f%%  fuera de alcance %s' % (a.kind, h[0], 100 * sum(math.dist(a.at(n)['head'], a.at(n - 1)['head']) < 2.5 for n in range(1, N)) / N, [(n, o) for n, o in a.over if n < N and o > 6][:8] or 'nada'))
    mal = []
    for t, X, tip, V, pw, z in G:
        if X and V and tip in ('a2', 'b2', 'l2', 'm2') and z in V.J[0]: d = math.dist(X.punto(t * Q, tip), V.punto(t * Q, z)); d > 30 and mal.append((round(t * Q), X.kind, tip, round(d)))
    G and print(len(G), 'acentos; golpes a más de 30 unidades del blanco:', mal or 'ninguno')
