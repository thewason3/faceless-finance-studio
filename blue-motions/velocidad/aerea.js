import * as T from 'three'
export function aerial(scene){
const city=new T.Group();scene.add(city)
const m=new Map(),geo=new T.BoxGeometry()
function box(x,y,z,a,b,c,color){
 if(!m.has(color))m.set(color,[])
 m.get(color).push(new T.Matrix4().makeScale(a,b,c).setPosition(x,y,z))
}
let seed=71,r=()=>((seed=seed*16807%2147483647)/2147483647)
box(0,-.1,0,242,.18,128,0x49867d)
box(0,0,0,236,.03,20,0x474960)
for(let d of [-1,1]){
 box(0,.04,d*8.7,236,.03,.24,0xffcc63)
 box(0,.05,d*11,240,.12,3.8,0xf5ddc4)
 for(let j=-12;j<=12;j++){
 box(j*10,.05,d*3.7,4,.03,.18,0xfff7bc)
 let a=j*10,h=5+6*r()
 box(a,h*.5,21*d,9.83,h,14,0xe9a16d)
 box(a,h,21*d,9.9,.25,14.2,[0xda6252,0x977da9,0xfac46a,0x38839b][Math.floor(r()*4)])
 box(a+1,h+.5,23*d,3,1,4,0xffedcb);box(a+1,h+1,23*d,2,.15,3,0x524669)
 box(a,3,d*34,10,6,9,0x77aa7d)
 box(a,2,d*11,2.6,3,2.6,0x41bd6b)
 for(let k=-3;k<4;k++)box(a+k*1.24,h*.6,13.95*d,.8,1.5,.22,0x19405d)
 }
 box(d*500/7.2,.07,0,.65,.05,19.5,0xffd131)
}
for(let [color,ms] of m){let q=new T.InstancedMesh(geo,new T.MeshLambertMaterial({color}),ms.length);ms.forEach((a,i)=>q.setMatrixAt(i,a));city.add(q)}
let camera=new T.OrthographicCamera(-69.75,69.75,124,-124,.01,360)
camera.position.set(0,173,0);camera.up.set(1,0,0);camera.lookAt(0,0,0)
return {city,camera}
}
