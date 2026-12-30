const fs=require('fs'),assert=require('assert')
const src=fs.readFileSync(process.argv[2]||'demos/Rafaga.html','utf8').split('<script>')[1].split('const el=')[0]
eval(src+`
for(let i=0;i<130;i++){
 let t=clock(i),a=rig(A,t),b=rig(B,t)
 if(process.argv.includes('--frames'))console.log(JSON.stringify(scene(i)))
 for(let k of [a,b])for(let l of k.legs)assert(Math.hypot(l[0][0]-l[2][0],l[0][1]-l[2][1])<=98.01,'reach '+i)
 if(i===25)assert(Math.hypot(a.legs[0][2][0]-438,a.legs[0][2][1]-181)<12)
 if(i===61)assert(Math.hypot(a.arms[1][2][0]-b.neck[0],a.arms[1][2][1]-b.neck[1])<12)
 if(i===70)assert(Math.hypot(a.arms[0][2][0]-(b.neck[0]+b.hip[0])/2,a.arms[0][2][1]-(b.neck[1]+b.hip[1])/2)<12)
 if(i===83)assert(Math.hypot(a.arms[1][2][0]-b.head[0],a.arms[1][2][1]-b.head[1])<22)
 for(let [c,w,p] of scene(i,true))assert(p.flat().every(Number.isFinite))
}`)
