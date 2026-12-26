from motor import *
from recuerdos.reparto import blue_joven
import subprocess,glob
gold='ffb724';light='fff28d';iron='415375';steel='91abca';red='c01937';blue='114fab';wood='6a3024';cream='ffdea0'
rng=random.Random(88);U=rng.uniform;pick=rng.choice
def p(x):return .5-.5*cos(pi*max(0,min(1,x)))
def obj(name,x,y,z,s,b=0,tint='ffffff',g=I):
 B(x,y,z,s,s,s,tint,g,b=b,shape=name)
for f in sorted(glob.glob('assets/*.glb')):
 src=tr.load(f);name=f.split('/')[-1][:-4]
 gs=[];cs=[]
 for key in src.graph.nodes_geometry:
  A,n=src.graph[key];geo=src.geometry[n].copy()
  cs.append(geo.visual.to_color().vertex_colors[:,:3]/255.)
  gs.append(geo.apply_transform(A))
 S.asset(name,tr.util.concatenate(gs),np.vstack(cs))
def ball(x,y,z,w,h,d,c,g=I):B(x,y,z,w,h,d,c,g,shape='round')
def coin(g,x,y,z,s=1,r=pi/2):
 B(x,y,z,.54*s,.54*s,.094*s,gold,g,r=r,shape='tube')
 B(x,y,z,.411*s,.411*s,.10*s,light,g,r=r,shape='tube')
def flag(x,y,z,c):
 B(x,y,z,.102,5,.12,wood)
 ball(x,y+2.5,z,.26,.4,.26,gold)
 for i in range(11):
  B(x+.1+i*.204,y+1.24,z+.19*sin(i*.71),.219,1.94-.068*abs(i-5),.12,c if i!=2 else gold,k=5)
def banner(x,y,z,c):
 B(x,y,z,1.38,3.5,.113,c,k=5)
 B(x,y-1.74,z,.96,.96,.11,c,a=.785,k=5)
 for i in (-1,1):B(x+i*.56,y,z+.065,.052,3.49,.04,gold,k=5)
 B(x,y+.22,z+.108,.66,.66,.1,gold,a=.785,k=5)
 B(x,y+.22,z+.18,.32,.32,.1,c,a=.785,k=5)
def chest(g):
 B(0,.38,0,1.92,.76,1,wood,g,k=6)
 for i in [-1,1]:
  B(i*.74,.38,0,.15,.8,1.053,gold,g)
  B(0,.4+i*.32,0,2,.081,1.06,gold,g)
 B(0,.52,.56,.36,.35,.06,gold,g)
 B(0,.51,.6,.099,.182,.05,wood,g)
 for j in range(26):coin(g,.65*sin(j*4.3),.78+.09*(j%4),.27*cos(j*2),.7,.98+j*.05)
def soldier(g,c):
 B(0,1,0,.83,1.3,.57,c,g)
 B(0,1.96,0,.68,.68,.68,'bf7846',g)
 B(0,2.23,0,.81,.41,.81,iron,g)
 B(0,2.46,0,.12,.4,.42,c,g)
 B(0,2.04,0,.89,.08,.88,steel,g)
 B(0,1.92,.35,.6,.11,.04,'251b23',g)
 for i in [-1,1]:B(i*.478,1.49,0,.31,.38,.71,steel,g)
 B(.62,1.72,.39,.065,3.39,.06,wood,g)
 B(.62,3.45,.39,.23,.23,.08,steel,g,a=.785)
def court():
 B(0,-.22,0,100,.42,100,'dba160',k=1)
 for j in range(285):
  x=U(-17,17);z=U(-13,12)
  B(x,.001,z,U(.08,.69),.011,U(.04,.24),pick(['eab571','ce9055','c78550']),b=U(-1,1))
 for i in [-1,1]:
  for j in range(16):
   ball(i*U(20,44),0,U(-39,36),23,U(21,52),20,'887b99')
  for j in range(8):
   ball(i*U(0,25),0,-38,15,U(19,49),20,'897893')
 for q in (0,1,3):
  g=M(b=q*pi/2)
  for j in range(-3,4):
   obj('wall',j*5.6,0,-17,5.63,pi/2,'ffdbad',g)
   if j%2:
    obj('tree-large',j*4.88,0,-12,4.7,0,'ffda66',g)
  for i in [-1,1]:
   x=i*9
   for name,y in [('base',0),('mid',8.9),('top',12.1),('roof',13)]:
    obj('tower-hexagon-'+name,x,y,-17,6.9,0,'ffebcb',g)
   obj('flag-wide',x,18.38,-17,4.8,pi/2,'ffffff',g)
   for j in range(2):
    obj('tower-square-mid-windows',x*.44,j*7,-26,7,0,'ffe3cd',g)
   obj('tower-square-top-roof-high-windows',x*.44,14,-26,7,0,'ffffff',g)
  for j in range(-6,7):
   soldier(g@M(j*1.56,0,-8.9,.94+.08*sin(j)),red if j>0 else blue)
 for i,c in [(-1,blue),(1,red)]:
  obj('siege-catapult',i*7,.47,-5,3.2,-i*1.2)
  for j in range(3):
   flag(i*(j*4+2),6,-10,c);banner(i*(3.9+j*4),5.5,-10,c)
  for j in range(2):obj('rocks-large',i*8,0,3+j*3,3.8)
  for j in range(55):
   B(i*U(6,9),.1,U(-7,7),.09,U(.18,.68),.1,pick(['89852c','b1ab39','ddbf45']),a=U(-.5,.5))
 obj('gate',0,0,-13.9,7,pi/2)
def palace():
 court()
 B(0,.005,0,5,.03,18,red)
 for i in [-1,1]:
  B(2.32*i,.03,0,.081,.03,18,gold)
  for j in range(3):
   x=i*3.66;z=2-j*4
   B(x,4,z,.85,.85,8,'f6c891',r=pi/2,shape='tube')
   for y in [.3,.78,6.4,7.13]:B(x,y,z,1.19,.28,1.19,gold if y in [.78,6.4] else cream)
  banner(i*2.1,4.7,-3.9,red)
  soldier(M(i*2.55,0,-2.7,1.32),red)
 B(0,7.69,-2,9,.62,9,wood)
 B(0,2,-4,3.3,4,.61,gold)
 B(0,2,-3.65,2.98,3.69,.24,red)
 for j in range(-4,5):B(j*.36,4,-4,.28,2.4-abs(j)*.4,.32,gold,a=-j*.11)
def home():
 B(0,-.12,0,22,.22,22,'975338',k=6)
 for j in range(-5,6):
  B(j*1.5,3,-3,1.49,7,.24,'e4ac77',k=6)
  B(j*1.5,3,-2.81,.16,7,.24,wood)
 B(0,3.8,-2.49,3.23,3.57,.2,(1.1,-.86,.59))
 for i in [-1,0,1]:
  B(i*1.53,3.8,-2.3,.12,3.57,.22,wood)
  B(0,3.8+i*1.66,-2.3,3.22,.13,.22,wood)
 for i in [-1,1]:
  B(i*2,4,-2.22,.82,4.54,.37,red)
  B(i*2,3.2,-2,.84,.29,.42,gold)
for name,func in [('field',court),('palace',palace),('home',home)]:
 S.objs=[[] for _ in S.objs];func();B(0,0,0,115,115,115,(-1,0,0));globals()[name]=S.objs
lines=[(float(a),b.strip()) for a,b in (l.split(' ',1) for l in open('voz.txt'))]+[(111.36,'')]
def actor(w,x=0,z=0,y=0,s=1,b=0,mood=.24,tilt=0,yaw=0,arm=0,right=0,walk=0,run=0,talk=False,cry=False,lean=0,el=-.4):
 g=M(x,y,z,s,b=b)
 role={'G':'Cliente','P':'Rico','Q':'Vendedor','K':'Cliente','M':'Madre','C':'Joven'}.get(w,'Blue' if w=='B' else w)
 vis=None
 if talk:
  j=max(i for i,(a,_) in enumerate(lines) if a<=t);a,txt=lines[j];v=(t-a)/(lines[j+1][0]-a-.20)
  if v<1:vis=txt[int(v*len(txt))]
 blue_joven(S,g,rol=role,phase=ord(w[0])*.71,look=sin(t*2.6)*.41,yaw=yaw+.04*sin(3*t),tilt=tilt+.037*cos(t*4.1),arms=(arm,right),elbows=(el,el),mood=mood,t=t,lean=lean,gait=(walk,float(walk!=0),0,1,run),viseme=vis)
 h=S.head
 if w in 'PQK':
  B(0,.59,0,1.29,.23,1.2,gold,h)
  for i in range(-2,3):
   B(i*.25,.74,.53,.172,.172,.16,light,h,a=.785)
   B(i*.25,.59,.62,.114,.114,.06,red if w=='P' else blue,h,a=.785)
  if w=='K':
   for j in range(-3,4):B(j*.126,-.521,.476,.134,.39-.04*abs(j),.215,'fff0d7',h)
  B(0,1.75,-.42,1.33,2.11,.112,red if w!='Q' else blue,g,k=3)
 if w=='G':
  for j in range(-3,4):B(j*.14,-.581,.48,.149,.405-abs(j)*.066,.174,'542522',h)
  for i in [-1,1]:
   B(i*.47,-.29,.49,.148,.462,.18,'542522',h)
   B(i*.52,.51,0,.42,.15,.51,gold,h,a=i*.62)
   B(i*.71,.73,0,.17,.55,.4,cream,h,a=-i*.44)
   if cry:
    d=(t*.92+i*.28)%1
    ball(i*.238,-.145-d*.38,.593,.064,.091,.059,(.28,-.83,1.),h)
    B(i*.238,-.145-d*.19,.586,.023,.38*d,.018,'78caff',h)
  B(0,.42,0,1.23,.15,1.23,iron,h)
  B(0,.42,.63,.2,.2,.079,gold,h,a=.785)
 if w in 'BG':
  for i in [-1,1]:
   for j in range(2):
    B(i*.74,2.58-j*.144,0,.567,.18,.683,iron if j else steel,g)
    B(i*.74,2.51-j*.144,0,.572,.048,.7,gold,g)
  B(0,1.6,.347,1.17,.162,.097,wood,g)
  B(0,1.6,.421,.26,.25,.081,gold,g,a=.785)
 return S.hands
def camera(x,y,z,h,side=.16,up=.08,roll=0):
 d=h*(1.16-.154*f)
 S.cam((x+d*(side+.102*(f-.5)),y+d*up,z+d),(x,y,z),2.18,roll)
def frame(time):
 global t,f
 t=time
 cuts=[0,1.94,4.98,6.78,8.52,10.17,12.3,15.33,18.15,19.52,21.35,23.67,24.88,26.42,27.71,29.35,31.57,32.88,34.47,35.74,37.57,40.08,41.73,43.84,45.24,47.22,49.85,52.17,54.4,56.99,58.61,60.66,62.42,64.26,66.55,68.37,69.81,71.98,73.52,75.08,77.36,79.55,81.38,83.73,85.42,87.1,88.77,90.03,91.22,92.46,93.66,95.11,97.08,99.58,101.57,103.46,106.27,107.83,109.34,111.37]
 j=max(i for i,a in enumerate(cuts) if a<=t);a=cuts[j];u=t-a;f=u/(cuts[j+1]-a)
 scene=home if j in [6,26,33] else palace if j in [0,2,3,4,5,10,12,13,27,28,36,37,38,43,44,45] else field
 S.objs=[l.copy() for l in scene]
 if scene==palace and t>=29.35:
  for i in [-1,1]:
   x=i*1.96
   B(x,2.38,-1.27,.126,1.94,.125,wood)
   B(x,3.39,-1.27,.35,.42,.35,iron)
   for k in range(4):
    ball(x+.066*sin(t*7+k),3.66+.109*k,-1.26,.34-.06*k,.39+.13*sin(t*12+k),.28,(1.6,-.81,.14) if k>1 else (1.5,-.31,.09))
 if scene!=home:
  for i in range(47):
   B(6*sin(i*3.33+t*.42),9-(i*1.36+t*.89)%8.96,4*cos(i*8.1+t*.24),.082,.035,.063,light if i%2 else 'ff7521',a=i+t*3,b=t)
 if j in [0,2,3,4,5,27,28]:
  q=j>=27
  actor('Q' if q else 'P',-.91,b=-.47,arm=-.23,right=-.85-.49*sin(u*2.1),mood=.85,talk=j==2)
  actor('G' if q else 'B',1.04 if q else 1.26,b=.72,s=1.17 if q else 1,tilt=.24 if j==5 else .06,mood=.8 if j==5 else -.36,arm=-1.23*p(u*2),right=-.23)
  B(0,1.04,1.48,3,.21,1.31,wood,k=6)
  chest(M(0,1.14,1.48,.9))
  for i in range(5 if j in [0,3] else 0):
   v=(t*1.05+i*.143)%1
   coin(I,.55*sin(i*4),1.98+(.85 if j==0 else 1.39)*sin(v*pi),1.56+.19*sin(i),.65,v*6)
  if j==3:camera(0,2.34,1.53,2.48,-.28,.42)
  elif j in [5,28]:camera(1.14 if not q else .98,3.24 if not q else 3.82,2*.01,3.02,-.27,-.05)
  elif j==2:camera(-.73,3.17,0,3.08,-.19,-.18)
  else:camera(.13,2.55,0,6.42,-.18+.29*f,.12,.045-.07*f)
 elif j in [1,7,8]:
  z=u*2.35-2
  actor('B',z=z,walk=u*2.35/1.44+.01,tilt=-.41*p(u),mood=-.8,arm=-.35)
  if j==1:camera(0,2,z,5.25,.56-.64*f,-.19)
  elif j==7:camera(0,3.21,z,2.31,-.2,-.17)
  else:camera(0,2.2,z,6.32,.18,.92-.69*f)
 elif j in [6,26,33]:
  if j==26:
   for i in [-1,1]:actor('C' if i<0 else 'Joven',i*.77,s=.78,mood=-.9,tilt=.23,arm=-1.09,right=-1.19)
   B(0,1.31,1.31,4,.18,1.47,wood,k=6)
   for i in [-1,1]:
    B(i*.77,1.42,1.31,1.1,1.1,.085,cream,r=pi/2,shape='tube')
    B(i*.77,1.47,1.31,.87,.87,.05,'995334',r=pi/2,shape='tube')
   camera(0,2.13,0,4.15,.12,.21)
  else:
   actor('M',-.54,tilt=.26,mood=-.66,lean=.08)
   actor('B',1.08,b=1.12,arm=-1.06,mood=-.84)
   B(-.53,1.13,.66,1.8,2.27,.29,'e8ddc4',k=3)
   B(-.54,2.24,.66,1.88,.27,.33,'fdf4de')
   camera(-.33 if j==6 else .23,3.03,0,3.45 if j==6 else 4.4,-.1 if j==6 else .16)
 elif j==9:
  actor('G',0,-2,s=3.14,tilt=.26,mood=-.82)
  actor('B',-1.35,3,b=pi,tilt=-.71)
  camera(0,5.4-1.3*f,0,15,.07,-.28,-.058)
 elif j in [10,11,12,13,14]:
  if j==11:
   for i in [-1,1]:
    actor('Cliente' if i<0 else 'Vendedor',i*1.21,b=.43*i,arm=-2.68 if i<0 else -.33,right=-2.69 if i<0 else 0)
   camera(0,2.48,0,5.93,.02)
  elif j in [12,13]:
   actor('K',arm=-1,right=-1.13)
   chest(M(0,1.23,1.53,1.31));B(0,.65,1.53,3,1.3,1.54,wood)
   camera(0,2.26,1,4.01 if j==12 else 2.94,.31-.52*f,.33)
  else:
   actor('K' if j==10 else 'Cliente',arm=-1.04,right=-1.49,el=-.81,talk=j==10)
   if j==14:
    for i in range(13):B(.076*i,2.97+.026*i, .65+i*.11,.17+i*.044,.17+i*.044,.23,gold if i%4==0 else cream,b=-.61,shape='tube')
   camera(0,3,0,3.16,.2 if j==10 else -.66,-.16)
 else:later(j,u)
 return S.draw(t)
def hammer(g):
 B(0,0,0,.19,3.82,.19,wood,g,k=6)
 for i in [-1,1]:
  B(i*.69,1.63,0,.29,1.09,.98,steel,g)
  B(i*.52,1.63,0,.088,1,.94,gold,g)
 B(0,1.63,0,1.24,.96,.88,iron,g)
 B(0,1.63,.47,.38,.38,.08,gold,g,a=.785)
def later(j,u):
 if j in [15,16,17]:
  hit=p((t-32.22)/.66)
  lift=p((t-29.35)/1.62)
  hand=actor('G',1,-1.8,s=3.07,arm=-.74-1.5*lift+1.44*hit,right=-.61,lean=.22*hit,tilt=.34,b=.24,mood=-.65)[-1]
  pos=hand[:3,3]
  # El centro del martillo alcanza el tercio superior del escudo.
  g=M(*pos,s=1.47,r=.22+2.41*hit,a=.16)
  hammer(g)
  actor('B',-1.98,2.98+(t-32.88 if t>32.88 else 0)*1.31,b=pi+.26,arm=-1.53,right=-1.11,tilt=-.57,mood=-.88)
  if j!=17:
   for i in range(-4,5):
    B(-1.94+i*.31,2.62,1.75,.298,3.17-.029*i*i,.21,'b96526',k=6)
   for i in [-1,1]:B(-1.94,2.62+i*.89,1.75,2.82,.18,.31,steel)
  else:
   for i in range(64):
    v=u*.83;X=sin(i*15.3);Y=cos(i*25.7)
    B(-1.94+X*(.42+v*(2+i%5)),max(.16,2.6+Y+v*(i%12)-8*v*v),1.75+v*(i%7-.98),.23 if i<22 else .09,.92 if i<22 else .23,.16,[wood,light,gold,'b96526'][i%4],a=i+v*6,r=i*2-v*8)
  if j==15:camera(.1,7.58+lift*2,-1,13.6,.24,-.28,-.08)
  elif j==16:camera(-1.26,6.54-hit*2.16,0,11.76,-.34,-.16,.075)
  else:camera(-1.93,2.85,2.4,6.93,-.94,.21,.09*sin(u*32)*exp(-u*4))
 elif j in [18,19,20,21]:
  z=min(3.2,(t-34.47)*4.56-4.05)
  actor('B',z=z,walk=(z+7)/1.84 if z<3.19 else 0,run=1,tilt=-.21+.13*sin(t*6),mood=-.94,lean=.19+.071*sin(t*8),yaw=.68*p(t-39.73),arm=-.49,right=-.42)
  if j!=18:obj('rocks-large',-2.69,.01,1.73,4.38,.7)
  if j==18:camera(0,2.06,z,5.43,.77-.75*f,-.18,.067)
  if j==19:camera(-.54,2.47,3,6.87,.39,.54)
  if j==20:camera(0,3.04,3.29,2.51,.19,.08)
  if j==21:camera(-.22,3.01,3.26,2.64,-.62,-.13)
 elif j in [22,25,30,31,32,40,50]:
  whisper=j==40
  actor('G',b=.38 if j!=50 else -.18,s=1.54,tilt=.14+.106*sin(t*3),yaw=-.27*p(u) if whisper else 0,arm=-.98+.36*sin(4*t),right=-.66,cry=j in [22,25],mood=-.95 if j<31 else .43,talk=j in [25,31,32,50])
  if whisper:
   B(-1.26,.74,1.09,1.58,1.48,1.29,"8a7791")
   actor('B',-1.23,1.09,y=1.49,b=-1.43,arm=-1.52,talk=True)
   camera(-.62,4.92,.59,4.17,.42,.12)
  else:camera(-.14,4.99,0,[3.11,4.59,5.84][j%3],[-.42,.07,-.21][j%3],-.06,.04*cos(t))
 elif j in [23,24,29,34,35,39,51,55]:
  z=u*1.47-1.22 if j==23 else 0
  actor('B',z=z,walk=t if j==23 else 0,tilt=-.35 if j in [23,24,29,35] else .11*cos(t*4),yaw=.65*p(u*2) if j==35 else -.13,arm=-.74+.54*sin(4*t),right=-1.42*p(u*3),mood=.92*p(u*1.49)-.18 if j>=39 else -.72,talk=j in [24,29,51])
  camera(0,2.1 if j==23 else 3.09,z,5.62 if j==23 else [3.23,2.58,2.9][j%3],.15 if j%2 else -.24,-.09,.045)
 elif j in [36,37,38]:
  for i in [-1,1]:
   hand=actor('P' if i<0 else 'Q',i*1.13,b=i*.42,mood=1,tilt=.18*sin(t*11),arm=-.96,right=-1.3+.46*sin(t*3),el=-.94)[1]
   ball(0,0,.2,.52,.44,.43,'d54d18',hand)
   B(0,0,.53,.11,.11,.38,cream,hand)
  B(0,1.49,1.48,5,.23,1.13,wood,k=6)
  for i in range(24):coin(I,1.66*sin(i*1.97),1.66+.116*(i%4),1.56+.22*cos(i),.63)
  if j==37:camera(-.87,3,0,3.48,.29)
  else:camera(0,2.55,0,6.13 if j==36 else 5.66,-.14+f*.27,.157)
 elif j in [41,42,46,47,48,49,56,57,58]:
  throw=j in [46,47,48,49]
  end=j>=56
  if end:
   for i in [-1,1]:
    for k in range(10):
     B(i*5.41,k*.91+.455,-3.5,2.74,.89,2.33,'b57958' if k%2 else 'ca996e')
    banner(i*5.38,5.11,-2.19,red if i>0 else blue)
   B(0,9.41,-3.44,13.54,.9,2.1,wood)
   gateY=1.69+4.54*p((t-109.28)/.69)
   for k in range(-6,7):
    B(k*.61,gateY,-3.42,.192,4.82,.27,iron)
   for k in [-1,1]:B(0,gateY+k,-3.42,8.31,.18,.29,steel)
  if throw:
   lift=p((t-89.04)/1.94)
   hands=actor('G',0,-1,s=2.96,arm=-.62-lift*1.44,right=-.62-lift*1.44,el=-.24,mood=.81,tilt=.18)
   for i in [-1,1]:
    v=max(0,min(1,(t-91.36)/1.37))
    x,y,z=hands[i][:3,3]
    actor('P' if i<0 else 'Q',x*(1-v)+i*1.31*v,z+.48+v*7.72,y=max(0,(y-2.73)*(1-v)+12*v*(1-v)),arm=-2.45+.43*sin(t*14),right=-2.51+.38*cos(t*15),mood=-1,tilt=-.18,b=.21*i+v*pi*2*i)
   if j==46:camera(0,6.19,0,14.88,.13,-.06)
   elif j==47:camera(-2.22,7+lift*1.61,1.55,6.79,-.29,-.11)
   elif j==48:camera(0,9,6,14,.15,.38,.09)
   else:camera(0,3.76,10.4,8.31,-.12,.14)
  elif end:
   actor('G',1.71,-1.42,s=1.87,mood=.95,arm=-1.71,right=-1.11)
   actor('B',-1.11,mood=.96,arm=-1.31,right=-1.25,tilt=-.15)
   for i in [-1,1]:
    chest(M(i*1.24,.21,1.34,1.09))
    if j==58:actor('P' if i<0 else 'Q',i*(3.21-.09*p((u-.95)/.92)),-.43-5.05*p((u-.46)/1.46),walk=2.74*p((u-.46)/1.46)+.001,run=1,mood=-.68,b=pi)
   if j==56:camera(.14,3.39,0,9.45,.11)
   elif j==57:camera(0,1.19,1.4,5.32,.1,.52)
   else:camera(0,3.63,.3,15.6-3.18*f,.01,.28)
  else:
   v=p((t-80.73)/.93)
   actor('B',-2.19,1,arm=-1.14-v*1.52,right=-.65-v*2,tilt=-.36)
   actor('G',1.38,-1,s=2.39,arm=-.7-v*1.86,right=-.64-v*2)
   fall=p((t-79.77)/.83)
   hammer(M(3.47,3.29-2.73*fall,1,a=1.57*fall))
   B(-2.92,2.24-2.1*fall,2,.21,2.43,.14,steel,a=-1.57*fall)
   if j==41:camera(.12,2.14,.5,11.66,.18,.5)
   else:camera(0,4.59,0,13,.23,-.12)
 elif j in [43,44,45]:
  actor('K',mood=-.93,arm=-1.45+.81*sin(t*5),right=-1.26+.73*cos(t*6),tilt=.1*sin(t*8),talk=True)
  camera(0,3.04,0,[3.2,5.19,3.87][j%3],.36 if j%2 else -.23,-.14,.06)
 elif j in [52,53,54]:
  for i in [-1,1]:
   hand=actor('P' if i<0 else 'Q',i*1.18,b=i*.45,mood=-.85,arm=-.93,right=-.93,tilt=.43+.082*sin(t*6),el=-.26+.17*sin(t*12))[-i]
   B(0,0,0,.064,1.1,.072,wood,hand,a=.36*i)
   ball(.19*i,.54,0,.2,.59,.14,cream,hand)
  B(0,1.62,1.49,4,.24,1.9,wood,k=6)
  B(0,1.76,1.49,2.46,.04,1.36,cream)
  for i in range(13):
   B(.046*i-.32,1.795,1.27,.044,.018,.14,wood)
   for k in [-1,1]:B(.58*k+.04*i-.22,1.8,1.78+.053*sin(i*2),.064,.02,.071,iron)
  if j==53:camera(0,1.82,1.42,3.48,.02,1.15)
  else:camera(0,2.59,0,5.93,.23 if j==52 else -.21,.22)
if __name__=='__main__':
 if test:
  times=list(map(float,sys.argv[2:]))
  im=Image.new('RGB',(W*5,H*ceil(len(times)/5)))
  for j,tm in enumerate(times):im.paste(frame(tm),(j%5*W,j//5*H))
  im.resize((1050,373*ceil(len(times)/5))).save('/tmp/qa.jpg',quality=93)
 else:
  start,end=map(int,sys.argv[1:3])
  with subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-threads','3','-preset','veryfast','-pix_fmt','yuv420p',f'/tmp/reino{start}.mp4'],stdin=subprocess.PIPE) as proc:
   for k in range(start,end):
    proc.stdin.write(frame(k/30).tobytes())
    if (k-start)%50==0:print(k,flush=True)
  assert proc.returncode==0
