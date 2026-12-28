import * as T from 'three'
import {loadMikoReal} from '../velocidad/references/MikoReal.js'
import {glove} from '../velocidad/gloves.js'
const m=await loadMikoReal('../velocidad/assets/blue.glb',null,1),g=m.group,h=[glove(g,-1),glove(g,1)],b={},S=Math.sin,C=Math.cos
let objects=[],data=[],idx=[],offset=0,body
m.model.traverse(o=>{if(o.isBone)b[o.name]=o})
g.children[1].visible=false
const image=map=>{let q=document.createElement('canvas'),d=map.image;q.width=d.width;q.height=d.height;q.getContext('2d').drawImage(d,0,0);return q.toDataURL()}
g.traverseVisible(o=>{
 if(!o.isMesh||o.material.side===T.BackSide)return
 const a=o.geometry.attributes,mat=o.material,kind=mat.map?o.name.includes('Face')?2:1:0
 if(kind===1)body=image(mat.map)
 objects.push(o)
 let n=data.length/20
 for(let i of o.geometry.index.array)idx.push(i+n)
 for(let j=0;j<a.position.count;j++){
 let col=mat.color.clone()
 if(a.color)col.multiply(new T.Color().fromBufferAttribute(a.color,j))
 const read=(v,n)=>Array.from({length:n},(_,k)=>v.getComponent(j,k))
 data.push(...read(a.position,3),...read(a.normal,3),...(a.uv?read(a.uv,2):[0,0]),...col.convertLinearToSRGB().toArray(),kind,...(a.skinIndex?read(a.skinIndex,4).map(i=>i+offset):[offset,0,0,0]),...(a.skinWeight?read(a.skinWeight,4):[1,0,0,0]))
 }
 offset+=o.skeleton?.bones.length||1
})
function encode(q){
 const a=new Uint8Array(q.buffer);let out=''
 for(let j=0;j<a.length;j+=16384)out+=String.fromCharCode(...a.subarray(j,j+16384))
 return btoa(out)
}
window.init=()=>[encode(new Float32Array(data)),encode(new Uint32Array(idx)),body,offset]
let small=document.createElement('canvas');small.width=small.height=256
const clamp=t=>Math.min(1,Math.max(0,t)),E=x=>(x=clamp(x),x*x*(3-2*x))
const orig=Object.values(b).map(o=>[o,o.quaternion.clone(),o.position.clone()])
const B=b,V=(...a)=>new T.Vector3(...a),Q=()=>new T.Quaternion(),pos=b=>b.getWorldPosition(V()),ori=b=>b.getWorldQuaternion(Q()),rest={},cap=null
g.updateMatrixWorld(true)
for(let [o,q,p] of orig)rest[o.name]=[p,q,ori(o)]
const setQ=(b,q)=>b.quaternion.copy(ori(b.parent).invert().multiply(q));
function aim(a,b,p){let q=Q().setFromUnitVectors(pos(b).sub(pos(a)).normalize(),p.clone().sub(pos(a)).normalize());setQ(a,q.multiply(ori(a)))}
function leg(s,target,roll){
 let a=B['thigh_'+s],b=B['calf_'+s],f=B['foot_'+s],A=pos(a),dir=target.clone().sub(A),l=pos(b).distanceTo(A),r=pos(b).distanceTo(pos(f)),d=Math.min(dir.length(),l+r-.00001);dir.normalize()
 let D=s=='l'?1:-1,base=D==1?12:0
 let pole=V(D*.053,0,1)
 if(cap){
  const thigh=V(...cap.slice(base+6,base+9)),shin=V(...cap.slice(base+9,base+12)).normalize()
  let hint=thigh.addScaledVector(shin,-thigh.dot(shin))
  pole.x+=Math.max(-.22,Math.min(.22,hint.x*.76))
  pole.y+=hint.y*.36
 }
 pole.addScaledVector(dir,-dir.dot(pole)).normalize()
 let u=(l*l-r*r+d*d)/(2*d)
 aim(a,b,A.addScaledVector(dir,u).addScaledVector(pole,Math.sqrt(Math.max(0,l*l-u*u))))
 aim(b,f,target)
 B['jointFlex_'+s].quaternion.copy(rest[b.name][1]).slerp(b.quaternion,.5)
 setQ(f,Q().setFromAxisAngle(V(1,0,0),roll).multiply(rest[f.name][2]))
}
const motion=await (await fetch("motion.json")).json()
window.sample=t=>{
 for(let [o,q,p] of orig){o.quaternion.copy(q);o.position.copy(p)}
 let e=(a,z)=>E((t-a)/(z-a)),P=(a,l)=>E(1-Math.abs(t-a)/l)
 const f=1.36*t

 let [x,w,mouth]=motion[Math.round(t*24)]
 let cycle=(x+14)/1.20,angle=cycle*6.283185
 let shrug=P(1.96,.72)+P(14.82,1.01)+P(17.42,.66)+P(23.04,.77)+P(30.36,1.22)
 let sleep=e(35.4,36.42),tray=e(17.99,18.28)-e(19.63,20.09),load=e(20.3,20.8)-e(22.36,22.89)
 let wave=P(11.55,1.13)+P(24.85,1.13)+P(32.96,1.13)+P(37.64,.78)
 let shock=P(19.76,.52)+P(22.83,.84)+P(28.43,.95)+P(35.62,.59)
 let mood=shock>.27?'surprised':(t>28.9&&t<31.1||t>20.4&&t<22.7)?'grit':t<15||t>32?'smirk':'cocky'
 b.Root.position.add(V(.03*S(angle)*w,-.052-.022*C(2*angle)*w-.052*shock,.016*S(2*angle)*w))
 b.pelvis.rotateY(.112*C(angle)*w)
 b.spine_02.rotateX(.045+.041*S(t*4)*(1-sleep)+.21*load-.16*shock-.09*sleep)
 b.head.rotateY(.15*S(t*4)-.46*w+.38*P(2.56,.62)-.35*P(27.86,1.55)+.39*P(30.48,.74))
 b.head.rotateX(.061*C(7*t)*(1-sleep)+.19*load-.2*shock+.12*P(27.91,.72))
 b.head.rotateZ(.21*shrug+.11*S(t*3)+.19*sleep)
 g.updateMatrixWorld(true)
 for(let [i,s] of ['r','l'].entries()){
 let pos=k=>b[k+'_'+s].getWorldPosition(new T.Vector3())
 let d=i?1:-1,u=(cycle+.5*i)%1,v=clamp((u-.52)/.48)
 let dz=.31-1.20*u+1.20*E(v)
 leg(s,V(d*.108,.096+w*.131*S(Math.PI*v)**1.5,dz*w),.28*w*S(2*Math.PI*v))
 let swing=-C(angle-i*Math.PI)*w,lift=i?0:wave,H=i?0:tray
 let up=b['upperarm_'+s],lo=b['lowerarm_'+s],hand=b['hand_'+s]
 aim(up,lo,pos('upperarm').add(V(d*(.18+.76*shrug+.83*lift+.3*shock+.95*H),-.99+.77*lift+.26*shrug,.49*swing-.16+.3*shock+.45*load+.56*H+.09*S(t))))
 aim(lo,hand,pos('lowerarm').add(V(d*(.07+.13*shrug-.46*load)+.25*S(19*t)*lift,-.94+1.99*lift+1.38*shrug+.91*shock+.37*H+.61*load+.11*S(6*t),.36+.47*swing+.45*shock+.55*shrug+.7*load+.62*H)))
 g.updateMatrixWorld(true)
 h[i].update(pos('lowerarm'),pos('hand'),(.49-.37*lift),.21*S(t*7))
 }
 m.setExpression({mood,blink:Math.max(P(t%2.43,0.115),P((t%2.43)-2.43,.115),sleep),blush:.62*shrug,mouthOpen:mouth*(1-sleep)+.24*shock,lookX:.54*S(3*t),lookY:.38*load})
 small.getContext('2d').clearRect(0,0,256,256)
 small.getContext('2d').drawImage(m.faceCanvas.canvas,0,0,256,256)
 let arr=[]
 for(let o of objects){
 if(!o.skeleton){arr.push(...o.matrixWorld.elements);continue}
 o.skeleton.update()
 let f=new T.Matrix4(),l=o.matrixWorld.clone().multiply(o.bindMatrixInverse)
 for(let i=0;i<o.skeleton.bones.length;i++)arr.push(...f.fromArray(o.skeleton.boneMatrices,16*i).premultiply(l).multiply(o.bindMatrix).elements)
 }
 return [encode(new Float32Array(arr)),small.toDataURL(),['head','hand_r','hand_l','foot_r','foot_l'].map(n=>b[n].getWorldPosition(new T.Vector3()).toArray())]
}
