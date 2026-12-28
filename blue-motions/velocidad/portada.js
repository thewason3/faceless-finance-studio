export function poster(c){
 c.save()
 let g=c.createLinearGradient(0,0,0,1280)
 g.addColorStop(0,'#081553ba');g.addColorStop(.37,'#0341b800');g.addColorStop(.66,'#0341b800');g.addColorStop(1,'#100d4bfa');c.fillStyle=g;c.fillRect(0,0,720,1280)
 c.translate(360,267);c.rotate(-.079);c.transform(1,0,-.09,1,0,0)
 c.strokeStyle='#110b30';c.lineWidth=22;c.lineJoin='round';c.textAlign='center'
 for(let [s,n,h,y] of [['500',213,'#ffda12',9],['KM/H',84,'white',96],['¿QUIÉN GANA?',79,'#ffe946',859]]){
 c.font='1000 '+n+'px sans-serif';c.fillStyle=h;c.strokeText(s,0,y,655);c.fillText(s,0,y,655)}
 c.restore()
}
