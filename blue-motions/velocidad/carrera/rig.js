import {act} from './face.js'
import * as T from 'three'
import {loadMikoReal} from '../references/MikoReal.js'
import {glove} from '../gloves.js'
const m=await loadMikoReal('../assets/blue.glb',null,1),g=m.group,h=[glove(g,-1),glove(g,1)],b={},S=Math.sin,C=Math.cos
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
window.sample=t=>{
 for(let [o,q,p] of orig){o.quaternion.copy(q);o.position.copy(p)}
 let e=(a,z)=>E((t-a)/(z-a)),P=(a,l)=>E(1-Math.abs(t-a)/l)
 let run=t<18.3||t>=23.84&&t<29.82||t>=44.93&&t<46.42
 let shock=P(3.76,.86)+P(10.76,1.27)+P(17.91,2.22)+P(19.65,1.22)+P(21.53,.54)+P(33.6,.63)+P(41.77,1.32)+P(46.82,.86)
 let mood=shock>.33?'surprised':'smirk'
 let a=t<13.4?t*1.57:t<18.3?21.038+(t-13.4)*.56:t*1.68
 if(run)m.setClipTime('Run',a)
 else if(t<23.84||t>=46.42)m.setClipTime('React_Shock',t<23.84?t-18.3:t-46.42,true)
 else if(t<32.3||t>=38.86&&t<40.33)m.blendClips('Idle',t,'Shrug',t<32.3?t-29.82:t-38.86,t<32.3?P(31.13,1.37):P(39.6,.77))
 else m.setClipTime('Idle',t)
 b.head.rotateY(.057*S(3*t)-.54*P(3.35,1.34)+.43*P(21.22,1.25)+.31*P(40.7,.9)-.61*e(46.7,47.47))
 b.head.rotateZ(.12*P(32.78,1.16)-.14*P(39.61,.67))
 b.head.rotateX(.055*S(4*t)+.27*P(22,.8)+.19*P(33.63,.62))
 if(run){b.spine_02.rotateX(.16+.06*S(a*18.48));b.spine_03.rotateY(.12*S(a*9.24));b.head.rotateX(-.18)}
 g.updateMatrixWorld(true)
 for(let [i,s] of ['r','l'].entries()){
 let pos=k=>b[k+'_'+s].getWorldPosition(new T.Vector3())
 h[i].update(pos('lowerarm'),pos('hand'),mood=='surprised'?.23:.83,.21*S(t*7))
 }
 act(m.faceCanvas.canvas.getContext("2d"),t,null,shock,.36,0,0)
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
