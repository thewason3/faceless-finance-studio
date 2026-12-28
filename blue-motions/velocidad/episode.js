import * as T from 'three'
import {loadMikoReal} from './references/MikoReal.js'
import {glove} from './gloves.js'
const W=+new URLSearchParams(location.search).get('w')||720,H=W*16/9,pi=Math.PI,S=Math.sin,C=Math.cos,lim=x=>Math.max(0,Math.min(1,x)),E=x=>(x=lim(x),x*x*(3-2*x)),V=(...a)=>new T.Vector3(...a)
let seed=54,R=()=>((seed=seed*16807%2147483647)/2147483647)
let scene=new T.Scene(),camera=new T.PerspectiveCamera(39,9/16,.035,140),ren=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
ren.setSize(W,H)
function canvas(w,h){let q=document.createElement('canvas');q.width=w;q.height=h;return q}
let output=canvas(W,H),c=output.getContext('2d'),sky=canvas(16,512),k=sky.getContext('2d'),g=k.createLinearGradient(0,0,0,512)
for(let [a,b] of [[0,'#1f61ca'],[.49,'#43cbff'],[.76,'#fff3cf'],[1,'#e99897']])g.addColorStop(a,b)
k.fillStyle=g;k.fillRect(0,0,16,512)
function tex(q){let t=new T.CanvasTexture(q);t.colorSpace=T.SRGBColorSpace;return t}
scene.background=tex(sky);scene.fog=new T.FogExp2(0xffe5ce,.031)
let sun=new T.DirectionalLight(0xffead1,2.07);sun.position.set(-4,7,3);scene.add(sun,new T.HemisphereLight(0xfffaff,0xffcee3,1.47))
const box=new T.BoxGeometry(),ball=new T.SphereGeometry(.5,16,12),rod=new T.CylinderGeometry(.5,.5,1,16),mat={},ink=0x1c1d3e,w=0xfff8de,y=0xffbe21,r=0xee3648,blue=0x1259be,teal=0x11dabb
function put(p,o,x=0,b=0,z=0){p.add(o);o.position.set(x,b,z);return o}
function group(p,...a){return put(p,new T.Group(),...a)}
function mesh(p,geo,col,x,b,z,X,Y,Z){let m=put(p,new T.Mesh(geo,col.isMaterial?col:mat[col]??=new T.MeshLambertMaterial({color:col})),x,b,z);m.scale.set(X,Y,Z);return m}
let B=(p,...a)=>mesh(p,box,...a),O=(p,...a)=>mesh(p,ball,...a),D=(p,...a)=>mesh(p,rod,...a)
function shadow(p,x,z,l,d){let m=mesh(p,new T.CircleGeometry(.5,32),new T.MeshBasicMaterial({color:0x111033,opacity:.34,transparent:true,depthWrite:false}),x,.012,z,l,d,1);m.rotation.x=-pi/2;return m}
function sign(p,text,col,bg,x,h,z,a,b){let q=canvas(640,256),ctx=q.getContext('2d');ctx.fillStyle=bg;ctx.fillRect(0,0,640,256);ctx.fillStyle=col;ctx.textAlign='center';ctx.font='900 175px sans-serif';ctx.fillText(text,320,190,590);return mesh(p,new T.PlaneGeometry(),new T.MeshBasicMaterial({map:tex(q)}),x,h,z,a,b,1)}
let m=await loadMikoReal('assets/blue.glb',null,1),hero=m.group,bones={},hands=[glove(hero,-1),glove(hero,1)]
hero.children[1].visible=false;scene.add(hero);m.model.traverse(o=>{if(o.isBone)bones[o.name]=o})
let sh=shadow(scene,0,0,1.46,.55)
const pos=o=>o.getWorldPosition(V())
function pose(t,x,clip,mood,a=1.57,rate=1,h=0,z=0){
 hero.visible=sh.visible=true;hero.position.set(x,h,z);hero.rotation.set(0,a,0)
 m.setClipTime(clip,t*rate);hero.updateMatrixWorld(true)
 for(let [i,s] of ['r','l'].entries()){
 let loc=b=>hero.worldToLocal(pos(bones[b+'_'+s]))
 hands[i].update(loc('lowerarm'),loc('hand'),mood=='surprised'?.24:.88,.15)}
 m.setExpression({mood,blink:E(1-Math.abs(t%2.17-.99)/.078),sweatDrop:mood=='surprised'?1:0,lookX:.2*S(4*t),lookY:.12*C(4*t),spark:mood=='grit'&&t<2})
 sh.position.set(x+.09,.017,z-.04);sh.material.opacity=.42/(1+h*2)
}
let city=group(scene),skyline=group(scene),road=group(scene),sea=group(scene),wall=group(scene),home=group(scene),track=group(scene),car=group(scene),jet=group(scene),blocks=group(city)
for(let i=-10;i<=10;i++){
 let x=i*5,h=3+R()*9
 B(skyline,0x778ac1,x,h/2,-25,4.9,h,5)
 for(let j=0;j<3;j++)O(skyline,w,x+R()*4,8+R()*3,-31,11,2,6)
}
B(road,0x414369,0,-.09,0,120,.18,16)
for(let z of [-2.4,2.4])B(road,w,0,0,z,120,.01,.08)
for(let i=-8;i<=8;i++){
 let x=i*5,h=4+R()*10,cl=[0xf37e65,0x5284ce,0x26b3bb,0xffbd62,0x9964b9][(i+10)%5]
 B(blocks,cl,x,h/2,-9,4.95,h,5);B(blocks,ink,x,h,-9,5,.28,5.3)
 for(let j=1;j<h-1;j+=1.6)for(let l of [-1.4,0,1.4]){
 B(blocks,0x233e66,x+l,j,-6.47,1.08,1.19,.13);B(blocks,R()<.4?0xffdb89:0x78d6f7,x+l,j+.09,-6.39,.93,.86,.06)}
 B(blocks,w,x,2.37,-6.1,5,.17,1.3)
 B(blocks,cl,x,2.18,-5.46,4.97,.28,.12)
 B(blocks,w,x,.11,-4.9,4.96,.22,3)
 D(blocks,0x623951,x,.92,-4,.22,1.65,.22)
 O(blocks,0x159677,x,2,-4,1.85,2.28,1.86);O(blocks,0x77cb57,x+.25,2.5,-3.91,1.48,1.3,1.4)
 B(blocks,ink,x+2,1.9,-3.6,.09,3.8,.09);B(blocks,y,x+2,3.8,-3.6,.53,.27,.37)
 B(blocks,y,x,.01,-1,2.54,.01,.095)
 shadow(blocks,x,-3.64,3,1.1)
}
for(let i=-5;i<=5;i++)for(let j=0;j<12;j++)B(wall,(i+j)%3?0xd44531:0xf56839,i*.71+(j%2)*.355,j*.32+.16,0,.7,.311,.32)
wall.rotation.y=-pi/2
B(sea,0x00abce,0,-.052,0,150,.1,115)
let waves=group(sea)
for(let j=0;j<460;j++)B(waves,j%4?0x6ef7ff:w,R()*48-24,.003,R()*27-21,.19+R()*1.4,.008,.022+R()*.086)
function elder(p,lady=false){
 let q=group(p),skin=0xf5a373,hair=0xe6e3ee,suit=lady?0xc23e64:0x11877d,body=group(q,0,.68,0),head=group(body,0,.65,.04),legs=[],arms=[]
 shadow(q,.06,0,1,.54)
 O(body,suit,0,.21,0,.6,.72,.45)
 O(body,lady?w:ink,0,.05,0,.54,.29,.42)
 B(body,w,0,.3,.204,.14,.37,.055)
 for(let i=0;i<3;i++)O(body,ink,0,.2+i*.084,.241,.033,.033,.033)
 for(let d of [-1,1]){
 let a=group(body,.25*d,.42,0);arms.push(a);O(a,suit,0,-.145,0,.19,.37,.2);D(a,w,0,-.29,0,.156,.065,.159)
 O(a,skin,0,-.34,.065,.15,.16,.24)
 let f=group(q,.128*d,.7,0);legs.push(f);D(f,ink,0,-.29,0,.19,.6,.21);O(f,0x422442,0,-.595,.056,.22,.2,.358)
 O(head,skin,.277*d,0,0,.115,.16,.11)
 O(head,hair,.235*d,.114,-.06,.174,.32,.37)
 O(head,ink,.104*d,.041,.251,.174,.173,.047);O(head,0xf9fcff,.104*d,.041,.266,.146,.145,.04);O(head,ink,.104*d,.041,.29,.055,.081,.022);O(head,w,.104*d-.009,.054,.302,.014,.018,.01)
 O(head,hair,.105*d,.14,.237,.17,.051,.055).rotation.z=.19*d
 if(!lady)O(head,w,.073*d,-.086,.28,.193,.083,.087).rotation.z=-.23*d
 }
 O(head,skin,0,0,0,.565,.565,.524)
 O(head,hair,0,.131,-.106,.61,.4,.463)
 O(head,skin,0,-.025,.283,.103,.099,.11)
 O(head,ink,0,-.125,.237,.138,.079,.034)
 if(lady){O(head,hair,0,.335,-.11,.31,.31,.29);O(body,w,0,.132,.19,.37,.444,.072)}
 else {O(head,hair,0,-.218,0,.447,.183,.352);O(head,skin,0,.15,.025,.52,.37,.438)}
 return {q,body,head,legs,arms}
}
let granny=elder(home,true),old=elder(track),stick=group(track)
D(stick,0x522440,0,.435,0,.047,.87,.047);O(stick,y,0,.85,0,.068,.072,.19);D(stick,ink,0,.04,0,.062,.078,.062)
B(home,0xffb461,0,1.9,-2.4,12,4,.2)
for(let i=-5;i<=5;i++)for(let j=-2;j<=4;j++)B(home,(i+j)%2?w:0x61c2c4,i,-.06,j,1,.115,1)
for(let i=-3;i<=3;i++){
 B(home,0x13767c,i,.45,-1.72,.98,.9,.84);B(home,w,i,.94,-1.72,1,.097,1)
 B(home,y,i,.65,-1.28,.31,.05,.05)
 B(home,0xe47041,i,2.36,-2,.98,.96,.5);B(home,w,i,2.1,-1.73,.22,.034,.043)}
B(home,0x67c9ff,0,1.43,-2.26,3,.87,.06)
for(let i=-2;i<=2;i++)B(home,w,i*.7,1.44,-2.18,.036,.92,.08)
granny.q.position.set(.54,0,-.47);granny.q.rotation.y=-.55;granny.arms[0].rotation.x=-1.22
B(home,0x8f4633,.79,.77,.061,1.47,.13,.68);for(let i of [.2,1.35])D(home,ink,i,.39,.06,.088,.78,.088)
D(home,w,.44,.849,.09,.55,.035,.52);O(home,w,.44,.882,.09,.38,.054,.32);O(home,y,.44,.914,.09,.16,.08,.16)
D(home,r,.99,.99,.04,.18,.28,.18);D(home,ink,.99,1.135,.04,.16,.01,.16)
let crumbs=Array.from({length:44},(_,i)=>B(home,i%2?r:0xf09352,0,0,0,.05+R()*.21,.09+R()*.09,.16))
let money=sign(scene,'$100','#075652','#9effa5',0,0,0,.47,.22)
B(car,r,0,.57,0,4.44,.59,1.89);B(car,ink,0,.3,0,4.49,.12,1.94);O(car,ink,-.32,.8,0,2.96,1.25,1.77);O(car,0x4789b2,-.3,.87,0,2.67,1.05,1.8);B(car,r,-.38,1.405,0,1.33,.055,1.12);shadow(car,0,0,5.3,2.51)
for(let d of [-1,1]){
 B(car,w,2.16,.73,.65*d,.19,.14,.47)
 for(let x of [-1.39,1.39]){
 let wheel=group(car,x,.43,d*.95)
 for(let [a,col,z] of [[.9,ink,0],[.63,w,.14],[.49,ink,.16],[.2,y,.19]])D(wheel,col,0,0,d*z,a,.21,a).rotation.x=pi/2
 }}
O(jet,w,0,0,0,15,1.78,1.74);O(jet,ink,5.72,.32,0,2.1,.73,1.05)
B(jet,blue,-6,1,0,1.44,3.37,.19).rotation.z=.42
for(let i=-5;i<5;i++)O(jet,blue,i,.18,.85*Math.sqrt(1-i*i/57),.34,.36,.095)
for(let d of [-1,1]){
 B(jet,0x96ccfe,-1,-.28,d*2.61,2,.13,5.5).rotation.y=-d*.37
 D(jet,blue,.42,-.79,d*2,1.09,2,1.09).rotation.z=pi/2
 D(jet,ink,1.44,-.79,d*2,.9,.05,.9).rotation.z=pi/2}
B(track,0x52b866,0,-.12,0,130,.21,30);B(track,0xce5040,0,-.065,0,120,.13,5.9)
for(let i=-2;i<=2;i++)B(track,w,0,.005,i*1.42+.66,120,.01,.052)
for(let j=0;j<7;j++){
 B(track,ink,0,.27*j,-5-j*.62,80,.55,.73)
 for(let i=-22;i<=22;i++){let x=i*.87+.35*(j%2),h=.43+j*.27+.11*S(i*6+j*18),z=-5-j*.62;O(track,[0x953f34,0xf99467,0xffcd8e][Math.floor(R()*3)],x,h+.25,z,.256,.28,.26);O(track,ink,x,h+.333,z,.28,.17,.29);O(track,[y,r,w,blue,teal][Math.floor(R()*5)],x,h,z,.46,.46,.4)}}
for(let i=-7;i<8;i++){D(track,ink,i*3,2.08,-9.6,.066,4.16,.066);B(track,i%2?r:y,i*3+.42,3.86,-9.6,.88,.53,.045)}
let strip=group(road);strip.visible=false;for(let i=-7;i<8;i++){B(strip,w,i*2,.012,-1.47,1.25,.02,.31);B(strip,y,i*2,.018,1.72,1.25,.02,.12)}
let goal=group(track)
function batch(target){
 let set=new Map()
 for(let o of [...target.children])if(o.isMesh&&!o.material.transparent&&o.geometry===ball){
 let id=o.material.uuid;if(!set.has(id))set.set(id,[])
 set.get(id).push(o)}
 for(let list of set.values()){
 let pack=new T.InstancedMesh(ball,list[0].material,list.length);target.add(pack)
 list.forEach((o,i)=>{o.updateMatrix();pack.setMatrixAt(i,o.matrix);target.remove(o)})}
}
batch(track)
B(goal,w,0,.013,0,.27,.013,5.9)
for(let i=0;i<29;i++)B(goal,ink,i%2?.065:-.065,.023,i*.2-2.8,.13,.009,.195)
for(let z of [-2.9,2.9])B(goal,y,0,1.57,z,.12,3.14,.12)
B(goal,ink,0,3.16,0,.17,.51,6)
sign(goal,'META','#ffe435','#161933',-.091,3.15,0,1.88,.49).rotation.y=-pi/2

function cam(x,b,z,X,H,Z=0){camera.position.set(x,b,z);camera.lookAt(X,H,Z)}
import {aerial} from './aerea.js'
let map=aerial(scene);map.city.visible=false
function overhead(t){
 let x=(t-236/30)*500/3.6
 map.city.visible=true;scene.fog=null
 for(let a of [city,road,sea,wall,home,track,car,jet,skyline,money])a.visible=false
 pose(t,x,'Run','grit',pi/2,1.46)
 ren.render(scene,map.camera);c.setTransform(W/720,0,0,W/720,0,0);c.drawImage(ren.domElement,0,0,720,1280)
 let v=640-x*1280/248
 c.save()
 for(let i=0;i<19;i++){
 let l=360+S(i*13)*i*.64
 let a=c.createLinearGradient(l,v,l,v+198);a.addColorStop(0,'#9ffeff');a.addColorStop(1,'#007aff00')
 c.fillStyle=a;c.fillRect(l,v,3,109+i*5)}
 c.shadowColor='#26eaff';c.shadowBlur=30;c.fillStyle='#ffffff';c.beginPath();c.arc(360,v,9,0,2*pi);c.fill();c.restore()
 fx(t,'',0,0,'meter',lim((t-221/30)))
 return output.toDataURL('image/jpeg',.95)
}
function draw(t){
 if(t>=7.18&&t<8.94)return overhead(t);map.city.visible=false;scene.fog??=new T.FogExp2(0xffe5ce,.031)
 let e=(a,b)=>E((t-a)/(b-a)),u=(a,b)=>lim((t-a)/(b-a)),tag='',vel=0,burst=0,mode='',p=0
 for(let a of [city,road,sea,wall,home,track,car,jet,hero,sh])a.visible=false
 strip.visible=false;money.visible=false;skyline.visible=true;camera.fov=39
 function street(speed){city.visible=road.visible=true;blocks.position.x=-(t*speed%12)}
 function run(x=0,a='grit',f=1.37){pose(t,x,'Run',a,pi/2,f);vel=1}
 const speed=500/3.6
 function pass(h,depth,time=t){
 let dt=time-h,x=dt*speed
 if(Math.abs(x)<depth*.31)run(x)
 cam(0,depth*.124,depth,0,1)
 mode='pass';p=x/(depth*.398)+.5;vel=0
 }
 if(t<.233){street(7);run(0,"grit",.72);cam(1.77-.46*e(0,.233),1.24,.89,.22,1.37);tag="500 KM/H"}else if(t<.567){
 street(0);pass(.267,8);tag='500 KM/H'
 }else if(t<6){
 street(t<2.18?19:3);run(0,t<2.18?'grit':'surprised',t<2.18?1.46:.42)
 if(t<1.43){cam(2.6-1.62*e(.567,1.43),1.05,2.65,.1,1);tag='500 KM/H'}
 else if(t<2.18){cam(.78,.14,1.98,.15,.55);tag='500 KM/H'}
 else {cam(2.25-.84*e(2.18,3.86),1.46,1.04,.23,1.36);vel=.23;if(t>3.83)mode='brain'}
 }else if(t<7.18){street(20);run();cam(1.1,2.45,4.5-e(6,7.18),.21,.94);tag='500 KM/H'}
 else if(t<8.94){
 street(speed);run();cam(.74,1.27,4,.06,1);mode='meter';p=u(7.37,8.37);vel=1
 }else if(t<9.37){street(0);pass(9.13333,13)}
 else if(t<11.56){street(12);run();wall.visible=true;wall.position.x=8-6.2*e(9.24,11.56);cam(-3.2,1.79,1.28,1.55,1.17)}
 else if(t<13.37){street(.7);run(0,'surprised',.13);cam(1.57,1.45,.74,.18,1.4);tag='0,25 s';vel=.18}
 else if(t<18.3){street(0);blocks.position.x=17.5-35*u(13.37,18.3);wall.visible=true;wall.position.x=35.38-35*u(13.37,18.3);run(0,'surprised',.65);cam(.3,1.34,5.4-2.52*e(16.9,18.3),.34,1);mode='distance';p=u(13.37,18.3)}
 else later()
 function later(){
 money.visible=false
 if(t<23.83){
  home.visible=true;skyline.visible=false
  let s=t-18.3,d=e(18.3,18.89)
  burst=1-e(18.3,18.58)
  pose(s,-2+1.5*d,'React_Shock','surprised',.89,1,.34*S(pi*d))
  for(let [i,b] of crumbs.entries()){
   let h=Math.max(.13,1.42+(.5+S(i*71))*s*2-3*s*s)
   b.position.set(-2.6+(1.68+S(i)*1.42)*d,h,C(i*9)*.77);b.rotation.set(i+d*6,d*7,i)}
  granny.head.rotation.z=-.36*e(19,20)+.064*S(8*s)
  granny.arms[1].rotation.x=-.89*e(19.7,21)
  if(t<19.76)cam(.4,1.41,4.57-e(18.3,19.7),-.56,1)
  else if(t<20.96)cam(-.2,1.69,3.7,.04,.98)
  else if(t<21.7)cam(.48,1.39,1.69,.47,1.21,-.3)
  else if(t<22.6)cam(.34,1.48,1.54,.51,.88,.12)
  else{money.visible=true;money.position.set(.08,.99+.49*(1-e(22.64,23.48)),.49);money.rotation.z=.21*S(9*t);cam(.12,1.34,2.8,.09,1.16)}
 }else if(t<25.14){
  street(0);pass(24.567,7.4,Math.max(24.567,t));if(t<24.567){mode='';pose(t,0,'Run','grit',1.57,.35);cam(1.16,.33,2.44-.77*e(23.83,24.56),.17,.97)}
 }else if(t<26.52){
  street(16);car.visible=true;car.position.set(1.9-4.38*u(25.14,26.52),0,-2.19)
  run();cam(2.3,.67,4.64,.12,.96)
 }else if(t<27.67){
  sea.visible=true;if(t>27.23){pass(27.4,11);return}waves.position.x=11-20*u(26.52,27.67);run();cam(1.94,.37,3.58,.1,.83);mode='water'
 }else if(t<29.87){
  road.visible=jet.visible=strip.visible=true;strip.position.x=-(t*11%2)
  let a=e(27.67,29.87)
  jet.scale.setScalar(.625);jet.position.set(-3.33+.77*a,2.24+3.07*a,-12);jet.rotation.z=.28*a;jet.rotation.y=-.64
  run();cam(2.37,.56,5.38+2.51*a,.15,1.42+.81*a)
 }else if(t<32.34){
  street(0);pose(t,0,'Shrug','cocky',.26)
  cam(.3,1.36,3.6-1.38*e(29.87,32.34),0,1.24)
 }else{
  track.visible=true;goal.visible=t>=42.14
  let {q,arms,head,legs,body}=old
  old.q.visible=stick.visible=t<39.08||t>=40.36&&t<42.14||t>=48.18
  let stride=t>37&&t<39.08||t>=48.18&&t<49.1,step=stride?S(8*t):0
  let x=t<48?-.12+.28*step*.18+.6*e(37,39.08):-.81+.74*e(48.18,49.09)
  if(t>=40&&t<42.14)x=0;if(t>=49.1)x=-.08;q.position.set(x,.022*Math.abs(step),0);q.rotation.y=stride?1.18:.19
  head.rotation.set(.045*S(t*4),-.25*e(49.2,49.9),.093*S(t*4));body.rotation.x=.14+.04*S(t*3)
  arms[0].rotation.x=-.7;arms[1].rotation.x=-.35-.46*step-.93*(t<36||t>49?1:0)
  legs[0].rotation.x=.31*step;legs[1].rotation.x=-.31*step
  let palm=arms[0].localToWorld(V(0,-.34,.065));stick.position.set(palm.x,0,palm.z);stick.scale.y=palm.y/.85
  if(t<35.86||t>49){money.visible=true;money.position.copy(arms[1].localToWorld(V(0,-.345,.17)));money.rotation.z=.13*S(9*t)}
  if(t<34.08){cam(.44,1.48,3.32-1.03*e(32.34,34),-.06,1.22);tag='$100'}
  else if(t<36.08){pose(t,-1.34,'Idle','cocky',1.05);cam(-.54,1.26,5.57,-.67,.96);tag='100 METROS'}
  else if(t<37.48){cam(.52,1.53,2.34,x,1.28);tag='87 AÑOS'}
  else if(t<39.08){cam(x+.36,.43,2.4,x+.16,.53)}
  else if(t<40.36){pose(t,0,'Shrug','smirk',.44);cam(.46,1.34,2.17,0,1.36)}
  else if(t<42.14){cam(.31,1.3,2.62-.71*e(40.36,42),0,1.24)}
  else if(t<43.53){cam(-6.28,2.32,1.46,0,1.63)}
  else if(t<44.84){cam(-.21,3.52-.94*e(43.53,45.28),1.44,0,0);tag='JUSTO AQUÍ'}
  else if(t<45.44){pose(t,0,'Run','grit',1.57,.4);goal.visible=false;cam(1.16,.49,2.77,.13,1.03)}else if(t<46.33){
   let dt=t-45.7,X=dt*speed
   if(Math.abs(X)<11)run(X)
   cam(.85,2.19,13,0,1.17);mode='fast';p=3*(X/5.17+.5);vel=0;tag=dt<0?'100 m':dt<.25?Math.round(dt*speed)+' m':' +35 m'
  }else if(t<48.18){
   goal.visible=false
   pose(t-46.33,0,'React_Shock','surprised',1.15);hero.rotation.z=0;hero.rotation.y=.93-.74*e(47,48)
   cam(.96,.76,3.9-1.25*e(46.33,48),.1,1.11);mode='brake';tag='¡+35 m!'
  }else if(t<49.1){cam(.39,.47,2.42,-.08,.5)}
  else{cam(.67,1.43,3.24-.44*e(49.1,50.47),.04,1.15);tag='ABUELO  +$100'}
 }
 }

 camera.updateProjectionMatrix();ren.render(scene,camera);c.setTransform(W/720,0,0,W/720,0,0);c.drawImage(ren.domElement,0,0,720,1280)
 fx(t,tag,vel,burst,mode,p)
 return output.toDataURL('image/jpeg',.95)
}
import {effects} from "./effects.js";function fx(...args){effects(c,...args)}
import {poster} from './portada.js'
window.draw=t=>{if(t!==99)return draw(t);for(let a of [city,road,sea,wall,home,car,jet,money])a.visible=false;track.visible=true;goal.visible=false;stick.visible=false;old.q.position.set(.49,0,-.44);old.q.rotation.y=-.49;old.arms[0].rotation.x=-1.31;pose(.12,-.31,'Run','grit',.78,1.57);cam(.54,1.33,3.75,0,1.43);ren.render(scene,camera);c.setTransform(W/720,0,0,W/720,0,0);c.drawImage(ren.domElement,0,0,720,1280);fx(0,'',1,0,'',0);poster(c);return output.toDataURL('image/jpeg',.96)}
