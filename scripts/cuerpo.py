"""cuerpo.py: motor de cuerpos con masa. Sólo usa la biblioteca estándar.
Cuerpos con masa. Las poses son INTENCIONES: cada una llega a un músculo (resorte amortiguado) y el
cuerpo la alcanza con retraso, se pasa un poco y asienta. Los golpes entran como impulsos.

Orden de cálculo por personaje (compile):
  1. pistas        claves de intención (Tr)
  2. balance       el tronco se inclina hacia donde acelera la pelvis
  3. músculos      resortes de tronco, espalda, cuello y altura, más impulsos de los golpes
  4. pies          apoyos fijos en el mundo; dan pasos solos cuando la pelvis se aleja
  5. manos         masa en el mundo unida al hombro: se arrastran, latiguean y se asientan
  6. caídas        cuerpo de partículas con tono muscular (rag) y regreso a la pose (levanta)
Unidades: figura de 165. y del mundo crece hacia abajo, el suelo es 0. 60 cuadros por segundo."""
import math, random
RAD = math.pi / 180
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, u): return a + (b - a) * u
def smooth(u): u = clamp(u); return u * u * (3 - 2 * u)
FP = 60
TOR, UA, FA, TH, SH, HR = 62., 31., 31., 39., 40., 17.
LEG, ARM = TH + SH, UA + FA
G = 2100.0

class Tr:
    """Pista. s=paso con inercia, f=freno, h=llega a máxima velocidad, l=recta.
    hold: la intención se sostiene y sólo cambia en los últimos 'hold' cuadros antes de la clave."""
    def __init__(s, v, hold=0): s.k = [(-9999, float(v), 'f')]; s.hold = hold
    def set(s, f, v, m='s'): s.k = [q for q in s.k if q[0] != f] + [(f, float(v), m)]; s.k.sort(key=lambda q: q[0])
    def wipe(s, a, b=1e9): s.k = [q for q in s.k if not a <= q[0] <= b]
    def __call__(s, f):
        K = s.k
        if f >= K[-1][0]: return K[-1][1]
        lo, hi = 0, len(K) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if K[m][0] <= f: lo = m
            else: hi = m
        i = lo; a, b = K[i], K[i + 1]; h = b[0] - a[0]
        if h > 9000: return b[1]
        if s.hold and h > s.hold:
            if f <= b[0] - s.hold: return a[1]
            u = (f - b[0] + s.hold) / s.hold; return lerp(a[1], b[1], u * u * (3 - 2 * u))
        dl = (b[1] - a[1]) / h
        if a[2] == 'l' and b[2] in 'lh' or b[2] == 'l': return a[1] + dl * (f - a[0])
        def slope(j):
            if j <= 1 or j >= len(K) - 1 or K[j][2] in 'fh': return 0.0
            h0 = K[j][0] - K[j - 1][0]; h1 = K[j + 1][0] - K[j][0]
            d0 = (K[j][1] - K[j - 1][1]) / h0; d1 = (K[j + 1][1] - K[j][1]) / h1
            if d0 * d1 <= 0: return 0.0
            w1, w2 = 2 * h1 + h0, h1 + 2 * h0; return (w1 + w2) / (w1 / d0 + w2 / d1)
        m0 = slope(i); m1 = 2.6 * dl if b[2] == 'h' else slope(i + 1)
        u = (f - a[0]) / h; u2 = u * u; u3 = u2 * u
        return (2 * u3 - 3 * u2 + 1) * a[1] + (u3 - 2 * u2 + u) * h * m0 + (-2 * u3 + 3 * u2) * b[1] + (u3 - u2) * h * m1

# h=altura de pelvis; lean, bend, head en grados (adelante +); a, b = manos desde el hombro (frente, arriba); st = pies
PZ = dict(
    pie=dict(h=79, lean=1, bend=3, head=1, a=(7, -57), b=(-7, -56), st=(10, -10)),
    guardia=dict(h=69, lean=9, bend=14, head=-10, a=(37, 8), b=(22, -4), st=(27, -31)),
    baja=dict(h=54, lean=20, bend=20, head=-24, a=(38, -10), b=(12, -24), st=(36, -40)),
    resorte=dict(h=41, lean=42, bend=24, head=-44, a=(20, -46), b=(-34, -34), st=(34, -38)),
    esprint=dict(h=66, lean=38, bend=12, head=-26, a=(30, -22), b=(-34, -30), st=(14, -14)),
    freno=dict(h=50, lean=-16, bend=22, head=6, a=(34, -8), b=(-34, 14), st=(44, -22)),
    derrape=dict(h=36, lean=30, bend=26, head=-34, a=(12, -56), b=(-44, 20), st=(40, -42)),
    chico=dict(h=33, lean=50, bend=30, head=-38, a=(26, -40), b=(-4, -44), st=(28, -36)),
    arco=dict(h=60, lean=-34, bend=-22, head=8, a=(30, 0), b=(-40, -8), st=(34, -24)),
    cansado=dict(h=64, lean=30, bend=26, head=6, a=(20, -50), b=(8, -54), st=(26, -28)),
    rodilla=dict(h=37, lean=22, bend=26, head=8, a=(24, -48), b=(-6, -52), st=(28, -34)),
    altivo=dict(h=81, lean=-4, bend=-5, head=6, a=(3, -58), b=(-10, -54), st=(17, -15)),
    cubre=dict(h=58, lean=6, bend=24, head=12, a=(24, 24), b=(18, 14), st=(32, -34)),
    lista=dict(h=62, lean=14, bend=16, head=-14, a=(42, -2), b=(-22, -26), st=(36, -38)),
    fuera=dict(h=60, lean=-20, bend=-10, head=-14, a=(24, -20), b=(-30, -10), st=(30, -30)),
)
MASA = dict(lean=(21., .56), bend=(18., .46), head=(16., .40), h=(24., .55))   # rapidez y freno de cada músculo

class Cuerpo:
    def __init__(s, x, face=1, pose='guardia', kind='a', k=1.0, arma=None, fase=0.0):
        s.kind, s.k, s.arma, s.fase = kind, k, arma, fase; p = PZ[pose]
        s.T = dict(x=Tr(x), h=Tr(p['h']), lean=Tr(p['lean']), bend=Tr(p['bend']), head=Tr(p['head']), rot=Tr(0), face=Tr(face),
                   ax=Tr(p['a'][0]), ay=Tr(p['a'][1]), bx=Tr(p['b'][0]), by=Tr(p['b'][1]), fr=Tr(p['st'][0]), bk=Tr(p['st'][1]),
                   lx=Tr(16), ly=Tr(-52), mx=Tr(-18), my=Tr(-56), wd=Tr(60), vida=Tr(1), tono=Tr(1))
        for q in s.T:
            if q not in ('x', 'h', 'rot', 'vida', 'tono'): s.T[q].hold = 11
        s.T['h'].hold = 11; s.S = {q: [] for q in 'abml'}; s.airs = []; s.rags = []; s.imp = []; s.anc = []; s.smear = []; s.bounce = []; s.patina = []
        s.f0 = 0; s.N = 0; s.J = {}; s.log = []; s.ver = Tr(1)

    # ---------- autoría
    def key(s, f, modo='s', **kw):
        m = kw.pop('m') if isinstance(kw.get('m'), str) else modo   # m='h' es modo; m=(x, y) es la pierna de atrás
        for n, v in kw.items():
            if n in ('a', 'b', 'l', 'm'): s.T[n + 'x'].set(f, v[0], m); s.T[n + 'y'].set(f, v[1], m)
            elif n == 'st': s.T['fr'].set(f, v[0], m); s.T['bk'].set(f, v[1], m)
            else: s.T[n].set(f, v, m)
        return s
    def pose(s, f, name, **kw): return s.key(f, **dict(PZ[name], **kw))
    def ir(s, f0, f1, x, m='s'): s.T['x'].set(f0, s.T['x'](f0), 's'); s.T['x'].set(f1, x, m); return s
    def quieto(s, f): s.T['x'].set(f, s.T['x'](f), 'f'); return s
    def gira(s, f, face, d=7): s.T['face'].set(f - d // 2, s.T['face'](f - d // 2), 'f'); s.T['face'].set(f + d - d // 2, face, 'f'); return s
    def salta_a(s, f, x, face=None):
        s.T['x'].set(f - 1, s.T['x'](f - 1), 'l'); s.T['x'].set(f, x, 'l')
        if face: s.T['face'].set(f - 1, s.T['face'](f - 1), 'l'); s.T['face'].set(f, face, 'l')
        return s
    def x(s, f): return s.T['x'](f)
    def desde(s, f):
        """borra lo que estaba previsto después de f: una acción nueva interrumpe la anterior"""
        for q in s.T.values(): v = q(f); q.wipe(f + 1); q.set(f, v, 's')
        return s
    def empuja(s, f, dist, tau=5.5):
        """la pelvis sale disparada y frena por fricción; los pies tropiezan detrás"""
        x0 = s.x(f); s.T['x'].wipe(f); s.T['x'].set(f, x0, 'l'); n = int(tau * 4)
        for i in range(1, n + 1): s.T['x'].set(f + i, x0 + dist * (1 - math.exp(-i / tau)), 'l')
        s.T['x'].set(f + n + 1, x0 + dist, 'f')
        if abs(dist) > 30: s.patina.append((f, f + int(tau * 2.6)))   # empujón fuerte: las suelas derrapan
        return s
    def golpe(s, f, **v): s.imp.append((f, v)); return s
    def guion(s, limb, f0, f1, keys): s.S[limb].append((f0, f1, keys)); return s
    def brinca(s, f0, f1, x1, up, h1=None):
        h0 = s.T['h'](f0); h1 = h0 if h1 is None else h1; s.T['h'].wipe(f0 + 1, f1 - 1); s.T['h'].set(f0, h0, 'l'); n = f1 - f0
        for i in range(1, n + 1): u = i / n; s.T['h'].set(f0 + i, h0 + (h1 - h0) * u + 4 * up * u * (1 - u), 'l')
        X0 = s.x(f0); s.T['x'].wipe(f0 + 1, f1 - 1); s.T['x'].set(f0, X0, 'l'); s.T['x'].set(f1, x1, 'l'); s.airs.append((f0, f1)); return s
    def rag(s, f, imp, hasta=None, spin=0, gs=1.0, vuelve=16):
        s.rags = [(*r[:2], f + 1, r[3], r[4], 0) if (r[2] or 1e9) > f else r for r in s.rags]   # un golpe nuevo corta la caída anterior
        s.rags.append((f, imp, hasta, spin, gs, vuelve)); return s

    # ---------- tronco
    def tronco(s, X, h, le, be, hd, ro, fc):
        k = s.k; r = ro * RAD; cr, sr = math.cos(r), math.sin(r)
        def loc(x, y): return X + (x * cr + y * sr) * fc * k, -(h * k) - (-x * sr + y * cr) * k
        a1 = le * RAD; a2 = (le + be) * RAD; m = (math.sin(a1) * TOR * .5, math.cos(a1) * TOR * .5); n = (m[0] + math.sin(a2) * TOR * .5, m[1] + math.cos(a2) * TOR * .5)
        sh = (lerp(m[0], n[0], .74), lerp(m[1], n[1], .74)); a3 = (le + be + hd) * RAD; he = (n[0] + math.sin(a3) * (HR + 1), n[1] + math.cos(a3) * (HR + 1))
        J = dict(hip=loc(0, 0), mid=loc(*m), neck=loc(*n), sh=loc(*sh), head=loc(*he), f=fc); u = (J['head'][0] - J['neck'][0], J['head'][1] - J['neck'][1]); q = math.hypot(*u) or 1
        J['up'] = (u[0] / q, u[1] / q); J['loc'] = loc; J['shl'] = sh; return J
    def cuerpo(s, f): return s.tronco(*(s.T[n](f) for n in ('x', 'h', 'lean', 'bend', 'head', 'rot', 'face')))

    # ---------- músculos
    def _musculos(s, ch, a, N):
        k = s.k; X, Fc = ch['x'], ch['face']; aire = lambda n: any(p < n < q for p, q in s.airs); out = {q: {} for q in MASA}
        tele = {n for n in range(a, N + 12) if abs(X[n] - X[n - 1]) > 45 * k}
        ac = {}
        for n in range(a, N + 6):
            v = lambda i: 0 if i in tele else X[i] - X[i - 1]
            ac[n] = clamp((sum(v(n + i) for i in (2, 3, 4, 5)) - sum(v(n - i) for i in (1, 2, 3, 4))) / 4 / 6 * 3600 / k, -9000, 9000)
        sua = {n: sum(ac.get(n + i, 0) * w for i, w in ((-3, 1), (-2, 2), (-1, 3), (0, 4), (1, 3), (2, 2), (3, 1))) / 16 for n in range(a, N + 6)}
        st = {q: [ch[q][a], 0.0] for q in MASA}; dt = 1 / FP / 4; prev = False
        for n in range(a, N + 6):
            air = aire(n); vd = ch['vida'][n]; t = n / FP + s.fase
            for f, v in s.imp:
                if f == n:
                    for q, z in v.items():
                        if q in st: st[q][1] += z
            for q, (w, z) in MASA.items():
                tg = ch[q][min(n + 2, N + 11)]; tn = ch['tono'][n]; ex = 0; w = w * tn
                if q == 'lean' and not air: tg += clamp(math.degrees(math.atan(sua[n] / 4200)) * (1 if Fc[n] >= 0 else -1), -26, 26) * .62 * min(1, abs(Fc[n]))
                if q == 'head': ex = -clamp(sua[n] * (1 if Fc[n] >= 0 else -1), -5000, 5000) * .42
                if q == 'lean': tg += vd * .9 * math.sin(t * 2.6)
                if q == 'bend': tg += vd * 1.3 * math.sin(t * 2.6 - .7)
                if q == 'h':
                    if air: st[q] = [ch[q][n], (ch[q][n] - ch[q][n - 1]) * FP]; prev = True; continue
                    if prev: st[q][1] *= .42; prev = False
                    tg += vd * .7 * math.sin(t * 2.6 + .9)
                for _ in range(4): acc = w * w * (tg - st[q][0]) - 2 * z * w * st[q][1] + ex; st[q][1] += acc * dt; st[q][0] += st[q][1] * dt
            for q in MASA:
                if n in s.anc:   # contacto: la pose escrita se cumple exacta y la corrección se reparte hacia atrás
                    e = ch[q][n] - st[q][0]
                    for j in range(1, 7):
                        if n - j in out[q]: out[q][n - j] += e * smooth(1 - j / 7)
                    st[q][0] = ch[q][n]; st[q][1] = st[q][1] * .3 + (ch[q][n] - ch[q][n - 1]) * FP * .5
                out[q][n] = st[q][0]
        for q in MASA:
            for n in out[q]: ch[q][n] = out[q][n]
        lo = dict(lean=(-75, 95), bend=(-58, 72), head=(-62, 52), h=(14, 1e9))
        for q, (p, r) in lo.items():
            for n in ch[q]: ch[q][n] = clamp(ch[q][n], p, r)
        s.tele = tele

    # ---------- compilación
    def compile(s, N):
        T = s.T; a = s.f0; s.N = N; idx = range(a - 12, N + 14); s.log = []; s.bounce = []
        ch = {n: {i: T[n](i) for i in idx} for n in T}; s._musculos(ch, a, N)
        X, H, Fc = ch['x'], ch['h'], ch['face']; k = s.k; aire = lambda n: any(p < n < q for p, q in s.airs); s.pasos = []
        P = {}; st = {}; lead = ['l']; last = {'l': -99, 'm': -99}
        def off(n, ft): return Fc[n] * (ch['fr'][n] if lead[0] == ft else ch['bk'][n]) * k
        for ft in 'lm': st[ft] = ['p', X[a] + off(a, ft)]
        for n in range(a, N):
            if n in s.tele:
                for ft in 'lm': st[ft] = ['p', X[n] + off(n, ft)]
                P[n - 1] = {ft: (X[n] + off(n, ft), 0., 1) for ft in 'lm'}
            v = (X[min(n + 4, N + 13)] - X[max(n - 4, a - 12)]) / 8; v = 0 if abs(v) > 45 * k else v; av = abs(v) / k; r = smooth((av - 2.2) / 4.5)
            if n > a and (Fc[n] > 0) != (Fc[n - 1] > 0) and av < 6: lead[0] = 'm' if lead[0] == 'l' else 'l'
            if any(p < n <= q for p, q in s.patina):
                for ft in 'lm':
                    if st[ft][0] == 'p' and n > a: st[ft][1] += (X[n] - X[n - 1]) * .86
            inair = aire(n); rg = any(f <= n < (h or 1e9) for f, _, h, *_ in s.rags)
            for ft in 'lm':
                sc = next((q for q in s.S[ft] if q[0] <= n < q[1]), None)
                if sc: st[ft] = ['s', sc]
                elif st[ft][0] == 's':
                    p = P[n - 1][ft]; st[ft] = ['p', p[0]] if p[1] < 6 * k and not inair else ['w', n, n + 9, p]
                if inair and not sc: st[ft] = ['a']
                elif st[ft][0] == 'a' and not inair: st[ft] = ['p', P[n - 1][ft][0]]
                if rg: st[ft] = ['p', X[n] + off(n, ft)]
            if not inair and not rg:
                otro = {'l': 'm', 'm': 'l'}; D = 12 if av < 1.6 else 9 if av < 4 else 8; cand = []
                for ft in 'lm':
                    if st[ft][0] != 'p': continue
                    want = X[n] + off(n, ft) * (1 - r); e = abs(st[ft][1] - want) / k; o = st[otro[ft]]
                    op = 1 if o[0] == 'p' else (n - o[1]) / max(1, o[2] - o[1]) if o[0] == 'w' else 0
                    ln = min(n + 3, N + 13); far = (X[ln] - st[ft][1]) ** 2 + ((H[ln] - 4) * k) ** 2 > (LEG * k * .985) ** 2
                    if r > .35:
                        back = (X[n] - st[ft][1]) * (1 if v > 0 else -1) / k
                        if (back > 24 or far) and op > .42: cand.append((back + 100 * far, ft))
                    elif (e > 13 and op >= 1 and n - last[otro[ft]] > 1 and n - last[ft] > 3) or (far and op > .3): cand.append((e + 100 * far, ft))
                if cand: ft = max(cand)[1]; st[ft] = ['w', n, n + D, P[n - 1][ft] if n > a else (st[ft][1], 0)]
            P[n] = {}
            for ft in 'lm':
                q = st[ft]
                if q[0] == 'p': P[n][ft] = (q[1], 0.0, 1)
                elif q[0] == 'w':
                    m1 = min(q[2], N + 13); v1 = (X[min(m1 + 3, N + 13)] - X[max(m1 - 3, a - 12)]) / 6; v1 = 0 if abs(v1) > 45 * k else v1; r1 = smooth((abs(v1) / k - 2.2) / 4.5)
                    tg = X[m1] + off(m1, ft) * (1 - r1) + max(-34 * k, min(34 * k, v1 * 4.2)) * r1 + v1 * 1.5 * (1 - r1)
                    u = (n - q[1] + 1) / (q[2] - q[1]); e = u * u * (3 - 2 * u); lift = (6 + min(30, abs(tg - q[3][0]) / k * .26)) * k
                    y = q[3][1] * (1 - e) + lift * math.sin(math.pi * min(1, u) ** .8) ** .9
                    if u >= .999: P[n][ft] = (tg, 0.0, 1); st[ft] = ['p', tg]; last[ft] = n; s.pasos.append((n, tg, abs(v1)))
                    else: P[n][ft] = (q[3][0] + (tg - q[3][0]) * e, y, 0)
                else: P[n][ft] = s._pie(n, ft, q, P, ch, H, a)
        hm = {}
        for n in range(a, N):
            m = 1e9
            if not aire(n):
                al = [math.sqrt(max(0, (LEG * k * .995) ** 2 - (P[n][ft][0] - X[n]) ** 2)) / k + 4 for ft in 'lm' if P[n][ft][2]]
                if al: m = max(lerp(min(al), max(al), .8), 26, H[n] * .74)   # manda la pierna de apoyo; la otra despega el talón
            hm[n] = m
        H2 = {n: H[n] if aire(n) else min(H[n], min(hm[j] + abs(j - n) * 1.6 for j in range(max(a, n - 5), min(N, n + 6)))) for n in range(a, N)}
        s.J = {}; ma = {}
        for n in range(a, N):
            J = s.tronco(X[n], H2[n], ch['lean'][n], ch['bend'][n], ch['head'][n], ch['rot'][n], Fc[n]); loc = J['loc']; hx, hy = J['hip']; sx, sy = J['shl']; sg = 1 if Fc[n] >= 0 else -1; t = n / FP + s.fase
            for ft in 'lm':
                q = P[n][ft]; fx, fy = q[0], -q[1] - (0 if len(q) > 3 else 4 * k)
                if len(q) > 3 and n - 1 in s.J and n not in s.tele and not next((z for z in s.S[ft] if z[0] <= n < z[1]), None):   # pierna suelta en el aire: tiene masa
                    ma[ft] = s._masa(ma.get(ft), s.J[n - 1][ft + '2'], (fx, fy), 26, .6, .8); fx, fy = ma[ft][0], min(ma[ft][1], -4 * k)
                else: ma[ft] = None
                J[ft + '1'], J[ft + '2'], ov = s.ik(J['hip'], (fx, fy), TH * k, SH * k, Fc[n], True)
                if J[ft + '1'][1] > -5 * k:   # rodilla en el piso: el muslo conserva su largo y la espinilla se acuesta
                    ky = -5 * k; al = ky - J['hip'][1]
                    if al < TH * k: ux = 1 if J[ft + '1'][0] >= J['hip'][0] else -1; kx = lerp(J[ft + '1'][0], J['hip'][0] + ux * math.sqrt((TH * k) ** 2 - al * al), smooth((J[ft + '1'][1] + 5 * k) / (4 * k)))
                    else: kx = J[ft + '1'][0]
                    J[ft + '1'] = (kx, ky)
                if ov > 1.5: s.log.append((n, ft, round(ov)))
            for hd in 'ab':
                ph = 0 if hd == 'a' else 2.1; vd = ch['vida'][n]
                base = loc(sx + ch[hd + 'x'][n] + vd * 1.3 * math.sin(t * 2.6 + ph), sy + ch[hd + 'y'][n] + vd * 1.7 * math.sin(t * 2.6 - .9 + ph)); sc = next((q for q in s.S[hd] if q[0] <= n < q[1]), None)
                prev = s.J[n - 1][hd + '2'] if n - 1 in s.J and n not in s.tele else None
                if sc:
                    tgt = s._ruta(n, sc, lambda sp, tg=base: s._punto(sp, n, J, tg)); m = ma.get(hd)
                    ma[hd] = [tgt[0], tgt[1], (tgt[0] - prev[0]) * FP if prev else 0, (tgt[1] - prev[1]) * FP if prev else 0, tgt]
                elif prev is None: tgt = base; ma[hd] = [*base, 0, 0, base]
                else:
                    m = ma[hd]
                    for f, v in s.imp:
                        if f == n and 'manos' in v: vx, vy = v['manos']; m[2] += vx * (1 if hd == 'a' else .8); m[3] += vy * (1 if hd == 'a' else 1.25)
                    ma[hd] = s._masa(m, prev, base, 27 * ch['tono'][n], .52, .80); tgt = ma[hd][0], min(ma[hd][1], -4 * k)
                # el hombro acompaña a la mano
                dx, dy = tgt[0] - J['sh'][0], tgt[1] - J['sh'][1]; d = math.hypot(dx, dy) or 1; e = clamp(d / (ARM * k)) ** 2 * 6 * k; S0 = (J['sh'][0] + dx / d * e, J['sh'][1] + dy / d * e); J['s' + hd] = S0
                if d > (ARM + 5) * k and not sc: q = (ARM + 5) * k / d; tgt = J['sh'][0] + dx * q, J['sh'][1] + dy * q; ma[hd][0], ma[hd][1] = tgt; ma[hd][2] *= .7; ma[hd][3] *= .7
                J[hd + '1'], J[hd + '2'], ov = s.ik(S0, tgt, UA * k, FA * k, Fc[n], False)
                if ov > 3 and sc: s.log.append((n, hd, round(ov)))
            al = ch['wd'][n] * RAD; J['wd'] = (math.cos(al) * sg, -math.sin(al)); J['pl'] = (P[n]['l'][2], P[n]['m'][2]); s.J[n] = J
        for j1, par in (('a1', 'sa'), ('b1', 'sb'), ('l1', 'hip'), ('m1', 'hip')):   # codo o rodilla que cruza de lado: repartir el cruce
            rel = lambda n: (s.J[n][j1][0] - s.J[n][par][0], s.J[n][j1][1] - s.J[n][par][1])
            for n in [n for n in range(a + 5, N - 5) if n not in s.tele and math.hypot(rel(n)[0] - rel(n - 1)[0], rel(n)[1] - rel(n - 1)[1]) > 22 * k and not (j1 in ('l1', 'm1') and any(-4 < n - f < 4 for f in s.anc))]:
                p0, p1 = rel(n - 4), rel(n + 3)
                for i in range(-3, 3): u = smooth((i + 4) / 7); q = s.J[n + i][par]; s.J[n + i][j1] = (q[0] + lerp(p0[0], p1[0], u), q[1] + lerp(p0[1], p1[1], u))
        for r in s.rags:
            if r[0] < N - 1: s._rag(r, N)
        return s
    def _masa(s, m, prev, tg, w, z, r):
        """un extremo con masa que persigue su objetivo en el mundo"""
        if m is None: m = [*prev, 0, 0, tg]
        x, y, vx, vy, ot = m; dt = 1 / FP / 4; tvx, tvy = (tg[0] - ot[0]) * FP, (tg[1] - ot[1]) * FP
        for i in range(4):
            u = (i + 1) / 4; gx, gy = lerp(ot[0], tg[0], u), lerp(ot[1], tg[1], u)
            vx += (w * w * (gx - x) + 2 * z * w * (tvx * r - vx)) * dt; vy += (w * w * (gy - y) + 2 * z * w * (tvy * r - vy)) * dt; x += vx * dt; y += vy * dt
        return [x, y, vx, vy, tg]
    def ik(s, O, Tg, a, b, Fc, rodilla):
        dx, dy = Tg[0] - O[0], Tg[1] - O[1]; d = math.hypot(dx, dy); mx = a + b; ov = max(0, d - mx)
        if d > mx * .998: q = mx * .998 / d; dx *= q; dy *= q; d = mx * .998
        if d < 7: dy = 7 if abs(dy) < 1 else dy * 7 / max(d, 1); dx = dx if d < 1 else dx * 7 / d; d = math.hypot(dx, dy)
        ex, ey = dx / d, dy / d; m = (a * a - b * b + d * d) / (2 * d); h = math.sqrt(max(0, a * a - m * m)); sg = 1 if Fc >= 0 else -1; g = min(1, abs(Fc) * 1.15 + .25)
        px, py = (ey * sg, -ex * sg) if rodilla else (-ey * sg, ex * sg)
        return (O[0] + ex * m + px * h * g, O[1] + ey * m + py * h * g), (O[0] + dx, O[1] + dy), ov
    def _punto(s, sp, n, J, tg=None):
        t = sp[0]
        if t == 'w': return sp[1], -sp[2]
        if t == 't': return sp[1](n)
        if t == 'h': return J['loc'](sp[1], sp[2])
        if t == 's': q = J['shl']; return J['loc'](q[0] + sp[1], q[1] + sp[2])
        if t == 'o': return tg
        if t == 'p': return J['planta'](sp[1]), -4 * s.k
    def _ruta(s, n, sc, ev):
        K = sc[2]
        if n <= K[0][0]: return ev(K[0][1])
        if n >= K[-1][0]: return ev(K[-1][1])
        i = max(j for j in range(len(K)) if K[j][0] <= n); A, B = K[i], K[i + 1]; p, q = ev(A[1]), ev(B[1]); u = (n - A[0]) / (B[0] - A[0]); m = B[2] if len(B) > 2 else 's'
        if m == 'h': u = u * u * (1.55 - .55 * u)
        elif m == 'f': u = 1 - (1 - u) ** 2
        elif m == 's': u = u * u * (3 - 2 * u)
        x, y = lerp(p[0], q[0], u), lerp(p[1], q[1], u); arc = B[3] if len(B) > 3 else 0
        if arc: dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1; g = 4 * u * (1 - u) * arc; x += dy / L * g; y -= dx / L * g
        return x, y
    def _pie(s, n, ft, q, P, ch, H, a):
        k = s.k; J = s.tronco(ch['x'][n], H[n], ch['lean'][n], ch['bend'][n], ch['head'][n], ch['rot'][n], ch['face'][n])
        if q[0] == 's':
            f0, f1, K = q[1]; base = P.get(f0 - 1, {}).get(ft, (ch['x'][n], 0, 1)); by = base[1] + (4 * k if len(base) == 3 else 0); m = min(f1, s.N + 13)
            J['planta'] = lambda dx: ch['x'][m] + ch['face'][m] * dx * k
            x, y = s._ruta(n, (f0, f1, [(f0 - 1, ('w', base[0], by), 'f')] + list(K)), lambda sp: s._punto(sp, n, J)); y = min(y, -4 * k)
            return (x, -y - 4 * k, 1) if K[-1][1][0] == 'p' and n >= K[-1][0] else (x, -y, 0, 1)
        p, e = next((z for z in s.airs if z[0] < n < z[1]), (n - 9, n + 9)); x, y = J['loc'](ch[ft + 'x'][n], ch[ft + 'y'][n]); base = P.get(p, {}).get(ft)
        if base and n - p < 7: u = smooth((n - p) / 7); by = base[1] + (4 * k if len(base) == 3 else 0); x = lerp(base[0], x, u); y = lerp(-by, y, u)
        if e - n < 7: m = min(e, s.N + 13); o = ch['fr'][m] if ft == 'l' else ch['bk'][m]; u = smooth(1 - (e - n) / 7); x = lerp(x, ch['x'][m] + ch['face'][m] * o * k, u); y = lerp(y, -4 * k, u)
        return (x, -min(y, -4 * k), 0, 1)

    # ---------- caídas
    def _rag(s, r, N):
        f, imp, hasta, spin, gs, vuelve = r; k = s.k; N2 = min(hasta or N, N); nm = ['hip', 'neck', 'head', 'a1', 'a2', 'b1', 'b2', 'l1', 'l2', 'm1', 'm2']; A, B = s.J[f], s.J[f - 1]
        p = {q: list(A[q]) for q in nm}; v = {q: [clamp((A[q][0] - B[q][0]) * FP * .6, -900, 900), clamp((A[q][1] - B[q][1]) * FP * .6, -900, 900)] for q in nm}; cx, cy = [(A['hip'][i] + A['neck'][i]) / 2 for i in (0, 1)]
        for q in nm:
            for key, (ix, iy) in imp.items():
                if key in ('all', q): v[q][0] += ix; v[q][1] += iy
            v[q][0] -= spin * (p[q][1] - cy); v[q][1] += spin * (p[q][0] - cx)
        st = [('hip', 'neck', TOR), ('neck', 'head', HR + 1), ('l1', 'hip', TH), ('l1', 'l2', SH), ('m1', 'hip', TH), ('m1', 'm2', SH), ('a1', 'S', UA), ('a1', 'a2', FA), ('b1', 'S', UA), ('b1', 'b2', FA)]
        mass = dict(hip=3.2, neck=2.6, head=1.5, a1=.7, b1=.7, a2=.5, b2=.5, l1=1.1, m1=1.1, l2=.7, m2=.7); rad = {q: 4.5 * k for q in nm}; rad['head'] = HR * k
        sg = 1 if A['f'] >= 0 else -1; SUB = 6; dt = 1 / FP / SUB
        lmin = [('head', 'hip', (TOR + HR) * .86, 9e9), ('l2', 'hip', LEG * .42, 9e9), ('m2', 'hip', LEG * .42, 9e9), ('neck', 'l1', TOR * .62, 9e9), ('neck', 'm1', TOR * .62, 9e9), ('l1', 'm1', 5, TH * 1.35), ('l2', 'm2', 14, 9e9), ('a2', 'neck', 16, 9e9), ('b2', 'neck', 16, 9e9)]
        gr = G * gs; tr = suelo = 0; M = sum(mass.values()); L_ = None
        def con(x, y, L, w=1.0):
            dx, dy = p[y][0] - p[x][0], p[y][1] - p[x][1]; d = math.hypot(dx, dy) or 1e-6; a, b = 1 / mass[x], 1 / mass[y]; g = (d - L) / d * w / (a + b)
            p[x][0] += dx * g * a; p[x][1] += dy * g * a; p[y][0] -= dx * g * b; p[y][1] -= dy * g * b
        for n in range(f + 1, N2):
            for _ in range(SUB):
                o = {q: tuple(p[q]) for q in nm}; tr += dt
                for q in nm: v[q][1] += gr * dt; p[q][0] += v[q][0] * dt; p[q][1] += v[q][1] * dt
                gx = sum(p[q][0] * mass[q] for q in nm)
                for it in range(8):
                    for x, y, L in st:
                        if y == 'S':
                            sx, sy = lerp(p['hip'][0], p['neck'][0], .87), lerp(p['hip'][1], p['neck'][1], .87); dx, dy = sx - p[x][0], sy - p[x][1]; d = math.hypot(dx, dy) or 1e-6; g = (d - L * k) / d
                            p[x][0] += dx * g * .75; p[x][1] += dy * g * .75; p['neck'][0] -= dx * g * .2; p['neck'][1] -= dy * g * .2
                        else: con(x, y, L * k)
                    for x, y, lo, hi in lmin:
                        d = math.hypot(p[y][0] - p[x][0], p[y][1] - p[x][1])
                        if d < lo * k: con(x, y, lo * k, .5)
                        elif d > hi * k: con(x, y, hi * k, .5)
                    if suelo > 0:   # en el piso las piernas caen abiertas, no dobladas sobre el pecho
                        for q in ('l2', 'm2'):
                            if math.hypot(p[q][0] - p['neck'][0], p[q][1] - p['neck'][1]) < 112 * k * min(1, suelo * 5): con('neck', q, 112 * k * min(1, suelo * 5), .1)
                    for q in nm: p[q][1] = min(p[q][1], -rad[q])
                for kn, h, an, sn in (('l1', 'hip', 'l2', 1), ('m1', 'hip', 'm2', 1), ('a1', 'neck', 'a2', -1), ('b1', 'neck', 'b2', -1)):
                    ex, ey = p[an][0] - p[h][0], p[an][1] - p[h][1]; kx, ky = p[kn][0] - p[h][0], p[kn][1] - p[h][1]; c = (ey * kx - ex * ky) * sg * sn
                    if c < 0: L = math.hypot(ex, ey) or 1; q = c / L * .25; p[kn][0] -= ey / L * q * sg * sn; p[kn][1] += ex / L * q * sg * sn
                gx = (gx - sum(p[q][0] * mass[q] for q in nm)) / M; toca = sum(p[q][1] > -rad[q] - .5 for q in nm); suelo = suelo + dt if toca >= 3 else suelo; quieto = math.exp(-dt * 60 * max(0, suelo - .35))   # sin deriva interna; al asentarse se queda quieto
                for q in nm: p[q][0] += gx; p[q][0] = lerp(o[q][0], p[q][0], quieto); p[q][1] = lerp(o[q][1], p[q][1], quieto)
                for q in nm:
                    nvx, nvy = (p[q][0] - o[q][0]) / dt, (p[q][1] - o[q][1]) / dt
                    if p[q][1] >= -rad[q] - .05:
                        vin = v[q][1]
                        if vin > 260 and q in ('hip', 'neck', 'head'): s.bounce.append((n, p[q][0], vin)); nvy = -vin * .28
                        nvx *= (.80 if q in ('hip', 'neck', 'head') else .86) ** (dt * 240)
                    v[q][0], v[q][1] = nvx * .9992, nvy * .9992
                ax = sum(v[q][0] * mass[q] for q in nm) / M; ay = sum(v[q][1] * mass[q] for q in nm) / M; cx = sum(p[q][0] * mass[q] for q in nm) / M; cy = sum(p[q][1] * mass[q] for q in nm) / M
                I = sum(mass[q] * ((p[q][0] - cx) ** 2 + (p[q][1] - cy) ** 2) for q in nm); w = sum(mass[q] * ((p[q][0] - cx) * (v[q][1] - ay) - (p[q][1] - cy) * (v[q][0] - ax)) for q in nm) / (I or 1)
                w = clamp(w, -14, 14); g = 1 - math.exp(-dt * (4 + 16 * min(1, tr)))
                for q in nm: v[q][0] = lerp(v[q][0], ax - w * (p[q][1] - cy), g); v[q][1] = lerp(v[q][1], ay + w * (p[q][0] - cx), g)
            J = {q: tuple(p[q]) for q in nm}; h_, n_, d_ = p['hip'], p['neck'], p['head']; mx, my = (h_[0] + n_[0]) / 2, (h_[1] + n_[1]) / 2
            # la espalda se arquea con la inercia de la cabeza
            bx, by = (h_[0] + n_[0]) / 2 - (d_[0] + p['l1'][0] * .5 + p['m1'][0] * .5) / 2, (h_[1] + n_[1]) / 2 - (d_[1] + p['l1'][1] * .5 + p['m1'][1] * .5) / 2; q = min(1, 9 * k / (math.hypot(bx, by) or 1)); J['mid'] = (mx + bx * q * .6, min(my + by * q * .6, -5 * k))
            J['sh'] = J['sa'] = J['sb'] = (lerp(h_[0], n_[0], .87), lerp(h_[1], n_[1], .87)); q = math.hypot(d_[0] - n_[0], d_[1] - n_[1]) or 1
            J['up'] = ((d_[0] - n_[0]) / q, (d_[1] - n_[1]) / q); J['f'] = A['f'] if abs(A['f']) > .5 else sg; J['pl'] = (0, 0); J['wd'] = A.get('wd', (1, 0)); J['rag'] = 1; s.J[n] = J; L_ = J
        if hasta and hasta < N and L_ and vuelve:
            for n in range(hasta, min(N, hasta + vuelve)): s.J[n] = s.mezcla(L_, s.J[n], smooth((n - hasta + 1) / (vuelve + 1)))
    HU = [('hip', 'neck'), ('neck', 'head'), ('sh', 'a1'), ('a1', 'a2'), ('sh', 'b1'), ('b1', 'b2'), ('hip', 'l1'), ('l1', 'l2'), ('hip', 'm1'), ('m1', 'm2')]
    def mezcla(s, A, B, u):
        """de una caída a una pose: giran los huesos, no se estiran"""
        J = dict(B); J['hip'] = tuple(lerp(A['hip'][i], B['hip'][i], u) for i in (0, 1)); D = {}
        for p, q in s.HU:
            r = lambda Z: (Z[q][0] - Z[p][0], Z[q][1] - Z[p][1]); a, b = r(A), r(B); t0, t1 = math.atan2(a[1], a[0]), math.atan2(b[1], b[0]); d = (t1 - t0 + math.pi) % (2 * math.pi) - math.pi; t = t0 + d * u; L = lerp(math.hypot(*a), math.hypot(*b), u)
            if p == 'sh' and 'sh' not in D: D['sh'] = tuple(lerp(J['hip'][i], J['neck'][i], .87) for i in (0, 1)); J['sh'] = J['sa'] = J['sb'] = D['sh']
            J[q] = (J[p][0] + math.cos(t) * L, J[p][1] + math.sin(t) * L)
        J['mid'] = tuple((J['hip'][i] + J['neck'][i]) / 2 + lerp(A['mid'][i] - (A['hip'][i] + A['neck'][i]) / 2, B['mid'][i] - (B['hip'][i] + B['neck'][i]) / 2, u) for i in (0, 1))
        q = math.hypot(J['head'][0] - J['neck'][0], J['head'][1] - J['neck'][1]) or 1; J['up'] = ((J['head'][0] - J['neck'][0]) / q, (J['head'][1] - J['neck'][1]) / q)
        lo = max([J[z][1] + (HR if z == 'head' else 4) * s.k for z in ('hip', 'neck', 'head', 'a1', 'a2', 'b1', 'b2', 'l1', 'l2', 'm1', 'm2')])
        if lo > 0:
            for z in J:
                if isinstance(J[z], tuple) and z not in ('up', 'wd', 'pl'): J[z] = (J[z][0], J[z][1] - lo)
        J['pl'] = (0, 0); return J

    # ---------- lectura
    def at(s, f):
        a = min(max(int(math.floor(f)), s.f0), s.N - 1); b = min(a + 1, s.N - 1); u = f - a
        if u < 1e-4 or a == b or f < s.f0: return s.J[a]
        if b in s.tele: return s.J[a]
        A, B = s.J[a], s.J[b]; J = dict(A)
        for q, v in A.items():
            if isinstance(v, tuple) and len(v) == 2 and q in B and q != 'pl': J[q] = (lerp(v[0], B[q][0], u), lerp(v[1], B[q][1], u))
        return J

# ---------- telas
class Tela:
    def __init__(s, act, ancla, n, L, g=900, drag=.93, brisa=150):
        s.pts = {}; k = act.k; J = act.J[act.f0]; f = J['f']; p0 = ancla(J); q = [[p0[0] - f * i * L * k * .5, p0[1] + i * L * k * .8] for i in range(n + 1)]; old = [list(p) for p in q]
        for m in range(act.f0 - 30, act.N):
            J = act.J[max(m, act.f0)]; A = ancla(J); t = m / FP
            if math.hypot(A[0] - q[0][0], A[1] - q[0][1]) > 60 * k: dx, dy = A[0] - q[0][0], A[1] - q[0][1]; q = [[p[0] + dx, p[1] + dy] for p in q]; old = [[p[0] + dx, p[1] + dy] for p in old]
            for sub in range(3):
                for i in range(1, n + 1):
                    vx, vy = (q[i][0] - old[i][0]) * drag, (q[i][1] - old[i][1]) * drag; old[i] = list(q[i]); w = math.sin(t * 6.1 - i * .8) * 26 * k + math.sin(t * 2.3) * 9 * k
                    q[i][0] += vx - J['f'] * brisa * k / (FP * 3) ** 2 * 3; q[i][1] += vy + (g * k + w * 9) / (FP * 3) ** 2
                q[0] = list(A)
                for _ in range(8):
                    for i in range(n):
                        dx, dy = q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1]; d = math.hypot(dx, dy) or 1e-6; e = (d - L * k) / d if d > L * k else min(0, (d - L * k * .4) / d)
                        if i == 0: q[1][0] -= dx * e; q[1][1] -= dy * e
                        else: q[i][0] += dx * e * .5; q[i][1] += dy * e * .5; q[i + 1][0] -= dx * e * .5; q[i + 1][1] -= dy * e * .5
                    for i in range(1, n): mx, my = (q[i - 1][0] + q[i + 1][0]) / 2, (q[i - 1][1] + q[i + 1][1]) / 2; q[i][0] += (mx - q[i][0]) * .035; q[i][1] += (my - q[i][1]) * .035
                    for i in range(1, n + 1): q[i][1] = min(q[i][1], -3)
            if m >= act.f0: s.pts[m] = [tuple(p) for p in q]
        s.a, s.b = act.f0, act.N - 1
    def at(s, f):
        a = min(max(int(f), s.a), s.b); b = min(a + 1, s.b); u = f - int(f) if f >= s.a else 0
        return [(lerp(p[0], q[0], u), lerp(p[1], q[1], u)) for p, q in zip(s.pts[a], s.pts[b])]
def nuca(k):
    def g(J): ux, uy = J['up']; fx, fy = -uy * J['f'], ux * J['f']; return J['head'][0] - fx * HR * .95 * k + ux * 4 * k, J['head'][1] - fy * HR * .95 * k + uy * 4 * k
    return g
def viste(a, **telas):
    """telas del personaje: viste(a) pone una banda; viste(a, capa=Tela(a, ancla, 7, 15, 3000)) agrega otra"""
    a.telas = dict(b1=Tela(a, nuca(a.k), 7, 9.5, 1300, .974), b2=Tela(a, lambda J: (nuca(a.k)(J)[0], nuca(a.k)(J)[1] + 3), 5, 9.5, 2000, .966)); a.telas.update(telas)
