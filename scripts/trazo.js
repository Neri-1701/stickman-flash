// Si J trae Qc, W y Dr (modelos.py), cada miembro cambia de curva, grosor y arrastre en cada cuadro.
// trazo.js: dibuja en Canvas un cuerpo calculado por cuerpo.py. J = articulaciones, V = las del cuadro anterior.
const BR=[6,5.7,5.3,5,4.9,4.9,4.9,5,5,4.8,4.5,5],PI_=[6.4,6.4,6,5.5,5.3,5.3,5.4,5.5,5.4,5,4.6,4.9],TO=[6.6,6.4,6.2,6.3,6.7,7,6.8,5.8,5],mz=(a,b,u)=>a+(b-a)*u
function contorno(P,W){let L=[],R=[],n=P.length,t0,t1;P.forEach((p,i)=>{let a=P[Math.max(i-1,0)],b=P[Math.min(i+1,n-1)],x=b[0]-a[0],y=b[1]-a[1],m=Math.hypot(x,y)||1,w=W[i];L.push([p[0]-y/m*w,p[1]+x/m*w]);R.push([p[0]+y/m*w,p[1]-x/m*w]);if(!i)t0=Math.atan2(y,x);if(i==n-1)t1=Math.atan2(y,x)})
let cap=(p,w,t)=>[1.1,.55,0,-.55,-1.1].map(q=>[p[0]+Math.cos(t+q)*w,p[1]+Math.sin(t+q)*w]);return[...L,...cap(P[n-1],W[n-1],t1),...R.reverse(),...cap(P[0],W[0],t0+Math.PI)]}
function linea(A,B,C,k,v,q=.62,D=1){let[x,y]=v,m=Math.hypot(x,y),g=m>.001?-Math.min(7*D*k,m*.1*D)/m:0,o=[];x*=g;y*=g // el miembro se dobla en contra de su velocidad
let p=[mz(A[0],B[0],q),mz(A[1],B[1],q)],r=[mz(C[0],B[0],q),mz(C[1],B[1],q)];for(let u of[0,.34,.68]){let b=4*u*(1-u)*.35;o.push([mz(A[0],p[0],u)+x*b,mz(A[1],p[1],u)+y*b])}
for(let i=0;i<6;i++){let u=i/5,w=1-u,b=.5+.5*Math.sin(u*Math.PI);o.push([w*w*p[0]+2*u*w*B[0]+u*u*r[0]+x*b,w*w*p[1]+2*u*w*B[1]+u*u*r[1]+y*b])}
for(let u of[.32,.66,1]){let b=(1-u)**1.2*.8;o.push([mz(r[0],C[0],u)+x*b,mz(r[1],C[1],u)+y*b])}return o}
function pinta(c,pts,col){let n=pts.length,m=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2];c.fillStyle=col;c.beginPath();c.moveTo(...m(pts[n-1],pts[0]));pts.forEach((p,i)=>c.quadraticCurveTo(...p,...m(p,pts[(i+1)%n])));c.fill()}
function cuerpo(c,J,V,est){let k=est.k||1,cerca=J.f>=0,[na,fa,nl,fl]=cerca?['a','b','l','m']:['b','a','m','l'],hv=[J.hip[0]-V.hip[0],J.hip[1]-V.hip[1]],g=est.borde||2.4
let mi=(q,o,W)=>[linea(o,J[q+1],J[q+2],k,[J[q+2][0]-V[q+2][0]-hv[0],J[q+2][1]-V[q+2][1]-hv[1]],(J.Qc||{})[q],(J.Dr||{})[q]),W.map(w=>w*k*((J.W||{})[q]||1))],h=J.hip,m=J.mid,n=J.neck,X=2*m[0]-(h[0]+n[0])/2,Y=2*m[1]-(h[1]+n[1])/2
let T=[[...Array(9)].map((_,i)=>{let u=i/8,w=1-u;return[w*w*h[0]+2*u*w*X+u*u*n[0],w*w*h[1]+2*u*w*Y+u*u*n[1]]}),TO.map(w=>w*k)]
let bl=mi(fa,J['s'+fa],BR),pl=mi(fl,h,PI_),pc=mi(nl,h,PI_),bc=mi(na,J['s'+na],BR),B=q=>pinta(c,contorno(q[0],q[1].map(w=>w+g)),est.luz),F=(q,col)=>pinta(c,contorno(...q),col),D=(p,r,col)=>{c.fillStyle=col;c.beginPath();c.arc(...p,r,0,7);c.fill()}
let te=est.telas||[];if(te[0])tela(c,te[0],5*k,2*k,est.tela);B(bl);F(bl,est.lejos);B(pl);F(pl,est.lejos);B(T);B(pc);D(J.head,17*k+g,est.luz);F(T,est.tinta);F(pc,est.tinta);D(J.head,17*k,est.tinta);if(te[1])tela(c,te[1],4.4*k,1.8*k,est.tela)
c.save();c.translate(...J.head);c.rotate(Math.atan2(J.up[0],-J.up[1]));c.scale((cerca?1:-1)*Math.max(.3,Math.abs(J.f))*k,k);c.fillStyle=est.tela;c.beginPath();for(let p of[[-17,-8.5],[15.4,-9],[17,-2],[-17.4,-1]])c.lineTo(...p);c.fill();c.fillStyle='#fff';c.beginPath();for(let p of[[3,.7],[15,5],[14.2,7.7],[5,6.8]])c.lineTo(...p);c.fill();c.restore()
B(bc);F(bc,est.tinta);D(bc[0][0],6.1*k,est.tinta)} // el disco une el brazo de cerca con el hombro sin que se vea el borde
function tela(c,p,w0,w1,col){let z=[],m=p.length;for(let i=0;i<m-1;i++){let[a,b,d,e]=[p[Math.max(i-1,0)],p[i],p[i+1],p[Math.min(i+2,m-1)]];for(let j=0;j<3;j++){let u=j/3;z.push([0,1].map(k=>.5*(2*b[k]+(d[k]-a[k])*u+(2*a[k]-5*b[k]+4*d[k]-e[k])*u*u+(3*b[k]-a[k]-3*d[k]+e[k])*u**3)))}}z.push(p[m-1]);pinta(c,contorno(z,z.map((_,i)=>mz(w0,w1,i/(z.length-1)))),col)}
