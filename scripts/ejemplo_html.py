"""ejemplo_html.py: reproductor autónomo para cualquier Mundo del motor 6.0. escribe(ruta, mundo, golpes, cuadros)"""
import os, json, math
from vivo import Q
AQUI = os.path.dirname(os.path.abspath(__file__)); CL = 'hip mid neck head sa sb a1 a2 b1 b2 l1 l2 m1 m2'.split()
EST = dict(mac=dict(luz='#25dafa', tinta='#080814', lejos='#10384e', tela='#3aa8ff'), maton=dict(luz='#ff5a72', tinta='#080814', lejos='#4a1020', tela='#c22c48'), kro=dict(luz='#ff264c', tinta='#05030c', lejos='#3a0a1c', tela='#a3122e'), novia=dict(luz='#ff8ac0', tinta='#080814', lejos='#5a2444', tela='#ff5fa8'))
def cinta(a, N, largo=6, paso=7.5):
    """banda de la cabeza como cadena con inercia"""
    J = a.at(0); d = -1 if J['f'] > 0 else 1; P = [[J['head'][0] + d * (16 + i * paso), J['head'][1] - 5] for i in range(largo)]; O = [list(p) for p in P]; out = []
    for n in range(N):
        J = a.at(n); x = J['head'][0] - 15 * J['f'] * a.k; y = J['head'][1] - 5 * a.k
        for i in range(1, largo): vx, vy = P[i][0] - O[i][0], P[i][1] - O[i][1]; O[i] = list(P[i]); P[i][0] += vx * .9; P[i][1] = min(-3, P[i][1] + vy * .9 + .32)
        P[0] = [x, y]
        for _ in range(4):
            for i in range(1, largo): dx, dy = P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]; m = math.hypot(dx, dy) or 1; P[i] = [P[i - 1][0] + dx / m * paso, P[i - 1][1] + dy / m * paso]
        out.append([[round(v, 1) for v in p] for p in P])
    return out
def escribe(ruta, W, G, N, titulo='Mac contra tres'):
    """último actor de W = al frente y protagonista de la cámara"""
    r = lambda p: [round(p[0], 1), round(p[1], 1)]; TE = [cinta(a, N) if a.kind == 'mac' else None for a in W.A]; D = []
    for n in range(N):
        F = []
        for a, te in zip(W.A, TE):
            J = a.at(n); d = {z: r(J[z]) for z in CL}; d.update(f=round(J['f'], 2), up=[round(v, 3) for v in J['up']]); te and d.update(telas=[te[n]])
            for z in ('Qc', 'W', 'Dr'): z in J and d.update({z: {k: round(v, 2) for k, v in J[z].items()}})
            F.append(d)
        D.append(F)
    H = []
    for t, X, tip, V, pw, z in G:
        if V is None: continue
        n = int(round(t * Q)); p = V.at(n)['hip'] if X is None else X.at(n)[tip]; H.append([n, *r(p), pw, 'azul' if X is not None and X.kind == 'mac' else 'rojo'])
    j = lambda v: json.dumps(v, separators=(',', ':')); open(ruta, 'w', encoding='utf-8').write(PAG.replace('TITULO', titulo).replace('TRAZO', open(os.path.join(AQUI, 'trazo.js'), encoding='utf-8').read()).replace('MAX', str(N - 1)).replace('ESTILOS', j([dict(EST.get(a.kind, EST['maton']), k=a.k) for a in W.A])).replace('DATA', j(D)).replace('HITS', j(H)))
PAG = '''<!doctype html><html lang=es><meta charset=utf-8><meta name=viewport content="width=device-width"><title>TITULO</title><style>body{margin:0;background:#15131f;color:#eee;font:15px system-ui;padding:14px}canvas{width:100%;border-radius:8px}button,select{font:inherit;padding:8px 12px}input[type=range]{width:100%;margin:12px 0}</style>
<canvas id=c width=1600 height=860></canvas><input id=s type=range min=0 max=MAX value=0 aria-label=Cuadro><button id=p>Pausa</button> <button id=a>-1</button> <button id=d>+1</button> <select id=v aria-label=Velocidad><option value=1>1x<option value=.5>0.5x<option value=.25>0.25x</select> <label><input type=checkbox id=e> Sin efectos</label> <span id=o></span><script>TRAZO
const D=DATA,H=HITS,c=document.getElementById('c').getContext('2d'),E=i=>document.getElementById(i),ES=ESTILOS;let f=0,r=1,L=performance.now(),cx=0
function dr(){let F=Math.max(0,Math.floor(f))%D.length,G=D[Math.max(F-1,0)],S=0,W=0;for(let i=-14;i<15;i++){let q=D[Math.min(Math.max(F+i,0),D.length-1)],w=Math.exp(-i*i/90);S+=w*q[q.length-1].hip[0];W+=w}cx=S/W
let x=D[F],z=2.15;c.setTransform(1,0,0,1,0,0);c.fillStyle='#4b2f63';c.fillRect(0,0,1600,860);let sh=0;if(!E('e').checked)for(let h of H){let t=F-h[0];if(t>=0&&t<14)sh+=Math.sin(F*2.1)*9*h[3]*(1-t/14)**2}
c.setTransform(z,0,0,z,800-cx*z+sh,760);c.fillStyle='#2a1a40';c.fillRect(cx-900,0,1800,200);c.fillStyle='#ffc1ac';c.fillRect(cx-900,0,1800,2.4);for(let i=-30;i<30;i++)c.fillRect(i*60,8,26,1.4)
if(!E('e').checked)for(let h of H){let t=F-h[0];if(t>=0&&t<7){let R=(17+21*h[3])*(1-t/28);c.fillStyle=h[4]=='azul'?'#25dafa':'#ff5a72';c.beginPath();for(let i=0;i<18;i++){let q=i*Math.PI/9+h[0],s=i%2?R*.34:R*(.75+.5*Math.abs(Math.sin(i*7+h[0])));c.lineTo(h[1]+Math.cos(q)*s,h[2]+Math.sin(q)*s)}c.fill()}}
x.forEach((J,i)=>cuerpo(c,J,G[i],{...ES[i],telas:J.telas}));E('s').value=F;E('o').textContent=F+' / MAX'+(H.some(h=>h[0]==F)?'  CONTACTO':'')}
function lp(n){if(r)f=(f+(n-L)*.06*E('v').value)%D.length;L=n;dr();requestAnimationFrame(lp)}let st=k=>{r=0;f=(Math.floor(f)+k+D.length)%D.length};E('p').onclick=()=>{r=!r;E('p').textContent=r?'Pausa':'Reproducir'};E('a').onclick=()=>st(-1);E('d').onclick=()=>st(1);E('s').oninput=e=>{r=0;f=+e.target.value};onkeydown=e=>{if(e.key=='ArrowLeft')st(-1);if(e.key=='ArrowRight')st(1);if(e.key==' '){e.preventDefault();E('p').click()}};requestAnimationFrame(lp)</script></html>'''
