from estudio_v3 import motor as studio
from estudio_v3.escenarios import *
from camara import *
import sys,cv2
V=500/3.6
def beat(a,b,c,d,t):return E(a,b,t)-E(c,d,t)
def hero(x=0,z=0,a=pi/2):
 h=max(-.016,.098-min(bones[studio.N,3:,1]))
 return blue(x,z,a,h)
def race(n):
 t=n/30
 style='bahia' if t<18.3 else 'casa' if t<23.84 else 'mar' if t<29.82 else 'pista'
 start(n,style,1. if t<5.95 or 8.92<t<13.4 or 23.84<t<27.6 or 44.93<t<45.48 else 0.)
 if t<18.3:
  d=V*t if t<13.4 else V*13.4+35*(t-13.4)/4.9
  if t<5.9:
   # Rampa desde movimiento de cámara lenta hasta el segundo cronometrado.
   if t<5.29:d=V*5.9-11.6*(5.9-t)-127.29*.305
   else:d=V*5.9-11.6*(5.9-t)-127.29*(.305-(t-5.29)**2/1.22)
  if 9.12<=t<13.4:d=V*9.12+11.6*(t-9.12)
  if t>=13.4:d=V*9.12+11.6*4.28+35*(t-13.4)/4.9
  if t<10.65:inicio(t)
  else:freno(t)
  city(d,5.81<t<9.5)
  hero()
  trails(t,.58 if t>=13.4 else 1)
  if t>=13.4:
   dist=.62+35*(18.3-t)/4.9
   wall(dist,t)
   if dist<9:kitchen(dist,t)
   for j in range(8):
    a=dist-j*5
    q(a,.027,-1.06,.088,.025,.91,gold)
    q(a-2.52,.018,-1.48,4.98,.031,.047,gold)
 elif t<23.84:
  casa(t);kitchen(-2.68,t);wall(-2.68,t)
  p=E(18.3,18.98,t)
  hand=hero(-.67-2.54*(1-p)**2,0,.97-.54*E(19.11,19.98,t))
  actor(t,.766,0,-.46,False,shock=beat(18.3,18.72,21.47,22.6,t),look=-.22)
  if t>=22.55:
   k=E(22.55,22.96,t)
   note(M(-.39+.76*E(22.95,23.68,t),.91+.266*k,.54,s=max(.001,k),a=.09*sin(t*9)))
 elif t<29.82:
  costa(t);d=V*(t-23.84)
  if t<26.32:
   city(d)
   if t>24.79:car((25.7-t)*10)
  else:
   coastal(d)
   if t<27.63:splash(t)
   else:
    q(0,-.07,-1,144,.138,14,'44576a')
    for j in range(-8,9):
     X=j*5-d%5
     q(X,.007,-1.1,2.52,.013,.148,white)
     q(X,.03,-7,.16,.07,.16,ice)
    jet((28.67-t)*5.61,.31+5.61*E(27.87,30.04,t))
  hero();trails(t)
 elif t<42.23:
  reto(t);stadium(t)
  hero(-.7,0,.12+.72*E(31.54,32.67,t))
  actor(t,.746+.1*E(36.8,38.61,t),.14*E(36.86,38.72,t),-.38,step=beat(36.69,37.25,38.54,38.96,t),bet=beat(32.93,33.38,34.47,35.14,t),wink=beat(40.88,41.15,41.41,41.56,t),look=-.23,point=beat(40.71,41.33,42.12,42.39,t))
 elif t<44.93:
  stadium(t,100,0)
  k=E(42.23,44.84,t)
  cam((6-5.26*k,4.9-4.27*k,3.7-1.62*k),(0,.06,0),1.82)
 elif t<45.48:
  d=(t-44.93)*V
  stadium(t,d,100-d);hero();trails(t)
  if d<4:actor(t,-d,-1.83,1.53,step=1)
  cam((.76,1.06,3.52),(.04,.876,0),1.83)
 elif t<45.894:
  d=(t-1370/30)*V
  stadium(t,100,0)
  if abs(d)<12:hero(d);q(d-4,.93,0,8,.089,.063,ice);trails(t)
  cam((.8,.88,5.3),(0,1.39,0),1.6)
 elif t<47.98:
  speed=E(45.894,46.64,t)
  stadium(t,135+speed*3)
  hero(0,0,pi/2-1.92*E(46.43,47.43,t))
  if t<46.45:trails(t)
  for i in range(2):q(-2,.008,i*.244-.123,4,.012,.064,ink)
  for i in range(19):
   u=(t*1.94+i*.633)%1;k=(1-speed)*.23*(1-u)
   if k>.01:ball(-u*3,.14+.65*u,sin(i)*u,k*2,k,k,cream)
  cam((1.21-1.33*speed,.61+.69*speed,3.6-speed*1.46),(0,.87+.39*speed,0),1.96)
 else:
  stadium(t,100,0)
  k=E(48.52,49.64,t)
  actor(t,-.112*(1-E(47.99,48.87,t)),0,.21,step=1-E(48.05,48.88,t),bet=E(48.93,49.51,t),wink=beat(49.44,49.63,49.92,50.07,t),look=.12)
  cam((.31+.21*k,.46+.91*k,1.812+.95*sin(k*pi)+.48*k),(-.14*k,.38+.89*k,.13),1.83)
  if t>49.11:
   for i in range(39):
    k=(i*.73+t-49.11)%1
    q(0,0,0,.062,.118,.017,[gold,red,ice,leaf][i%4],g=M(1.31*sin(i*12),2.47-k*2.66,-.27+.32*sin(i*8),a=k*9+i,r=t*7+i))
 return finish()
if __name__=='__main__':
 if check:
  stamps=[0,1.6,3.9,7.17,10.45,12.14,14.33,17.76,18.53,19.75,20.89,22.04,23.26,25.62,26.88,28.31,29.23,30.36,32.84,33.6,35.45,36.74,38.17,39.64,41.45,43.71,45.31,45.66,46.3,47.12,48.51,49.74]
  for j,t0 in enumerate(stamps):cv2.imwrite('cache/shot%02d.jpg'%j,race(round(t0*30))[:,:,::-1])
 else:
  for j in range(int(sys.argv[1]),int(sys.argv[2])):
   sys.stdout.buffer.write(race(j).tobytes())
   if j%50==0:print(j,file=sys.stderr,flush=True)
