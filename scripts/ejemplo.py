"""Pelea corta con el motor 5.0: python3 scripts/ejemplo.py salida.html  -> comprueba y escribe un reproductor autónomo"""
import sys, os, json; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from control import *
N = 330; A = Cuerpo(-190, 1, 'baja', 'azul'); B = Cuerpo(190, -1, 'baja', 'rojo', fase=.4)
def C(n):
    for q in (A, B): q.compile(min(n, N))
# los dos corren y sus puños chocan (el pulso es de 10 cuadros)
for q, d in ((A, 1), (B, -1)): q.T['x'].set(18, -190 * d, 'f'); q.T['x'].set(26, -168 * d); q.T['x'].set(44, -80 * d); q.pose(16, 'resorte'); q.pose(26, 'esprint')
pega(A, B, 50, 'cruz', 1, en=(0, -114), antes=6, carga=False, sigue=None, pw=1.6, pausa=4); pega(B, A, 50, 'cruz', -1, en=(0, -114), antes=6, carga=False, sigue=None, falla=True)
for q, d in ((A, 1), (B, -1)): q.golpe(51, lean=-300, bend=160, manos=(-d * 200, -100)); q.empuja(52, -d * 44, 4); q.pose(60, 'freno'); q.pose(70, 'guardia')
C(110); B.ir(66, 78, 50); B.quieto(79); C(110)
# rojo tira y falla, azul se echa atrás y responde al cuerpo y a la cabeza
A.ir(64, 78, -46); C(110); y = A.at(82)['head']; A.pose(89, 'fuera', lean=-34, bend=-12, head=20, h=58); A.ir(82, 91, A.x(82) - 16); C(120)
pega(B, A, 90, 'cruz', -1, en=(y[0] - 4, y[1]), falla=True, sigue=None, antes=7); C(130)
pega(A, B, 100, 'gancho', 1, 'panza', pw=1.1, sigue=None); recibe(B, 100, 1, 'panza', 26, 1.15, None); C(140)
pega(A, B, 110, 'cruz', 1, 'cabeza', antes=7, pw=1.2, rec=18); recibe(B, 110, 1, 'cabeza', 62, 1.25, None); B.pose(121, 'fuera'); C(160)
# rojo contesta con patada; azul la aguanta y derrapa
A.ir(116, 128, B.x(124) - 92); A.pose(128, 'cubre', h=62); C(160); pega(B, A, 130, 'lateral', -1, 'guardia', pw=1.35, pausa=3, rec=18); recibe(A, 130, -1, 'guardia', 0, 1.3, None); A.empuja(130, -120, 9); A.pose(141, 'derrape'); C(200)
# remate: carrera, patada y caída con física
A.pose(158, 'resorte'); A.quieto(160); A.pose(168, 'esprint'); B.pose(168, 'lista'); C(200); A.T['x'].set(180, B.x(180) - 118); C(220)
pega(A, B, 190, 'lateral', 1, 'pecho', antes=8, pw=2.2, pausa=6, sigue='guardia', rec=28); C(230); vuela(B, 190, 900, -420, spin=8); A.pose(262, 'pie'); C(N); RAMPAS.append((178, 190, lambda u: u ** 1.4))
for q in (A, B): viste(q)
M = reloj(N); ok = informe([A, B], N, 10, M)
red = lambda p: [round(p[0], 1), round(p[1], 1)]; CL = 'hip mid neck head sa sb a1 a2 b1 b2 l1 l2 m1 m2'.split()
def foto(q, f): J = q.at(f); d = {z: red(J[z]) for z in CL}; d.update(f=round(J['f'], 2), up=[round(v, 3) for v in J['up']], telas=[[red(p) for p in q.telas[z].at(f)] for z in ('b1', 'b2')]); return d
D = [[foto(q, M[n]) for q in (B, A)] for n in range(N)]; H = [[f, round(d['x'], 1), round(d['y'], 1), d['pw'], d['col']] for f, t, d in EV if t == 'golpe']
PAG = '''<!doctype html><html lang=es><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Impulso</title><style>body{margin:0;background:#15131f;color:#eee;font:15px system-ui;padding:14px}canvas{width:100%;border-radius:8px}button,select{font:inherit;padding:8px 12px}input[type=range]{width:100%;margin:12px 0}</style>
<canvas id=c width=1600 height=860></canvas><input id=s type=range min=0 max=MAX value=0 aria-label=Cuadro><button id=p>Pausa</button> <button id=a>-1</button> <button id=d>+1</button> <select id=v aria-label=Velocidad><option value=1>1x<option value=.5>0.5x<option value=.25>0.25x</select> <label><input type=checkbox id=e> Sin efectos</label> <span id=o></span><script>TRAZO
const D=DATA,H=HITS,c=document.getElementById('c').getContext('2d'),E=i=>document.getElementById(i),ES=[{luz:'#ff264c',tinta:'#080814',lejos:'#4a1020',tela:'#ff4a62'},{luz:'#25dafa',tinta:'#080814',lejos:'#10384e',tela:'#3aa8ff'}];let f=0,r=1,L=performance.now(),cx=0
function dr(){let F=Math.max(0,Math.floor(f))%D.length,G=D[Math.max(F-1,0)],S=0,W=0;for(let i=-14;i<15;i++){let q=D[Math.min(Math.max(F+i,0),D.length-1)],w=Math.exp(-i*i/90);S+=w*(q[0].hip[0]+q[1].hip[0])/2;W+=w}cx=S/W
let x=D[F],an=Math.abs(x[0].hip[0]-x[1].hip[0]),z=Math.min(3.6,1600/(an+240));c.setTransform(1,0,0,1,0,0);c.fillStyle='#4b2f63';c.fillRect(0,0,1600,860);let sh=0;if(!E('e').checked)for(let h of H){let t=F-h[0];if(t>=0&&t<14)sh+=Math.sin(F*2.1)*9*h[3]*(1-t/14)**2}
c.setTransform(z,0,0,z,800-cx*z+sh,740);c.fillStyle='#2a1a40';c.fillRect(cx-900,0,1800,200);c.fillStyle='#ffc1ac';c.fillRect(cx-900,0,1800,2.4);for(let i=-30;i<30;i++)c.fillRect(i*60,8,26,1.4)
if(!E('e').checked)for(let h of H){let t=F-h[0];if(t>=0&&t<7){let R=(17+21*h[3])*(1-t/28);c.fillStyle=h[4]=='azul'?'#25dafa':'#ff5a72';c.beginPath();for(let i=0;i<18;i++){let q=i*Math.PI/9+h[0],s=i%2?R*.34:R*(.75+.5*Math.abs(Math.sin(i*7+h[0])));c.lineTo(h[1]+Math.cos(q)*s,h[2]+Math.sin(q)*s)}c.fill()}}
x.forEach((J,i)=>cuerpo(c,J,G[i],{...ES[i],telas:J.telas}));E('s').value=F;E('o').textContent=F+' / MAX'+(H.some(h=>h[0]==F)?'  CONTACTO':'')}
function lp(n){if(r)f=(f+(n-L)*.06*E('v').value)%D.length;L=n;dr();requestAnimationFrame(lp)}let st=k=>{r=0;f=(Math.floor(f)+k+D.length)%D.length};E('p').onclick=()=>{r=!r;E('p').textContent=r?'Pausa':'Reproducir'};E('a').onclick=()=>st(-1);E('d').onclick=()=>st(1);E('s').oninput=e=>{r=0;f=+e.target.value};onkeydown=e=>{if(e.key=='ArrowLeft')st(-1);if(e.key=='ArrowRight')st(1);if(e.key==' '){e.preventDefault();E('p').click()}};requestAnimationFrame(lp)</script></html>'''
if __name__ == '__main__':
    if len(sys.argv) > 1: j = lambda v: json.dumps(v, separators=(',', ':')); open(sys.argv[1], 'w', encoding='utf-8').write(PAG.replace('TRAZO', open(os.path.join(AQUI, 'trazo.js'), encoding='utf-8').read()).replace('MAX', str(N - 1)).replace('DATA', j(D)).replace('HITS', j(H)))
    sys.exit(0 if ok else 1)
