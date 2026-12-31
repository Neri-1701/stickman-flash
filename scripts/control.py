"""control.py: pase de control con números.  from control import informe; informe([a, b], N, pulso=10)"""
from pelea import *
JN = ('head', 'neck', 'a1', 'a2', 'b1', 'b2', 'l1', 'l2', 'm1', 'm2')
def patinaje(a, N):
    """apoyos plantados que se mueven más de 1 unidad entre cuadros; no cuenta los derrapes pedidos con empuja"""
    mal = n = 0
    for f in range(a.f0, N - 1):
        J, Q = a.at(f), a.at(f + 1)
        if f + 1 in a.tele or any(p < f + 1 <= q for p, q in a.patina): continue
        for i, z in enumerate(('l2', 'm2')):
            if J['pl'][i] and Q['pl'][i]: n += 1; mal += abs(Q[z][0] - J[z][0]) > 1
    return mal, n
def tirones(a, N, tope=60):
    """aceleraciones que no explica ningún contacto ni choque con el piso"""
    r = []; choca = [c[0] for c in CONTACTOS] + [b[0] for b in a.bounce]
    for f in range(a.f0 + 1, N - 1):
        if any(abs(f - c) < 7 for c in choca) or any(abs(f - t) < 3 for t in a.tele): continue
        P, J, Q = a.at(f - 1), a.at(f), a.at(f + 1)
        for z in JN:
            g = math.hypot(*(Q[z][i] - 2 * J[z][i] + P[z][i] for i in (0, 1))) / a.k
            if g > tope: r.append((f, z, round(g)))
    return r
def informe(actores, N, pulso=0, M=None):
    ok = True
    for i, a in enumerate(actores):
        m, n = patinaje(a, N); t = tirones(a, N); pc = 100 * m / max(n, 1); ok &= pc <= 2 and not t
        hun = [f for f in range(a.f0, N) if max(a.at(f)[z][1] for z in ('l2', 'm2', 'a2', 'b2', 'hip')) > 3 * a.k]; ok &= not hun
        print(f'{a.kind}: patina {pc:.1f}% de {n} apoyos, tirones {t[:8] or "ninguno"}, bajo el suelo {len(hun)}')
    for f, A, tip, t, V in CONTACTOS:
        e = math.dist(A.at(f)[tip], t); bien = e < 9 * A.k; ok &= bien
        if not bien: print(f'contacto {f} {A.kind} {tip}: a {e:.0f} unidades del blanco')
    print(len(CONTACTOS), 'contactos')
    if pulso: fuera = [c[0] for c in CONTACTOS if c[0] % pulso]; ok &= not fuera; print('fuera del pulso:', fuera or 'ninguno')
    if M: r = all(b >= a for a, b in zip(M, M[1:])) and all(abs(M[c[0]] - c[0]) < .3 for c in CONTACTOS); ok &= r; print('reloj monótono y contactos en su cuadro:', r)
    print('APROBADO' if ok else 'REVISAR'); return ok
