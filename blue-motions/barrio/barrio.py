from motor import *
from recuerdos.reparto import blue_joven
rng=random.Random(31)
U=rng.uniform;choice=rng.choice
white='ffefd1';ebony='233043';wood='9f562f'
def fence(g,n):
 for j in range(n):
  x=j*.264
  B(x,.63,0,.196,1.24,.077,white,g)
  B(x,1.25,0,.142,.142,.077,white,g,a=.785)
 for y in [.31,.97]:B((n-1)*.132,y,-.077,n*.264,.102,.093,'dfbf92',g)
def tree(x,z,h,autumn=False):
 g=M(x,0,z,h/6)
 def branch(x,y,z,L,a):
  B(x,y,z,.269,.29,L,'754131',g@M(),r=pi/2,a=a,shape='tube')
 B(0,1.6,0,.422,.42,3.34,'703b24',g,r=pi/2,shape='tube')
 for i in [-1,1]:
  branch(.62*i,2.91,0,2.31,-i*.72)
 for j in range(29):
  a=j*2.399;r=1.76*(1-j/31)**.49
  col=choice(['ea6424','f99830','ffc63a','d54a15'] if autumn else ['518932','74af2d','398349','77b939','97c933','418937'])
  B(r*cos(a),3.53+j*.084+U(-.28,.28),r*sin(a),U(1.37,2.45),U(1.26,2.04),U(1.55,2.15),col,g,b=j,k=5,shape='round')
def flowers(g):
 for j in range(9):
  x=U(-.68,.68);y=U(.12,.46)
  B(x,.041,0,.46,.48,.414,choice(['447929','609f22','86b52f']),g,shape='round')
  B(x,y,.044,.145,.151,.158,choice(['ff3860','fff8cf','ffb710','ff6788']),g,shape='round')
def window(g,col,balcony=False):
 B(0,0,.09,1.61,2.07,.184,white,g)
 B(0,0,.196,1.38,1.85,.076,'204055',g,k=4)
 for i in [-1,1]:
  B(.534*i,0,.243,.214,1.78,.024,'e6b179',g)
  B(.949*i,0,.112,.33,1.84,.106,col,g,k=6)
  for j in range(7):B(.949*i,-.744+j*.24,.185,.283,.074,.068,col,g,r=.24)
 B(0,0,.255,.053,1.87,.051,white,g)
 B(0,.23,.257,1.455,.056,.047,white,g)
 B(0,-1.06,.165,1.92,.135,.43,white,g)
 if balcony:
  B(0,-1.16,.473,2.53,.211,1.14,white,g)
  B(0,-.35,.994,2.45,.08,.079,ebony,g)
  for j in range(11):B(-1.16+j*.232,-.722,.99,.046,.791,.046,ebony,g)
  for i in [-1,1]:B(1.169*i,-.35,.539,.072,.079,.991,ebony,g)
 else:
  B(0,-1.008,.436,1.561,.28,.359,wood,g,k=6)
  flowers(g@M(0,-.855,.435))
def house(x,z,side,j):
 g=M(x,0,z,b=side*pi/2)
 wall,trim,roof=[('f6b23f','2e7371','b93e28'),('74c6bc','245983','29557a'),('ed8062','345971','9d3933'),('f9d792','9b4236','3a566c')][j%4]
 h=7.28 if j%3 else 4.5
 B(0,h/2,-3.1,9.58,h,6.25,wall,g)
 for i in range(int(h/.252)):
  B(0,.26+i*.252,.043,9.55,.028,.04,wall,g,r=.42)
 for i in [-1,1]:
  B(i*4.68,h/2,.095,.237,h,.29,white,g)
  window(g@M(i*2.89,2.34,0),trim)
  if h>6:window(g@M(i*2.89,5.626,0),trim,j%2==1)
 B(0,.306,.062,9.67,.612,.21,'a18a79',g,k=2)
 B(0,1.89,.182,2.15,3.48,.166,white,g)
 B(0,1.89,.29,1.831,3.21,.119,trim,g,k=6)
 B(0,2.58,.37,1.37,1.24,.06,white,g)
 B(0,2.58,.41,1.22,1.09,.07,'3c5d70',g,k=4)
 B(0,2.58,.466,.068,1.08,.065,white,g)
 B(0,1.12,.375,1.47,1.17,.066,trim,g)
 B(.713,1.66,.46,.155,.155,.168,'ffb327',g,shape='round')
 for k in range(3):B(0,.085+k*.139,1.83-.445*k,3.19,.18,.99,'c3a08d',g)
 for i in [-1,1]:
  B(i*1.43,2.06,1.28,.184,3.68,.202,white,g)
  B(i*1.43,.65,1.28,.38,.72,.388,trim,g)
  B(i*1.22,2.86,.221,.172,.42,.356,ebony,g)
  B(i*1.22,2.86,.377,.194,.276,.214,(1.1,-.87,.49),g)
 B(0,3.92,.81,3.61,.24,2.04,white,g,r=.16)
 B(0,4.09,.81,3.78,.124,2.14,roof,g,r=.16)
 if h>6:window(g@M(0,5.75,0,s=.81),trim,True)
 B(0,h,-3.11,10.4,.29,7.44,white,g)
 for l in range(26):
  B(0,h+l*.091,-3,9.6-.369*l,.104,6.17,wall,g)
 for i in [-1,1]:
  r=g@M(i*2.59,h+1.29,-3.11,a=-i*.454)
  B(0,0,0,5.93,.33,7.82,roof,r)
  B(0,-.114,3.915,5.94,.331,.12,white,r)
  for k in range(14):B(k*.427-2.76,.17,0,.088,.093,7.88,roof,r)
  for k in range(14):B(0,.17,k*.55-3.55,5.88,.12,.105,roof,r)
 B(0,h+.84,.165,1.16,.99,.16,white,g)
 for k in range(4):B(0,h+.57+k*.184,.26,.92,.11,.095,trim,g)
 B(3.26,h+1.71,-3,.964,3.54,1.1,'a64f36',g)
 B(3.26,h+3.49,-3,1.13,.238,1.29,white,g)
 for k in range(6):B(0,.037,2.54+k*.72,1.91,.079,.678,'ded4bd',g)
 for i in [-1,1]:
  fence(g@M(-5.8 if i<0 else 1.21,0,5.94),18)
  for k in range(5):
   B(i*(1.94+k*.694),.512,4.94,.91,1.01,1.16,choice(['538325','5f9431','397847']),g,shape='round')
  flowers(g@M(i*2.4,.37,5.53))
 B(1.389,.89,6.28,.124,1.79,.136,wood,g)
 B(1.389,1.73,6.32,.62,.48,.76,trim,g,shape=None)
 B(1.389,1.73,6.712,.394,.063,.031,ebony,g)
 B(1.71,1.963,6.26,.042,.336,.094,'ef241c',g)
 B(1.71,2.106,6.156,.045,.162,.211,'fa2f29',g)
def world():
 B(0,-.327,0,120,.311,154,'525866',k=2)
 for i in [-1,1]:
  X=0 if i<0 else 16
  B(X+i*10,-.13,0,17,.224,97,'7ab336')
  B(X-i*2.39,-.104,0,1.76,.148,97,'8fbc37')
  for j in range(-18,19):
   z=j*1.94
   B(X,-.102,z,3.28,.207,1.919,choice(['d5c8b7','d8ccbf','d2c7bb']),k=1)
   B(X-i*3.26,-.077,z,.261,.196,1.91,'e9dece',k=1)
   for q in range(10):
    B(X-i*U(1.76,3.07),.017,z+U(-.77,.77),.052,U(.08,.25),.054,choice(['609329','c2d445']),a=U(-.5,.5))
  B(X-i*3.8,-.162,0,.092,.012,83,white)
  for j in range(-3,4):
   z=j*12-2
   house(X+i*8.2,z,i,j+(1 if i==1 else 0))
   tree(X+i*4.64,z+5.94,U(5.7,8.48),j%3==1)
   tree(X+i*13,z+5.3,U(9,14))
  for j in range(-2,3):
   z=15*j+2.56
   if j!=0:tree(X-i*2.51,z,7.89,j%2==1)
   x=X-i*2.56
   z+=6.63 if i<0 and j<0 else (9.18 if i<0 else 5.41)
   B(x,2.73,z,.132,.132,5.56,ebony,r=pi/2,shape='tube')
   B(x,.39,z,.285,.287,.829,ebony,r=pi/2,shape='tube')
   B(x,5.36,z,.52,.8,.52,'fff5bf')
   for k in [-1,1]:
    B(x,5.36+k*.44,z,.71,.136,.71,ebony)
    for l in [-1,1]:B(x+l*.25,5.36,z+k*.25,.049,.819,.053,ebony)
   B(x,5.98,z,.383,.31,.38,ebony)
 for j in range(-12,13):
  for i in [-1,1]:B(8+i*.109,-.158,j*3.51,.09,.018,2.28,'ffc242')
 for j in range(13):
  B(j*3.35-12,0,-47,21,U(10,24),23,'719da4',shape='round')
  B(j*3.35-12,0,-39,11,U(5,11),13,'58846a',shape='round')
world()
fixed=[list(x) for x in S.objs]
def p(t):
 return .5-.5*cos(pi*max(0,min(1,t)))
def frame(t):
 S.objs=[l.copy() for l in fixed]
 z=1.8*(t-4)
 auto('taxi',5.66,16-5.2*t,5.2*t,-1)
 auto('suv',10.21,-19+5.62*t,5.62*t)
 auto('sedan',5.66,-13-2.8*t,2.8*t,-1)
 for j in range(29):
  B(3+sin(j*3.7+t)*2.7,6.44-(j*.621+t*.84)%6.32,12-j*.884+sin(t+2*j),.118,.042,.17,'ffc83e' if j%2 else 'ee8426',a=t*5+j,b=t*2)
 wave=p((t-4.59)/.51)-p((t-5.82)/.67)
 blue_joven(S,M(0,.009,z),t=t,gait=(t*1.25,1,0,1,0),tilt=-.036,mood=.57+.33*wave,yaw=-.23+.59*wave-.59*p((t-5.8)/1.7)+.11*sin(2*t),look=.42,arms=(.15-1.3*wave,-.24),elbows=(-.48-wave*(1.5+.21*sin(t*13)),-.39))
 blue_joven(S,M(15.86,0,7-t*1.4,.89,b=pi),rol='Cliente',t=t,gait=(t*1.092,1,0,1,0))
 blue_joven(S,M(-3.18,.08,10,.87,b=-1.48),rol='Joven',t=t,arms=(-1.28,.08),elbows=(-1.11+.31*sin(t*10),-.3))
 blue_joven(S,M(-3.48,0,-2,.89,b=-1.29),rol='Rico',t=t,mood=.85,arms=(-1.67,.04),elbows=(-1.01+.3*sin(t*7),-.27))
 B(0,0,0,118,118,118,(-1,0,0))
 if t<2.47:
  f=p(t/2.66)
  S.cam((2.36+1.93*f,1.34+2.41*f,z+5.44+1.8*f),(-.28,2.18,z),1.52+.24*f,-.044+.067*f)
 elif t<4.55:
  f=(t-2.47)/2.08
  S.cam((14.18-2.25*f,10.66-4.05*f,z-4.55+10.7*f),(-2.31,2.51,z+.33),1.15+.11*f,.048-.085*f)
 else:
  f=p((t-4.55)/3.59)
  S.cam((2.46+6.18*f,2.36+2.02*f,z+4.08-.44*f),(.1,2.77-.59*f,z),1.73,.026-.064*f)
 return S.draw(t)
if __name__=='__main__':
 if test:
  times=list(map(float,sys.argv[2:]))
  im=Image.new('RGB',(W*5,H*ceil(len(times)/5)))
  for j,t in enumerate(times):im.paste(frame(t),(j%5*W,j//5*H))
  im.resize((1200,427*ceil(len(times)/5))).save('/tmp/qa.jpg',quality=94)
 else:
  import subprocess
  with subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','/tmp/calle.mp4'],stdin=subprocess.PIPE) as proc:
   for k in range(240):
    proc.stdin.write(frame(k/30).tobytes())
    if k%40==0:print(k,flush=True)
  assert proc.returncode==0
