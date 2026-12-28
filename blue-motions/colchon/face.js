// Redraw the Miko face on the existing UV surface in each frame.
export function act(c,t,motion,shock,shrug,load,sleep){
 const sat=x=>Math.min(1,Math.max(0,x)),s=x=>sat(x)**2*(3-2*sat(x))
 const beat=(a,b,d=.25)=>s((t-a)/d)*(1-s((t-b)/d))
 const doubt=beat(1.37,2.14)+beat(12.48,13.74)+beat(16.04,16.95)+beat(29.03,30.71)
 const strain=beat(20.44,22.38)+beat(29.72,30.54)
 const joy=beat(10.56,12.21)+beat(14.32,15.37)+beat(16.96,17.63)+beat(24.03,26.1)+beat(31.48,35.6)
 const surprise=sat(shock+beat(27.81,28.41))
 const deflate=beat(28.37,29.81)+beat(19.75,20.11)
 const blink=Math.max(sleep,...[1.27,2.46,10.67,12.52,14.01,15.81,18.22,20.27,22.46,23.65,25.99,28.76,30.94,33.68,35.2].map(a=>s(1-Math.abs(t-a)/.115)))
 const gaze=beat(2.19,2.82)*.7-.38*beat(10.72,11.24)+.62*beat(12.53,13.45)-.52*beat(24,27.91)+.41*beat(30.18,30.8)
 const n=Math.round(t*24),vol=i=>motion[n+i]?.[2]||0
 const open=sat((.22*vol(-1)+.58*vol(0)+.2*vol(1)-.09)*.88)*(1-sleep)
 const smile=.38+.56*joy-.59*strain-.93*deflate-.26*surprise+.5*sleep
 const ink='#19172c'
 c.clearRect(0,0,512,512);c.lineCap='round';c.lineJoin='round'
 function ellipse(x,y,w,h,col){c.fillStyle=col;c.beginPath();c.ellipse(x,y,w,h,0,0,Math.PI*2);c.fill()}
 function curve(x,y,X,Y,u,v,w){c.strokeStyle=ink;c.lineWidth=w;c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(X,Y,u,v);c.stroke()}
 for(const d of [-1,1]){
  let x=256+d*84, y=220+load*10+deflate*6
  ellipse(x+42*d,278,32,13,'rgba(255,100,108,'+(.10+.18*joy+.1*shrug)+')')
  let h=(38+12*surprise-8*strain-5*joy-9*deflate)*(1-blink)
  if(h>9){
   ellipse(x+gaze*15,y,25+4*surprise,h,ink)
   ellipse(x-7+gaze*15,y-h*.4,7,h*.215,'white')
   ellipse(x+7+gaze*15,y+h*.41,3.9,h*.092,'#859ec2')
  }else curve(x-28,y,x,y+18*sleep-9*(1-sleep),x+28,y,12)
  let b=148-19*surprise+9*strain-9*joy-22*d*doubt*(d>0?1:.16)+19*sleep
  let z=13*strain-10*deflate-7*surprise-6*doubt
  curve(x-d*34,b+z,x,b-15-10*surprise,x+d*34,b-z,14)
 }
 let w=39+13*joy+8*open-16*surprise,y=327,depth=26*smile
 if(open<.095)curve(256-w,y,256,y+depth,256+w,y-9*joy,11)
 else{
  c.save();c.beginPath();c.moveTo(256-w,y)
  c.quadraticCurveTo(256,y+depth-43*open,256+w,y-7*joy)
  c.quadraticCurveTo(256,y+depth+96*open,256-w,y)
  c.fillStyle='#58162c';c.fill();c.strokeStyle=ink;c.lineWidth=9;c.stroke();c.clip()
  ellipse(261,y+depth*.5+49*open,30,16,'#fa6674')
  if(joy>.16||strain>.2)c.fillStyle='#fff',c.fillRect(193,y+depth*.5-28,126,25)
  c.restore()
 }
}
