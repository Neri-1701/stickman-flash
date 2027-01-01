"""modelos.py: el muñeco cambia de modelo entre cuadros, como cuando se redibuja a mano.
Los huesos no miden siempre lo mismo: se estiran al salir disparados, se encogen al recogerse o al girar hacia la cámara,
el torso se aplasta al caer y los miembros van de goma (sueltos) a rectos (tensos). Pies apoyados, agarres y contactos no se mueven."""
import math, numpy as np
from cuerpo import HR, UA, FA, TH, SH, clamp, lerp, smooth
FUERZA = 1.25
def suav(x, w=(.06, .24, .4, .24, .06)): return np.convolve(np.pad(x, len(w) // 2, 'edge'), w, 'valid')
def redibuja(a, golpes=(), recibe=(), F=None):
    """golpes = [(cuadro, miembro)] de este cuerpo; recibe = [(cuadro, fuerza, en_la_cabeza)]"""
    F = FUERZA if F is None else F; N = len(a.J); k = a.k; P = {q: np.array([a.J[n][q] for n in range(N)], float) for q in ('hip', 'mid', 'neck', 'sh', 'head', 'sa', 'sb', 'a1', 'a2', 'b1', 'b2', 'l1', 'l2', 'm1', 'm2')}
    V = {q: np.gradient(v, axis=0) for q, v in P.items()}; n_ = np.arange(N); fc = np.array([a.J[n]['f'] for n in range(N)]); fl = [i for i in range(1, N) if fc[i] * fc[i - 1] < 0]
    giro = np.zeros(N)
    for i in fl: giro = np.maximum(giro, np.exp(-((n_ - i + .5) / 3.2) ** 2))
    suelto = np.zeros(N); cab = np.zeros(N); cabS = np.zeros(N)
    for f, pw, c in recibe:
        w = np.where(n_ >= f, np.exp(-(n_ - f) / 9.), 0); suelto = np.maximum(suelto, w * min(1, .5 + .35 * pw))
        if c: w2 = np.where(n_ >= f, np.exp(-(n_ - f) / 4.), 0); cab = np.maximum(cab, w2 * min(.26, .15 * pw))
    # torso: se estira cuando viaja a lo largo de sí mismo y se aplasta cuando algo lo frena de golpe
    ax = P['neck'] - P['hip']; L = np.maximum(np.hypot(*ax.T), 1e-6); u = ax / L[:, None]; va = np.abs((V['neck'] * u).sum(1)) / k; vy = V['hip'][:, 1] / k
    fren = np.zeros(N)
    for n in range(3, N): fren[n] = max(fren[n - 1] * .8, clamp((max(vy[n - 3:n + 1]) - vy[n] - 2.5) / 9) if vy[max(0, n - 4):n].max(initial=0) > 2.5 else 0)
    T = 1 + F * (np.clip(.016 * (va - 3), 0, .17) - .17 * fren - .10 * giro); T = suav(T); pr = np.stack([-u[:, 1], u[:, 0]], 1); vp = ((V['neck'] - V['hip']) * pr).sum(1) / k; cur = suav(np.clip(-.55 * vp, -7, 7)) * F
    D = {}
    for q in ('mid', 'neck', 'sh', 'head'): al = ((P[q] - P['hip']) * u).sum(1); al = np.minimum(al, L * 1.02); D[q] = P[q] + u * (al * (T - 1))[:, None] + (pr * (cur * k)[:, None] if q == 'mid' else 0)
    dS = D['sh'] - P['sh']; Ws, Qs, Dr = [{} for _ in range(N)], [{} for _ in range(N)], [{} for _ in range(N)]
    for q, O, Lt in (('a', 'sa', UA + FA), ('b', 'sb', UA + FA), ('l', 'hip', TH + SH), ('m', 'hip', TH + SH)):
        fijo = np.array([1. if q in a.J[n].get('fj', ()) else 0. for n in range(N)])
        for f, tip in golpes:
            if tip[0] == q: fijo = np.maximum(fijo, np.clip(1 - np.abs(n_ - f) / 2.5, 0, 1))
        fijo = np.maximum(fijo, suav(fijo)); R0 = P[q + '2'] - P[O]; d = np.maximum(np.hypot(*R0.T), 1e-6); r = R0 / d[:, None]; ext = d / (Lt * k); vr = ((V[q + '2'] - V[O]) * r).sum(1) / k
        # recogido = más corto; disparado = más largo; girando = escorzo
        s = 1 + F * (-.24 * np.clip((.80 - ext) / .45, 0, 1) + np.clip(.019 * (vr - 3), -.10, .27) + .07 * np.clip((ext - .93) / .07, 0, 1) - .30 * giro); s = suav(s)
        s1 = lerp(s, np.ones(N), fijo); Ob = D['sh'] - P['sh'] + P[O] if q in 'ab' else P['hip']; B2 = Ob + R0 * s1[:, None]; B2 = B2 * (1 - fijo)[:, None] + P[q + '2'] * fijo[:, None]
        g = P[q + '1'] - P[O]; lon = (g * r).sum(1)[:, None] * r; lat = g - lon; R1 = B2 - Ob; d1 = np.maximum(np.hypot(*R1.T), 1e-6); B1 = Ob + lon * (d1 / d)[:, None] + lat * (np.minimum(s, 1.08) ** 1.3)[:, None]
        B1[:, 1] = np.minimum(B1[:, 1], -4 * k); B2[:, 1] = np.minimum(B2[:, 1], -4 * k); D[q + '1'], D[q + '2'] = B1, B2
        if q in 'ab': D[O] = Ob
        w = np.clip(1 / np.sqrt(np.clip(lerp(s, s1, .5), .7, 1.35)), .87, 1.13); ten = smoothv((ext - .84) / .14) * (1 - .8 * suelto); tens = lerp(.30, .66, ten)
        for n in range(N): Ws[n][q] = float(w[n]); Qs[n][q] = float(tens[n]); Dr[n][q] = 1 + 1.1 * float(suelto[n])
    wt = np.clip(1 / np.sqrt(T), .9, 1.12)
    for n in range(N):
        J = dict(a.J[n]); J['hueso'] = a.J[n]
        for q, v in D.items(): J[q] = (float(v[n][0]), float(v[n][1]))
        Ws[n]['t'] = float(wt[n]); x, y = J['head'][0] - J['neck'][0], J['head'][1] - J['neck'][1]; m = math.hypot(x, y) or 1; J['up'] = (x / m, y / m); J['W'], J['Qc'], J['Dr'] = Ws[n], Qs[n], Dr[n]; vh = V['head'][n] / k; sp = math.hypot(*vh)
        J['cab'] = (float(F * (clamp((sp - 9) / 60, 0, .15) + cab[n])), math.atan2(vh[1], vh[0]) if sp > .5 else 0.); a.J[n] = J
    return a
def smoothv(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
