import * as T from 'three'
const V=(...a)=>new T.Vector3(...a),pi=Math.PI
const navy=0x11162d, blue=0x0a54c6, leather=0x183880, wrap=0xe4f3ff,aqua=0x46efff,steel=0x7cafd6
const sphere=new T.SphereGeometry(1,12,8),block=new T.BoxGeometry(), materials={}
function mesh(p,g,c,x,y,z,u,v,w){
 const m=new T.Mesh(g,materials[c]??=new T.MeshToonMaterial({color:c}))
 p.add(m);m.position.set(x,y,z);m.scale.set(u,v,w);return m
}
function shade(p,c,x,y,z,u,v,w){return mesh(p,sphere,c,x,y,z,u,v,w)}
function pivot(p,x,y,z){const o=new T.Group();o.position.set(x,y,z);p.add(o);return o}
export function glove(group,d){
 const base=pivot(group,0,0,0)
 function band(a,b,L,y,c){mesh(base,new T.CylinderGeometry(a,b,L,16),c,0,y,0,1,1,.96)}
 band(.043,.051,.108,-.049,navy);band(.045,.049,.054,-.053,leather);band(.05,.051,.01,-.079,aqua)
 band(.046,.045,.012,-.027,aqua);band(.044,.046,.016,-.013,navy)
 const hand=pivot(base,0,-.004,0)
 shade(hand,navy,0,.047,0,.055,.071,.039)
 shade(hand,leather,0,.048,.007,.054,.066,.036)
 shade(hand,blue,0,.061,.021,.055,.048,.026)
 for(let k of [-1,1]){
  let stripe=mesh(hand,block,aqua,k*.012,.059,.046,.009,.033,.003)
  stripe.rotation.z=-k*.79
 }
 const fingers=[]
 for(let i=0;i<4;i++){
  const x=(1.5-i)*d*.0248,L=[.034,.037,.034,.029][i]
  const a=pivot(hand,x,.087-.0021*(i-1)**2,.01)
  shade(a,navy,0,.002,0,.0157,.023,.021)
  shade(a,blue,0,.006,.004,.0147,.022,.019)
  shade(a,wrap,0,L*.61,0,.013,.022,.0148)
  const b=pivot(a,0,L,0)
  shade(b,steel,0,0,0,.0125,.013,.0142)
  shade(b,wrap,0,.012,0,.0127,.019,.013)
  const c=pivot(b,0,L*.635,0)
  shade(c,navy,0,.008,0,.0124,.018,.013)
  fingers.push({a,b,c})
 }
 const thumb=pivot(hand,d*.039,.027,-.009)
 shade(thumb,leather,0,.019,0,.02,.037,.023)
 const ph=pivot(thumb,0,.041,0)
 shade(ph,wrap,0,.014,0,.017,.028,.017)
 shade(ph,navy,0,.032,0,.016,.014,.016)
 return {base,hand,update(el,wrist,curl,twist=0){
  const y=wrist.clone().sub(el).normalize()
  let z=V(d,.07,-.12*d)
  z.addScaledVector(y,-z.dot(y))
  if(z.length()<.16)z=V(0,0,-1).addScaledVector(y,y.z)
  z.normalize().applyAxisAngle(y,twist*d)
  let x=y.clone().cross(z).normalize()
  base.position.copy(wrist)
  base.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z))
  hand.rotation.x=-.116*(1-curl)
  for(let [i,{a,b,c}] of fingers.entries()){
   a.rotation.set(-.052-.036*i-curl*(1.16-.026*i),0,(i-1.5)*d*.038*(1-curl))
   b.rotation.x=-.158-.04*i-1.36*curl
   c.rotation.x=-.09-.07*i-.925*curl
  }
  thumb.rotation.set(-.52-.47*curl,0,d*(-.47+.91*curl))
  ph.rotation.set(-.31+.59*curl,.26*d,-d*(-.22-1.09*curl))
  base.updateMatrixWorld(true)
 }}
}
