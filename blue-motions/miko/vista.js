import * as T from 'three';
import {loadMikoReal} from './references/MikoReal.js';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(720,1080);
const scene=new T.Scene(),cam=new T.PerspectiveCamera(25,2/3,.01,50);
const old=await loadMikoReal('./assets/miko_real.glb',null,1),blue=await loadMikoReal('./Blue_Miko.glb',null,1)
for(const m of [old,blue]){m.group.children[1].visible=false;scene.add(m.group)}
const ctx=document.createElement('canvas');ctx.width=720;ctx.height=1080;
const c=ctx.getContext('2d'),g=c.createRadialGradient(312,532,25,340,430,740)
g.addColorStop(0,'#edf9ff');g.addColorStop(1,'#8bb0de');c.fillStyle=g;c.fillRect(0,0,720,1080);
const tex=new T.CanvasTexture(ctx);tex.colorSpace=T.SRGBColorSpace;scene.background=tex;
scene.add(new T.HemisphereLight(0xfffbff,0xc8ccf6,1.65));
let l=new T.DirectionalLight(0xfff5e2,1.92);l.position.set(-3,6,3);scene.add(l)
window.shot=(v,t=0,a=0,clip='Idle',close=false)=>{
 const m=v?blue:old;old.group.visible=!v;blue.group.visible=!!v;
 m.setClipTime(clip,t);m.setExpression({mood:'smirk',blink:0});
 let d=close?2.29:5.04,y=close?1.48:1.0;
 cam.position.set(Math.sin(a)*d,y+.12,Math.cos(a)*d);cam.lookAt(0,y,0);
 renderer.render(scene,cam);return renderer.domElement.toDataURL('image/jpeg',.985)
}
