"""pelea.py: vocabulario de combate sobre cuerpo.py. Sólo biblioteca estándar.
pega fija el contacto exacto y trabaja hacia atrás; recibe mete el impulso; vuela lo suelta con física.
EV junta golpes, sonidos y temblores para dibujarlos en cualquier medio. CONTACTOS sirve para control.py."""
from cuerpo import *
CONTACTOS = []; EV = []; PAUSAS = []; TOMAS = []
R = random.Random(5)
def ev(f, tipo, **d): EV.append((f, tipo, d))
def son(f, nombre, g=.6, p=0): EV.append((f, 'son', dict(n=nombre, g=g, p=p)))
def limpia():
    for q in (CONTACTOS, EV, PAUSAS, TOMAS, RAMPAS): q.clear()
    _caja.clear(); R.seed(5)

# miembro, origen, alcance, carga, contacto, punto de carga, arco, ángulo en el aire
GOLPES = dict(
    jab=('a', 'sh', 60, dict(lean=2, bend=12, h=66), dict(lean=20, bend=14, head=-12, h=64, b=(10, -8), st=(38, -30)), ('s', 4, -6), 5, 0),
    cruz=('b', 'sh', 60, dict(lean=-8, bend=4, h=64, a=(40, 4), b=(-20, -8)), dict(lean=34, bend=16, head=-24, h=58, a=(-2, -14), st=(40, -40)), ('s', -20, -8), 7, 0),
    gancho=('a', 'sh', 54, dict(lean=22, bend=26, h=54, a=(-26, -30)), dict(lean=26, bend=10, head=-14, h=56, b=(18, 6), st=(34, -36)), ('s', -26, -30), 26, -20),
    sube=('a', 'sh', 56, dict(lean=40, bend=26, h=42, head=-24, a=(-10, -46)), dict(lean=-8, bend=-16, head=-4, h=80, b=(-14, -34), st=(20, -26)), ('s', -6, -54), -20, 70),
    codo=('a', 'sh', 34, dict(lean=-10, bend=2, a=(-16, 14)), dict(lean=30, bend=14, head=-10, h=62, b=(-10, -20)), ('s', -16, 14), 14, 0),
    frontal=('l', 'hip', 72, dict(lean=8, bend=16, h=68), dict(lean=-26, bend=14, head=10, h=75, a=(26, -12), b=(-30, -22), st=(20, -14)), ('h', 24, -22), 0, 10),
    lateral=('l', 'hip', 73, dict(lean=-6, bend=22, h=64, head=-6, a=(20, 6), b=(6, -6)), dict(lean=-48, bend=10, head=30, h=74, a=(30, -28), b=(-36, 10), st=(20, -16)), ('h', 10, -18), 0, 12),
    giro=('m', 'hip', 76, dict(lean=30, bend=16, h=62), dict(lean=52, bend=8, head=-40, h=73, a=(20, -34), b=(-10, -44)), ('h', 6, -30), 22, 12),
    barrido=('l', 'hip', 74, dict(lean=44, bend=26, h=38, head=-34), dict(lean=16, bend=30, head=-12, h=32, a=(-34, -44), b=(-46, -30), st=(30, -30)), ('h', -20, -26), 0, -20),
    rodilla=('l', 'hip', 38, dict(lean=14, bend=14, h=64), dict(lean=-14, bend=20, h=77, head=6, a=(34, 2), b=(30, -8), st=(16, -14)), ('h', -14, -58), 0, 20),
    hacha=('l', 'hip', 74, dict(lean=-24, bend=-6, a=(20, 30), b=(-30, 30)), dict(lean=34, bend=20, head=-18, h=76, a=(-30, 10), b=(-44, 14), st=(16, -16)), ('h', 26, 62), 34, -70),
    alza=('l', 'hip', 77, dict(lean=30, bend=24, h=36, head=-20), dict(lean=-62, bend=-12, head=30, h=52, a=(-16, -40), b=(-40, -26), st=(20, -14)), ('h', 26, -16), -22, 62),
    palma=('b', 'sh', 60, dict(lean=-14, bend=0, h=60, b=(-30, -10), a=(30, 10)), dict(lean=36, bend=18, head=-26, h=54, a=(-34, 0), st=(46, -44)), ('s', -30, -10), 4, 0),
)
def superficie(V, f, zona, d):
    J = V.at(f); k = V.k; h, n, c = J['hip'], J['neck'], J['head']; mi = lambda u: (lerp(h[0], n[0], u) - d * 8 * k, lerp(h[1], n[1], u))
    return dict(cabeza=(c[0] - d * (HR + 2) * k, c[1] + 1), menton=(c[0] - d * 5 * k, c[1] + (HR + 3) * k), pecho=mi(.72), panza=mi(.38), espalda=mi(.6), guardia=(max((J['a2'], J['b2']), key=lambda q: -d * q[0])[0] - d * 5 * k, (J['a2'][1] + J['b2'][1]) / 2)).get(zona) or J[zona]
def pega(A, V, f, tipo, d, zona='cabeza', antes=8, sigue='guardia', rec=16, pw=1.0, pausa=2, aire=False, son_='hit', col=None, en=None, falla=False, avanza=9, carga=True, minh=40, marca=True, retro=5, x=None, forma=None, fuerza_x=True):
    """fija el punto de contacto, coloca la pelvis para que el miembro llegue y trabaja hacia atrás"""
    lb, org, al, cg, ps, ch, arco, ang = GOLPES[tipo]; ps = dict(ps, **(forma or {})); al *= A.k; t = en or superficie(V, f, zona, d); giro = tipo == 'giro'; fc = -d if giro else d
    ks = ('lean', 'bend', 'head', 'x', 'h', 'face', 'rot'); keep = {q: A.T[q].k[:] for q in ks}
    for q in ('lean', 'bend', 'head'): A.T[q].set(f, ps[q], 'h')
    A.T['face'].set(f, fc, 'f'); A.T['x'].set(f, 0, 'f'); A.T['h'].set(f, 0 if aire else ps['h'], 'f'); A.T['rot'].set(f, 0, 'f'); o = A.cuerpo(f)[org]
    for q in ks: A.T[q].k = keep[q]
    if aire: X = t[0] - d * math.cos(ang * RAD) * al - o[0]; Hh = max(-(t[1] + math.sin(ang * RAD) * al - o[1]) / A.k, minh)
    else: X = t[0] - d * math.sqrt(max(0, al * al - min(al * .98, abs(t[1] - o[1])) ** 2)) - o[0]; Hh = ps['h']
    if x is not None: X = x
    f0 = f - antes; x0 = A.x(f0); fc0 = A.T['face'](f0)
    for q in A.T: v = A.T[q](f0); A.T[q].wipe(f0 + 1); A.T[q].set(f0, v, 's')
    if not carga and not aire: A.T["x"].set(f0, x0, "s")
    if carga and not aire:
        A.key(f0, **cg)
        if fuerza_x: A.T['x'].set(f0, x0 - d * retro, 's')
    elif aire:
        A.T['x'].set(f0, x0, 'f'); A.T['h'].set(f0, A.T['h'](f0), 'f')
        for q in ('lean', 'bend', 'head'): A.T[q].set(f0, cg.get(q, A.T[q](f0)), 's')
    if fuerza_x: A.T['x'].set(f, X, 'h'); A.T['x'].set(f + 6, X + d * avanza, 'f')
    A.T['h'].set(f, Hh, 'h')
    if (A.T['face'](f0) > 0) != (fc > 0): A.gira(f - max(3, antes // 2), fc, 6)
    for q in ('lean', 'bend', 'head'): A.T[q].set(f, ps[q], 'h')
    for q in ('a', 'b', 'st'):
        if q in ps: A.key(f - 1, **{q: ps[q]})
    A.anc.append(f); tip = lb + ('1' if tipo == 'rodilla' else '2')
    pie_ = ('w', t[0] - d * SH * A.k * .5, -(t[1] + SH * A.k * .866))   # talón recogido: la rodilla cae justo en el blanco
    if lb in ('a', 'b') and lb: A.guion(lb, f - 5, f + 3, [(f - 4, ch, 's'), (f, ('w', t[0], -t[1]), 'h', arco * d), (f + 2, ('w', t[0] + d * 8, -t[1] + (12 if tipo == 'sube' else 0)), 'l')])
    elif tipo == 'rodilla': A.guion(lb, f - 6, f + 6, [(f - 3, ch, 's'), (f, pie_, 'h'), (f + 3, pie_, 'l'), (f + 6, ('h', 14, -58), 's')])
    elif lb: A.guion(lb, f - 6, f + 9, [(f - 3, ch, 's'), (f, ('w', t[0], -t[1]), 'h', arco * d), (f + 2, ('w', t[0] + d * 8, -t[1] + (10 if tipo == 'alza' else -12 if tipo == 'hacha' else 0)), 'l'), (f + 9, ('h', 24 if not giro else 4, -46), 's')])
    if sigue: A.pose(f + rec, sigue)
    A.smear.append((tip, f - 4, f + 3, 10 if pw < 1.2 else 14)); son(f - 5, 'whoosh', .4 + .1 * pw)
    if falla: return X
    impacto(f, *t, d, pw, col or A.kind, pausa, son_)
    if marca and lb: CONTACTOS.append((f, A, tip, t, V))
    return X
def impacto(f, x, y, d=1, pw=1.0, col='#ffd865', pausa=2, son_='hit'):
    ev(f, 'golpe', x=x, y=y, d=d, pw=pw, col=col); ev(f, 'tiembla', a=4 + 9 * pw, d=int(9 + 8 * pw))
    if pausa: PAUSAS.append((f, pausa))
    if son_: son(f, son_, .5 + .32 * pw, clamp(x / 500, -.4, .4) * 0)
def recibe(V, f, d, zona='cabeza', push=24, pw=1.0, luego='guardia', rec=26):
    """el impulso entra por donde pega y recorre el cuerpo: cuello, espalda, tronco, pelvis, manos"""
    V.desde(f); s = -d * (1 if V.T['face'](f) >= 0 else -1); r = lambda: R.uniform(.88, 1.12)   # s=+1: de frente
    for q in ('lean', 'bend', 'head', 'h', 'ax', 'ay', 'bx', 'by'): v = V.T[q](f); V.T[q].wipe(f, f + rec - 1); V.T[q].set(f, v, 'f')
    if zona == 'cabeza': V.golpe(f, head=-820 * s * pw * r(), manos=(-d * 160 * pw, 60)); V.golpe(f + 1, bend=-430 * s * pw * r()); V.golpe(f + 2, lean=-300 * s * pw * r()); V.golpe(f + 3, h=-170 * pw)
    if zona == 'menton': V.golpe(f, head=-1150 * pw, h=190 * pw, manos=(d * 60, -260 * pw)); V.golpe(f + 1, bend=-560 * pw * r()); V.golpe(f + 2, lean=-380 * pw)
    if zona == 'panza': V.golpe(f, bend=760 * s * pw * r(), manos=(-d * 420 * pw, 40)); V.golpe(f + 1, lean=460 * s * pw, head=560 * s * pw * r()); V.golpe(f + 3, h=-190 * pw); V.key(f + 9, a=(16, -34), b=(12, -38), lean=26, bend=34, head=4, h=58)
    if zona == 'pecho': V.golpe(f, bend=380 * s * pw * r(), lean=-420 * s * pw, manos=(-d * 380 * pw, -60)); V.golpe(f + 2, head=480 * s * pw * r()); V.golpe(f + 3, h=-150 * pw)
    if zona == 'guardia': V.golpe(f, lean=-240 * s * pw, bend=260 * s * pw, manos=(d * 260 * pw, 0)); V.golpe(f + 2, h=-210 * pw, head=180 * s * pw)
    if zona == 'espalda': V.golpe(f, bend=-520 * pw, lean=420 * pw, manos=(-d * 300 * pw, -120)); V.golpe(f + 1, head=-640 * pw); V.golpe(f + 3, h=-150 * pw)
    if push: V.empuja(f, d * push)
    if luego: V.pose(f + rec, luego)
    return V
def vuela(V, f, vx, vy, spin=None, gs=1.0, hasta=None, vuelve=16, tira=500, cabeza=260):
    """el cuerpo sale despedido como masa; quita la velocidad que ya traía"""
    a, b = V.at(f - 2), V.at(f); cv = [clamp(((b['hip'][i] + b['neck'][i]) - (a['hip'][i] + a['neck'][i])) / 2 * 30, -900, 900) for i in (0, 1)]
    q = {z: (R.uniform(-tira, tira), R.uniform(-tira, tira * .7)) for z in ('a2', 'b2', 'l2', 'm2')}
    V.rag(f, dict(all=(vx - .6 * cv[0], vy - .6 * cv[1]), head=((1 if vx > 0 else -1) * cabeza, -60), **q), hasta, spin if spin is not None else (1 if vx > 0 else -1) * R.uniform(4, 7), gs, vuelve)

# ---------- reloj: el impacto se congela y el tiempo perdido se recupera saliendo más rápido; la música no se mueve
def reloj(N):
    M = [float(i) for i in range(N + 1)]
    for f, d in PAUSAS:
        d = min(d, 7); L = 3 * d + 1
        for i in range(L):
            if f + i < N: M[f + i] = f + (i * .09 if i < d else lerp(d * .09, L, ((i - d + 1) / (L - d + 1)) ** .92))
    for a, b, fn in RAMPAS:
        for i in range(a, b): M[i] = a + (b - a) * fn((i - a) / (b - a))
    for i in range(1, N + 1): M[i] = max(M[i], M[i - 1])
    return M
RAMPAS = []

# ---------- cámara
def toma(a, b, quien=None, x=None, y=None, z=None, r=0, S=10, zmax=4.2, zmin=1.5, aire=62, alto=34, piso=40, dy=0): TOMAS.append(dict(a=a, b=b, quien=quien, x=x, y=y, z=z, r=r, S=S, zmax=zmax, zmin=zmin, aire=aire, alto=alto, piso=piso, dy=dy))
_caja = {}
def caja(h, q):
    key = (id(h), q)
    if key not in _caja:
        X0, X1, Y0, Y1 = [], [], [], []
        for w in h['quien']:
            if isinstance(w, tuple): X0.append(w[0] - 30); X1.append(w[0] + 30); Y0.append(w[1] - 30); Y1.append(w[1] + 30); continue
            J = w.at(q); xs = [J[z][0] for z in ('hip', 'head', 'neck')]; ys = [J[z][1] for z in ('hip', 'head', 'neck')]; X0.append(min(xs) - h['aire']); X1.append(max(xs) + h['aire']); Y0.append(min(ys) - h['alto']); Y1.append(min(4, max(ys) + h['piso'] + 40))
        _caja[key] = (min(X0), max(X1), min(Y0), max(Y1))
    return _caja[key]
def camara(n, CLK, ancho=1080, alto=1180):
    """devuelve x, y, zoom, giro y la toma; ancho y alto son los píxeles que puede ocupar la acción"""
    h = next((q for q in TOMAS if q['a'] <= n < q['b']), TOMAS[-1]); val = lambda v, d: d if v is None else v(n) if callable(v) else v; x, y, z = 0, -100, 2.5
    if h['quien']:
        o = [0] * 4; tot = 0; S_ = h['S']
        for i in range(-int(S_ * 2.4), int(S_ * 2.4) + 1, 2):
            w = math.exp(-(i / S_) ** 2 / 2); q = int(clamp(n + i, h['a'], h['b'] - 1)); r = caja(h, int(CLK[q])); tot += w
            for j in range(4): o[j] += w * r[j]
        a, b, t, p = (v / tot for v in o); z = clamp(min(ancho / (b - a), alto / (p - t)), h['zmin'], h['zmax']); x, y = (a + b) / 2, (t + p) / 2
    return val(h['x'], x), val(h['y'], y) + h['dy'], val(h['z'], z), val(h['r'], 0), h
