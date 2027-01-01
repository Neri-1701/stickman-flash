"""vivo.py: animador por dibujos, tipo Pivot, para que lo maneje una IA. El cuerpo se mueve DESDE EL SUELO.

Como en Pivot, cada dibujo hereda el anterior y sólo se escribe lo que cambia. 24 dibujos por segundo; se ve a 60 cuadros.
Lo que se escribe: dónde pisa cada pie, qué pie carga el peso, qué hacen tronco y manos.
Lo que NO se escribe: la posición de la cadera. Sale de la física:
   en el suelo   c - (H/g)*(c'' - F) = p     el centro de masa c es consecuencia del apoyo p (péndulo sobre el pie)
   en el aire    c'' = F y caída libre        sólo se puede caer; nada lo sostiene
Por eso el peso se carga antes de cada paso, las patadas se compensan y un empujón obliga a pisar."""
import math, numpy as np
from cuerpo import TOR, UA, FA, TH, SH, HR, RAD, LEG, ARM, lerp, clamp, smooth
GOLPE = [1.9, 2.3]   # con cuánta velocidad llega un golpe y sale una reacción
DPS, FPS = 24, 60; Q = FPS / DPS; GR = 1900.
MAS = dict(head=.09, tor=.49, ua=.03, fa=.02, th=.105, sh=.055)
ANG = ('t1', 't2', 'hd', 'ua', 'fa', 'ub', 'fb', 'tl', 'sl', 'tm', 'sm')

def seno(q): return math.cos(q), math.sin(q)
def ik(ox, oy, tx, ty, a, b, sg):
    """ángulos de los dos huesos (y hacia arriba). sg=+1 dobla como rodilla mirando a la derecha"""
    dx, dy = tx - ox, ty - oy; d = math.hypot(dx, dy); ov = max(0., d - (a + b)); d = clamp(d, abs(a - b) + 1, (a + b) * .9995); th = math.atan2(dy, dx)
    al = math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)); t1 = th + sg * al; ex, ey = ox + a * math.cos(t1), oy + a * math.sin(t1); return t1, math.atan2(oy + d * math.sin(th) - ey, ox + d * math.cos(th) - ex), ov
def curva(T, V, ac, t):
    """Hermite sin rebases entre dibujos. 'h' llega a toda velocidad; 'r' sale disparado"""
    T = np.asarray(T, float); V = np.asarray(V, float); n = len(T); V = V.reshape(n, -1); h = np.diff(T)[:, None]; d = np.diff(V, axis=0) / h; m = np.zeros_like(V)
    if n > 2:
        w1 = 2 * h[1:] + h[:-1]; w2 = h[1:] + 2 * h[:-1]; ok = d[:-1] * d[1:] > 0
        with np.errstate(divide='ignore', invalid='ignore'): m[1:-1] = np.where(ok, (w1 + w2) / (w1 / np.where(d[:-1] == 0, 1, d[:-1]) + w2 / np.where(d[1:] == 0, 1, d[1:])), 0)
    L, R = m.copy(), m.copy()
    for i, a in enumerate(ac):
        if a == 'h' and i: L[i] = GOLPE[0] * d[i - 1]; R[i] = R[i] * .4
        if a == 'r' and i < n - 1: R[i] = GOLPE[1] * d[i]; L[i] = 0
    t = np.clip(np.asarray(t, float), T[0], T[-1]); i = np.clip(np.searchsorted(T, t, 'right') - 1, 0, n - 2); H_ = (T[i + 1] - T[i])[:, None]; u = ((t - T[i]) / H_[:, 0])[:, None]; u2, u3 = u * u, u * u * u
    return (2 * u3 - 3 * u2 + 1) * V[i] + (u3 - 2 * u2 + u) * H_ * R[i] + (3 * u2 - 2 * u3) * V[i + 1] + (u3 - u2) * H_ * L[i + 1]

class Vivo:
    def __init__(s, /, x, f=1, kind='mac', k=1.0, var=0, **ini):
        s.kind, s.k, s.var = kind, k, var
        s.D = [dict(dict(t=0., f=f, h=76, L=(3, 5, -2), a=(12, -50), b=(-4, -54), l=x + 13 * f, m=x - 13 * f, w=.5, s=None, tw=0, ac=None, ea=1, eb=1, wd=-90), **ini)]
        s.cla = []; s.vue, s.imp, s.smear, s.capa, s.f0, s.f1, s.telas, s.J, s.con, s.bounce = [], [], [], 0, 0, 10 ** 6, {}, {}, [], []; s.ojos = lambda f: 1; s.aura = lambda f: 0; s.ver = lambda f: 1; s.T = dict(vida=lambda f: 1); s.hip = None; s.soltura = 1.
    def arma_en(s, f): w = getattr(s, 'arma', None); return w(f) if callable(w) else w
    def d(s, t, /, **kw):
        """un dibujo nuevo en el instante t (en veinticuatroavos); hereda todo lo que no se escriba"""
        u = dict(s.D[-1], ac=None, s=None); u.update(kw, t=float(t)); assert t > s.D[-1]['t'], (s.kind, t, s.D[-1]['t']); s.D.append(u); return s
    def dd(s, t, *R):
        """varios dibujos seguidos: cada uno es (cuánto después, cambios)"""
        for dt, kw in R: t += dt; s.d(t, **kw)
        return s
    def vuela(s, t0, t1, gs=1.0, alto=None): s.vue.append((t0, t1, gs if alto is None else ('alto', alto))); return s
    def clava(s, *P):
        """en el aire, un golpe cambia la trayectoria: el centro de masa pasa por x en t (el impulso lo pone la física)"""
        s.cla += P; return s
    def tempo(s, fn):
        """cambia el reloj de todo lo escrito: los dibujos se juntan en los golpes y se separan en medio"""
        for z in s.D: z['t'] = fn(z['t'])
        s.vue = [(fn(a), fn(b), g) for a, b, g in s.vue]; s.imp = [(fn(a), *q) for a, *q in s.imp]; s.cla = [(fn(a), x) for a, x in s.cla]; return s
    def empuja(s, t, vx, vy=0, d=2): s.imp.append((t, vx, vy, d)); return s
    # ---------- geometría
    def obj(s, D, q, hx, hy, S, M, f):
        """punto de mundo de una mano o un pie en un dibujo"""
        z = D[q]; k = s.k; pie = q in 'lm'
        if isinstance(z, (int, float)): return (z, 4. * k)
        if z[0] == 'w': return z[1], z[2]
        if z[0] == 'j':   # agarrado a otro cuerpo, o apuntándole
            o = z[1].punto(f, z[2]); return o[0] + (z[3] if len(z) > 3 else 0), o[1] + (z[4] if len(z) > 4 else 0)
        if z[0] == 'h': return hx + z[1] * k * D['f'], hy + z[2] * k
        if pie: return z[0], z[1] + 4 * k
        return S[0] + z[0] * k * D['f'], S[1] + z[1] * k
    def punto(s, f, q):
        J = s.J.get(int(clamp(round(f), 0, max(s.J) if s.J else 0))) if s.J else None
        if J is None: x = s._x0(f); return (x, 75.) if q == 'hip' else (x, 110.) if q != 'head' else (x, 155.)
        return J[q][0], -J[q][1]
    def _x0(s, f): return s._apoyo(min((u for u in s.D if s._apoyo(u) is not None), key=lambda u: abs(u['t'] * Q - f)))
    def _apoyo(s, z):
        if z['s'] is not None: return z['s']
        P = [(z[q], w) for q, w in (('l', z['w']), ('m', 1 - z['w'])) if isinstance(z[q], (int, float))]
        if not P: return None
        if len(P) == 1: return P[0][0]
        return sum(a * b for a, b in P)
    def tronco(s, hx, hy, t1, t2, hd, f):
        k = s.k; m = (hx + math.sin(t1) * TOR * .5 * k, hy + math.cos(t1) * TOR * .5 * k); n = (m[0] + math.sin(t2) * TOR * .5 * k, m[1] + math.cos(t2) * TOR * .5 * k); S = (lerp(m[0], n[0], .74), lerp(m[1], n[1], .74)); return m, n, S, (n[0] + math.sin(hd) * (HR + 1) * k, n[1] + math.cos(hd) * (HR + 1) * k)
    def pose(s, n, V, hx, hy, f, tw, fija):
        """articulaciones del cuadro n a partir de los ángulos; fija = miembros clavados a un punto"""
        k = s.k; m, nk, S, he = s.tronco(hx, hy, V[0], V[1], V[2], f); J = dict(hip=(hx, hy), mid=m, neck=nk, sh=S, head=he); ov = 0
        for q, i, L1, L2, O in (('a', 3, UA, FA, S), ('b', 5, UA, FA, S), ('l', 7, TH, SH, (hx, hy)), ('m', 9, TH, SH, (hx, hy))):
            a1, a2 = V[i], V[i + 1]
            if q in 'ab':
                O = (S[0] + tw * 7 * k * (1 if q == 'a' else -1), S[1]); J['s' + q] = O
            if q in fija:
                x, y = fija[q][:2]
                if q in 'ab':   # el hombro acompaña a la mano que alcanza
                    dx, dy = x - O[0], y - O[1]; D_ = math.hypot(dx, dy) or 1; e = clamp((D_ - ARM * k * .9) / (ARM * k * .25)) * 9 * k; O = (O[0] + dx / D_ * e, O[1] + dy / D_ * e); J['s' + q] = O
                a1, a2, o = ik(*O, x, y, L1 * k, L2 * k, f * (1 if q in 'lm' else -1) * (fija[q][2] if len(fija[q]) > 2 else 1)); ov = max(ov, o)
            J[q + '1'] = (O[0] + math.cos(a1) * L1 * k, O[1] + math.sin(a1) * L1 * k); J[q + '2'] = (J[q + '1'][0] + math.cos(a2) * L2 * k, J[q + '1'][1] + math.sin(a2) * L2 * k)
        return J, ov
    def masa(s, J):
        X = lambda p, q, u=.5: (lerp(J[p][0], J[q][0], u), lerp(J[p][1], J[q][1], u)); P = [(J['head'], MAS['head']), (X('hip', 'mid'), MAS['tor'] * .46), (X('mid', 'neck'), MAS['tor'] * .54)]
        for q in 'ab': P += [(X('s' + q, q + '1'), MAS['ua']), (X(q + '1', q + '2', .6), MAS['fa'])]
        for q in 'lm': P += [(X('hip', q + '1'), MAS['th']), (X(q + '1', q + '2', .6), MAS['sh'])]
        M = sum(w for _, w in P); return sum(p[0] * w for p, w in P) / M, sum(p[1] * w for p, w in P) / M

def reloj200(anclas, fin, pulso=7.2, vel=1.12, A=.5, medio=.5):
    """los golpes caen en el pulso o en su mitad. Entre golpe y golpe el tiempo frena a la mitad y se acelera hacia los extremos"""
    X = [0.] + sorted(set(anclas)); Y = [0.]
    for a, b in zip(X, X[1:]): Y.append(Y[-1] + max(medio, round((b - a) / vel / pulso / medio) * medio) * pulso)
    X.append(fin); Y.append(Y[-1] + (fin - X[-2]) / vel)
    def fn(t):
        i = max(0, min(len(X) - 2, int(np.searchsorted(X, t, 'right')) - 1)); u = (t - X[i]) / (X[i + 1] - X[i]); q = A if 0 < i < len(X) - 2 else 0
        if i == 0: return lerp(Y[0], Y[1], u)
        if i == len(X) - 2: return lerp(Y[i], Y[i + 1], u)
        return lerp(Y[i], Y[i + 1], u - q * math.sin(2 * math.pi * u) / (2 * math.pi))
    return fn
def pulso(anclas, fin, A=.5):
    """los golpes se quedan donde se escribieron; entre golpe y golpe el tiempo frena en medio y se acelera en los extremos"""
    X = [0.] + sorted(set(float(a) for a in anclas if a > 0)) + [float(fin)]
    def fn(t):
        i = max(0, min(len(X) - 2, int(np.searchsorted(X, t, 'right')) - 1)); a, b = X[i], X[i + 1]; u = (t - a) / (b - a); q = A if b - a < 30 and 0 < i < len(X) - 2 else 0
        return a + (b - a) * (u - q * math.sin(2 * math.pi * u) / (2 * math.pi)) if u <= 1 else t
    return fn
def camina(a, t, pasos, /, dt=7., h=75, L=(3, 5, -3), br=16, **kw):
    """pasos = dónde pisa cada pie. Talón, apoyo completo, pasa el otro pie"""
    b = 360 * round(a.D[-1]['L'][0] / 360); f = a.D[-1]['f']; q = 'm' if isinstance(a.D[-1]['l'], (int, float)) and isinstance(a.D[-1]['m'], (int, float)) and (a.D[-1]['l'] - a.D[-1]['m']) * (1 if pasos[-1] > a.D[-1]['m'] else -1) > 0 else 'l'
    for i, x in enumerate(pasos):
        o = 'm' if q == 'l' else 'l'; sg = 1 if q == 'l' else -1; w = 1 if o == 'l' else 0; z = dict(a=(4 - br * sg, -54), b=(-2 + br * sg, -54)) if br else {}
        a.d(t + dt * .35, **dict(dict({q: ('h', -6, -66 + (77 - h)), 'w': w, 'h': h + 1.5, 'L': (b + L[0], L[1], L[2])}), **kw)); a.d(t + dt, **dict(dict({q: x, 'w': .5, 'h': h - 1, 'L': (b + L[0] + 1.5, L[1], L[2])}, **z), **kw)); t += dt; q = o
    return t
class Mundo:
    """todos los cuerpos se resuelven juntos: un golpe o un agarre depende de los dos"""
    def __init__(s, N, *A): s.N, s.A = N, A
    def resuelve(s, vueltas=7):
        for a in s.A: s.prepara(a)
        for v in range(vueltas):
            for a in s.A: s.paso(a, v, v == vueltas - 1)
        for a in s.A: s.acaba(a)
        return s
    def prepara(s, a):
        N = s.N + 16
        if a.D[-1]['t'] * Q < N: a.d(N / Q + 1)
        a.T_ = [z['t'] * Q for z in a.D]; a.n = np.arange(N, dtype=float); ac = [z['ac'] for z in a.D]; a.ac = ac
        a.hh = curva(a.T_, [z['h'] * a.k for z in a.D], [None if x == 'h' else x for x in ac], a.n)[:, 0]
        a.fc = np.array([next(z['f'] for z, t in zip(reversed(a.D), reversed(a.T_)) if t <= n + .01) for n in a.n]); a.tw = curva(a.T_, [z['tw'] for z in a.D], ac, a.n)[:, 0]; a.wd = curva(a.T_, [z['wd'] for z in a.D], ac, a.n)[:, 0]
        # apoyo: el peso pasa de un pie al otro
        P = [(t, a._apoyo(z)) for t, z in zip(a.T_, a.D)]; P = [q for q in P if q[1] is not None]; a.p = np.interp(a.n, [q[0] for q in P], [q[1] for q in P]); a.p = np.convolve(np.pad(a.p, 3, 'edge'), [.06, .12, .2, .24, .2, .12, .06], 'valid')
        a.air = np.zeros(N, bool)
        for t0, t1, gs in a.vue: a.air |= (a.n > t0 * Q) & (a.n < t1 * Q)
        a.F = np.zeros(N)
        for t, vx, vy, d in a.imp:
            i = int(round(t * Q)); m = max(1, int(d * Q)); w = np.linspace(1, .15, m); w /= w.sum()
            for j in range(m):
                if i + j < N: a.F[i + j] += vx * w[j] * FPS
        a.ofx = np.zeros(N); a.ofy = np.full(N, 24. * a.k); a.hy = a.hh.copy(); a.c = a.p.copy(); a.hx = a.p.copy()
    def paso(s, a, v, fin):
        N = len(a.n); dt = 1 / FPS; g = GR
        # 1. el centro de masa a partir del apoyo
        H = np.clip(a.hy + a.ofy, 20, 200) / g; A = np.zeros((3, N)); b = np.empty(N)
        fijo = {int(round(t * Q)): x for t, x in a.cla}
        for n in range(N):
            if n in fijo: A[1, n] = 1; b[n] = fijo[n]; continue
            if n in (0, N - 1): A[1, n] = 1; b[n] = a.p[n]; continue
            if a.air[n]: q = 1 / dt ** 2; A[0, n + 1], A[1, n], A[2, n - 1], b[n] = q, -2 * q, q, a.F[n]
            else: q = H[n] / dt ** 2; A[0, n + 1], A[1, n], A[2, n - 1], b[n] = -q, 1 + 2 * q, -q, a.p[n] - H[n] * a.F[n]
        # Thomas
        cp = np.zeros(N); dp = np.zeros(N); cp[0] = 0; dp[0] = b[0]
        for n in range(1, N):
            lo = A[2, n - 1]; m = A[1, n] - lo * cp[n - 1]; cp[n] = (A[0, n + 1] / m) if n < N - 1 else 0; dp[n] = (b[n] - lo * dp[n - 1]) / m
        c = np.empty(N); c[-1] = dp[-1]
        for n in range(N - 2, -1, -1): c[n] = dp[n] - cp[n] * c[n + 1]
        a.c = c; a.hx = c - a.ofx; a.hy = a.hh.copy()
        for t0, t1, gs in a.vue:   # en el aire el centro de masa cae libre
            i, j = int(math.floor(t0 * Q)), int(math.ceil(t1 * Q)); y0, y1 = a.hh[i] + a.ofy[i], a.hh[j] + a.ofy[j]; T = (j - i) * dt
            for n in range(i, j + 1): u = (n - i) / (j - i); a.hy[n] = lerp(y0, y1, u) + (4 * gs[1] if isinstance(gs, tuple) else .5 * g * gs * T * T) * u * (1 - u) - a.ofy[n]
        # 2. ángulos en cada dibujo
        V = []; 
        for t, z in zip(a.T_, a.D):
            n = min(t, N - 1); hx, hy = np.interp(n, a.n, a.hx), np.interp(n, a.n, a.hy); f = z['f']; t1, t2, hd = z['L'][0], z['L'][0] + z['L'][1], sum(z['L']); R = [t1 * RAD * f, t2 * RAD * f, hd * RAD * f]; m, nk, S, he = a.tronco(hx, hy, *R, f); tw = z['tw'] * f
            for q, L1, L2, O in (('a', UA, FA, (S[0] + tw * 7 * a.k, S[1])), ('b', UA, FA, (S[0] - tw * 7 * a.k, S[1])), ('l', TH, SH, (hx, hy)), ('m', TH, SH, (hx, hy))):
                x, y = a.obj(z, q, hx, hy, S, m, t); R += ik(*O, x, y, L1 * a.k, L2 * a.k, f * (1 if q in 'lm' else -z['e' + q]))[:2]
            V.append(R)
        V = np.unwrap(np.array(V), axis=0); a.V = curva(a.T_, V, a.ac, a.n); a.K = V
        if fin: s.suelta(a)
        # 3. cuadro por cuadro: pies clavados donde pisan, manos donde agarran
        a.J = J0 = {}; a.over = []; ox, oy = np.empty(N), np.empty(N); i = 0
        for n in range(N):
            while i < len(a.T_) - 2 and a.T_[i + 1] <= n: i += 1
            z, y = a.D[i], a.D[i + 1]; u = clamp((n - a.T_[i]) / (a.T_[i + 1] - a.T_[i])); fj = {}; f = a.fc[n]
            for q in 'lmab':
                p, r = z[q], y[q]; e = (z['e' + q] if q in 'ab' else 1)
                if q in 'lm' and isinstance(p, (int, float)) and isinstance(r, (int, float)):
                    if p == r: fj[q] = (p, 4. * a.k)
                    else: fj[q] = (lerp(p, r, smooth(u)), 4. * a.k)          # derrape
                elif isinstance(p, tuple) and p[0] in ('w', 'j') and isinstance(r, tuple) and r[0] == p[0] and (p[0] == 'w' or p[1:3] == r[1:3]):
                    P0, P1 = a.obj(z, q, 0, 0, (0, 0), 0, n), a.obj(y, q, 0, 0, (0, 0), 0, n); fj[q] = (lerp(P0[0], P1[0], smooth(u)), lerp(P0[1], P1[1], smooth(u)), e)
            J, ov = a.pose(n, a.V[n], a.hx[n], a.hy[n], f, a.tw[n] * f, fj)
            hun = max(HR * a.k - J['head'][1], 6 * a.k - J['neck'][1], 6 * a.k - J['mid'][1], 6 * a.k - J['hip'][1])
            if hun > 0: J, ov = a.pose(n, a.V[n], a.hx[n], a.hy[n] + hun, f, a.tw[n] * f, fj)   # el piso empuja: nada se hunde
            if ov > 2: a.over.append((n, round(ov)))
            for q in ('l2', 'm2', 'a2', 'b2', 'l1', 'm1', 'a1', 'b1'):   # nada atraviesa el piso
                if J[q][1] < 4 * a.k and (q[0] not in fj or q[1] == '1'): J[q] = (J[q][0], 4 * a.k)
            cx, cy = a.masa(J); ox[n], oy[n] = cx - a.hx[n], cy - a.hy[n]; J0[n] = {k: (v[0], -v[1]) for k, v in J.items()}; J0[n]['pl'] = ('l' in fj, 'm' in fj); J0[n]['f'] = float(f); J0[n]['fj'] = frozenset(fj)
        ker = np.exp(-.5 * (np.arange(-6, 7) / 2.2) ** 2); ker /= ker.sum(); sm = lambda x: np.convolve(np.pad(x, 6, 'edge'), ker, 'valid'); al = 1. if v == 0 else .6
        a.ofx = lerp(a.ofx, sm(ox), al); a.ofy = lerp(a.ofy, sm(oy), al)
    def suelta(s, a):
        """músculo: los extremos pasan la velocidad de dentro hacia fuera y llegan con retraso; en el contacto todo es exacto"""
        N = len(a.n); con = np.zeros(N)
        for t, x in zip(a.T_, a.ac):
            if x == 'h': con = np.maximum(con, np.clip(1 - np.abs(a.n - t) / 6, 0, 1))
        for i, w, z in ((2, 26, .5), (4, 30, .5), (6, 30, .5), (3, 42, .6), (5, 42, .6), (1, 46, .6)):
            tg = a.V[:, i]; ad = 2 * z / w * FPS * .85; tg = np.interp(a.n + ad, a.n, tg); x, v_ = tg[0], 0.; o = np.empty(N)
            for n in range(N):
                o[n] = x
                for _ in range(4): v_ += (w * w * (tg[n] - x) - 2 * z * w * v_) / FPS / 4; x += v_ / FPS / 4
            a.V[:, i] = a.V[:, i] * con + (a.soltura * o + (1 - a.soltura) * a.V[:, i]) * (1 - con)
        t = a.n / FPS; a.V[:, 1] += np.sin(t * 3.1 + a.var) * .018; a.V[:, 2] += np.sin(t * 3.1 + a.var - .8) * .02
    def acaba(s, a):
        for n, J in a.J.items():
            u = (J['head'][0] - J['neck'][0], J['head'][1] - J['neck'][1]); q = math.hypot(*u) or 1; J['up'] = (u[0] / q, u[1] / q); al = a.wd[n] * RAD; J['wd'] = (math.cos(al) * J['f'], -math.sin(al)); J['loc'] = None; J['shl'] = (0, 0)
        def at(f, a=a, mx=len(a.J) - 1):
            f = clamp(f, 0, mx); i = int(f); u = f - i
            if u < 1e-3 or i == mx: return a.J[i]
            A, B = a.J[i], a.J[i + 1]; return {k: ((lerp(v[0], B[k][0], u), lerp(v[1], B[k][1], u)) if isinstance(v, tuple) and k not in ('pl', 'cab') else v) for k, v in A.items()}
        a.at = at; a.compile = lambda N: a; a.N = s.N

# ---------- detector de hilos: ¿el suelo puede sostener este movimiento, o alguien tira de él desde arriba?
def hilos(at, N, k=1., g=GR, tol=14):
    """porcentaje de cuadros con un pie en el suelo en que el punto de apoyo que exige el movimiento cae fuera de los pies"""
    M = Vivo(0, k=k); C = []; P = []
    for n in range(N):
        J = at(n); Y = {q: (v[0], -v[1]) for q, v in J.items() if isinstance(v, tuple) and len(v) == 2 and q not in ('pl', 'wd', 'up', 'shl')}
        for q in 'ab': Y.setdefault('s' + q, Y['sh'])
        C.append(M.masa(Y)); P.append([Y[q][0] for q in ('l2', 'm2') if Y[q][1] < 7 * k])
    C = np.array(C); ker = np.ones(5) / 5; X = np.convolve(np.pad(C[:, 0], 2, 'edge'), ker, 'valid'); ac = np.zeros(N); ac[1:-1] = (X[2:] - 2 * X[1:-1] + X[:-2]) * FPS ** 2; mal = []; tot = 0
    for n in range(2, N - 2):
        if not P[n]: continue
        tot += 1; z = C[n, 0] - C[n, 1] / g * ac[n]; lo, hi = min(P[n]) - tol * k, max(P[n]) + tol * k
        if z < lo or z > hi: mal.append((n, max(lo - z, z - hi)))
    return 100 * len(mal) / max(1, tot), (np.median([m[1] for m in mal]) if mal else 0), tot
