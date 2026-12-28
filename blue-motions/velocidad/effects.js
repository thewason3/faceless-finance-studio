export function effects(c,t,tag,vel,burst,mode,p){
const S=Math.sin,C=Math.cos
c.save()
let grad=c.createLinearGradient(0,0,0,1280)
for(let [x,s] of [[0,'#21195877'],[.29,'#ffbb4200'],[.66,'#47216900'],[1,'#0b0d34e5']])grad.addColorStop(x,s)
c.fillStyle=grad;c.fillRect(0,0,720,1280)
function line(x,b,X,Y,color,n){c.strokeStyle=color;c.lineWidth=n;c.beginPath();c.moveTo(x,b);c.lineTo(X,Y);c.stroke()}
if(vel){
 c.globalAlpha=.63*vel
 for(let i=0;i<90;i++){
 let x=850-((t*(1100+i*17)+i*473.21)%1120),y=i*719%1280
 if(y>300&&y<935&&x>-60&&x<645)continue
 line(x,y,x+28+i%13*12,y-2,i%2?'#fff9ce':'#54ffff',1+i%4)}
 c.globalAlpha=1
}
if(mode=='water'||mode=='brake'){
 for(let i=0;i<93;i++){
 let v=(t*2.55+i*.037)%1,x=325-v*(360+i*4),y=936-4*v*(1-v)*(i%17*10)
 line(x,y,x+15,y-10,mode=='water'?'#ccfcff':i%2?'#ffce49':'#ff8421',3+i%8)}
}
if(burst){c.fillStyle='rgba(255,247,190,'+burst+')';c.fillRect(0,0,720,1280)}
if(mode=='pass'||mode=='fast'){
 let a=mode=='fast'?p/3:p
 if(a>-.75&&a<9){
 c.save()
 c.globalAlpha=Math.min(1,(9-a)/6)
 for(let i=0;i<62;i++){
 let x=720*a-((i*65)%820),y=648+S(i*33)*93
 line(x,y,x-780,y+S(i*7)*18,i%2?'#01deff99':'#f0ffffaa',1+i%5)}
 c.shadowBlur=32;c.shadowColor='#00dcff';line(0,661,Math.min(720,720*a),644,'#aaffff',13);c.restore()
 }}
if(mode=='distance')title('CÁMARA LENTA',274,37,'white')
function title(msg,y,n,col='#ffdc3e'){
 c.font='1000 '+n+'px sans-serif';c.textAlign='center';c.lineJoin='round';c.lineWidth=16;c.strokeStyle='#14102d';c.fillStyle=col;c.strokeText(msg,360,y,620);c.fillText(msg,360,y,620)}
if(mode=='brain'||mode=='meter'||mode=='distance'){
 let q=mode=='brain'?(t-3.83)/2*.16:p
 c.fillStyle='#10153b';c.beginPath();c.roundRect(100,190,520,33,16);c.fill();c.fillStyle=mode=='brain'?'#ff4047':'#25fff1';c.fillRect(110,199,500*q,15)
 title(mode=='brain'?'CEREBRO   '+Math.round(q*100)+' %':mode=='meter'?Math.round(p*139)+" m · "+p.toFixed(2)+" s":Math.round(p*35)+' m',165,69)
}
if(tag)title(tag,182,tag.length>10?62:89,tag.includes('$')?'#6dffb2':'#ffe349')
c.restore()
}
