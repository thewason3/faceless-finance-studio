import {rostro} from '../../estudio_v3/rostro.js'
// Redraw the Miko face on the existing UV surface in each frame.
export function act(c,t,motion,shock,shrug,load,sleep){
 const sat=x=>Math.min(1,Math.max(0,x)),s=x=>sat(x)**2*(3-2*sat(x))
 const beat=(a,b,d=.25)=>s((t-a)/d)*(1-s((t-b)/d))
 const doubt=beat(2.7,5.2)+beat(20.3,21.6)+beat(32.55,33.34)+beat(40.55,42.62)
 const strain=beat(.02,2.24)+beat(5.76,9.3)+beat(24.2,29.41)+beat(44.69,46.34)
 const joy=beat(23.34,24)+beat(29.7,32.33)+beat(35.59,36.75)+beat(38.93,40.27)
 const surprise=sat(shock)
 const deflate=beat(19.39,20.52)+beat(22.25,23.63)+beat(46.85,50.6)
 const blink=Math.max(...[1.83,3.45,5.12,10.43,15.87,18.32,19.76,21.51,23.44,26.3,30.45,32.66,34.65,37.6,39.65,41.21,44,46.49,48.53].map(a=>s(1-Math.abs(t-a)/.11)))
 const gaze=.52*beat(.2,17.92)+.7*beat(19.5,23.71)+.57*beat(32.1,44.78)-.6*beat(46.7,50.6)
 const open=.13+.21*(.5+.5*Math.sin(t*10.1))*strain+.14*joy+.52*surprise+.21*doubt
 rostro(c,{doubt,strain,joy,surprise,deflate,blink,gaze,open,shrug,load,sleep})
}
