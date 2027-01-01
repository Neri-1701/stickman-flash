"""gestos.py: piezas que se repiten: correr, caer, levantarse, colgar sin fuerza. camina() está en vivo.py"""
from vivo import *
def base(a): return 360 * round(a.D[-1]['L'][0] / 360)
def corre(a, t, pasos, dt=3.0, L=(20, 10, -14), h=70):
    """pasos = dónde pisa cada zancada; cada pie se clava y el cuerpo pasa por encima"""
    b = base(a); q = 'l' if abs(a.D[-1]['w'] - 1) > .5 else 'm'
    for i, x in enumerate(pasos):
        o = 'm' if q == 'l' else 'l'; sg = 1 if q == 'l' else -1; w = 1 if q == 'l' else 0
        a.d(t, **{q: x, o: ('h', -26, -52), 'w': w, 'h': h - 3, 'L': (b + L[0], L[1], L[2]), 'a': (-20 * sg + 8, -34), 'b': (22 * sg + 6, -28)}); a.d(t + dt * .5, **{o: ('h', 20, -48), 'h': h + 3}); t += dt; q = o
    return t
def cae(a, t, x0, x1, T=11, alto=34, dura=6, fondo=12):
    """sale despedido hacia atrás y cae de espaldas en x1"""
    b = base(a); d = 1 if x1 > x0 else -1
    a.dd(t, (T * .14, dict(L=(b + 26, 42, 20), l=('h', 36, -60), m=('h', 50, -46), a=(52, -6), b=(46, 16), w=.5)), (T * .22, dict(L=(b + 6, 38, 16), l=('h', 64, -26), m=('h', 72, -6), a=(50, 24), b=(38, 42))), (T * .34, dict(L=(b - 44, 12, 0), l=('h', 68, 10), m=('h', 58, 34), a=(20, 54), b=(0, 58))), (T * .3, dict(L=(b - 88, -6, -10), h=10, l=('h', 68, 30), m=('h', 46, 54), a=(-20, 50), b=(-40, 40), s=x1)), (3, dict(L=(b - 95, 6, 4), h=9, l=('h', 74, 5), m=('h', 60, 18), a=(-30, 20), b=(-50, 10), s=x1 + d * fondo)), (dura, dict(L=(b - 92, 2, 2), h=8, s=x1 + d * fondo * 1.6)))
    a.vuela(t, t + T, alto=alto); a.empuja(t, (x1 - x0) / (T / DPS), d=1); return t + T + 3 + dura
def levanta(a, t, x, f=None, T=10):
    """se sienta, mete los pies, empuja el piso y queda en guardia"""
    b = base(a) if a.D[-1]['L'][0] > -300 or True else 0; b = 360 * round((a.D[-1]['L'][0] + 90) / 360); q = a.D[-1]['f']
    a.dd(t, (T * .3, dict(L=(b - 34, 30, 10), h=12, l=x + 24 * q, m=('h', 40, -2), a=(30, -20), b=(-36, -24), s=x - 18 * q)), (T * .3, dict(L=(b + 40, 30, -24), h=30, l=x + 24 * q, m=x - 8 * q, a=(26, -40), b=(-4, -44), w=.6)), (T * .4, dict(f=f or q, L=(b + 12, 14, -14), h=67, l=x + 22 * (f or q), m=x - 24 * (f or q), a=(28, -4), b=(14, -14), w=.5)))
    return t + T
def sueltas(L, q=0):
    """cuerpo sin fuerza o en el aire: los miembros cuelgan del tronco girado L grados"""
    c, s_ = math.cos(L * RAD), math.sin(L * RAD); R_ = lambda x, y: ('h', x * c + y * s_, -x * s_ + y * c)
    P = (((20, -66), (-8, -72), (30, 30), (-10, 44)), ((44, -48), (10, -66), (44, 10), (10, 50)), ((10, -70), (40, -50), (10, 54), (-34, 30)), ((-20, -60), (26, -64), (40, 30), (34, -10)))[q]; r = [R_(*p) for p in P]; return dict(l=r[0], m=r[1], a=r[2][1:], b=r[3][1:])
