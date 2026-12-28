# Promenade, storefronts, elevated train bridge
box(0,4,-.19,78,89,.22,'454363')
for j in range(-13,38):
 for i in range(-4,4):
  x=i*.54-.18;y=.62*j
  box(x,y,-.066,.532,.613,.13,pick(['f0c29e','ffd7ae','efbf92','ffe0bd','eeb789']))
 box(1.9,y,-.06,.31,.612,.132,'e9a775')
 box(1.9,y,.009,.103,.53,.009,'ffd343')
 box(2.38,y,-.071,.093,.63,.014,cream)
 if j%5==0:box(5,y,-.07,.088,1.26,.02,cream)
for row in range(-1,5):
 y=row*3.76;idx=(row+1)%5;cl=['e45b3c','00756c','c2354d','29699e','e88632'][idx]
 box(-4,y,4.15,3.54,3.75,8.47,['ffaa6c','ffd7a4','faa491','adbadd','ffc166'][idx])
 box(-2.19,y,1.34,.24,3.71,2.8,wood)
 box(-2.03,y,1.34,.15,3.5,1.98,'2b2544')
 for j in range(8):
  yy=y-1.54+.44*j
  box(-1.945,yy,1.3,.03,.405,1.8,glass if j in [1,2,6,7] else '35223a')
  box(-1.924,yy,2,.03,.35,.066,'!ffb345')
  box(-1.925,yy,1.83,.03,.32,.15,'cb5852')
  if j%3==1:box(-1.89,yy,1,.04,.04,.27,gold)
 for z in [.34,.89,2.29,3.06,5.45,7.98]:box(-2.04,y,z,.5,3.78,.11,'592742')
 for z in [4.2,6.65]:
  for d in [-1,1]:
   yy=y+d*.88
   box(-2.18,yy,z,.19,1.36,1.81,nav)
   for j in [-1,1]:
    box(-2.061,yy+j*.31,z,.055,.56,1.57,pick(['31577f','673b64','447c9c']))
    box(-2.025,yy+j*.31,z+.37,.04,.56,.69,'679bb8')
   box(-2.015,yy,z-.84,.4,1.51,.105,cream)
   for i in range(6):box(-1.76,yy-.55+i*.22,z-.55,.045,.04,.64,nav)
   box(-1.76,yy,z-.24,.058,1.43,.064,nav)
   for i in range(11):leaf(-1.69,yy-.61+i*.12,z-.72+.15*R(),.29,.28,.29,pick(['298461','609b39','91c546']))
 box(-2,y,2.79,.32,3.72,.57,cl)
 txt(['PAN  &  CAFÉ','MERCADO','RAMEN','LIBROS','MANGO'][idx],-1.81,y,2.8,.446,'fff1ba')
 for j in range(14):
  yy=y-1.76+.27*j;color=cl if j%2==0 else cream
  box(-1.51,yy,2.357,1,.272,.049,color,0,.23,0)
  box(-1.034,yy,2.176,.06,.271,.151,color)
  oval(-1.033,yy,2.11,.062,.272,.167,color)
 for d in [-1,1]:
  yy=y+1.59*d
  box(-1.48,yy,2.15,1.03,.04,.052,nav)
  beam((-1.9,yy,1.8),(-1.07,yy,2.145),.04,wood)
 if idx in [0,1,4]:
  for a in range(4):
   yy=y-.99+a*.66
   for z in [.12,.35,.58,.75]:box(-1.29,yy,z,.058,.625,.119,wood)
   box(-1.54,yy,.745,.52,.639,.16,'bd643b')
   for d in [-1,1]:box(-1.49,yy+d*.30,.416,.49,.042,.773,'ed9953')
   for i in range(4):
    for j in range(3):
     leaf(-1.389-j*.13,yy-.195+i*.13,.863+.06*j+.027*R(),.144,.146,.153,[red,'a5d333','ff9521','ee4656'][a])
     leaf(-1.39-j*.13,yy-.2+i*.13,.94+.06*j,.042,.084,.045,'2b9252')
 else:
  for a in [-1,1]:
   oval(-1.3,y+a*1.33,1.79,.42,.412,.614,'!ff5026')
   for d in [-1,1]:box(-1.3,y+a*1.33,1.79+d*.29,.21,.21,.079,nav)
   for j in range(4):box(-1.1,y+a*1.33,1.658+j*.082,.027,.152,.028,'742338')
 # opposite buildings
 h=6+R()*10
 box(11,y,h/2,6,3.76,h,pick(['bc7c89','e68f68','927d9d','bbd1e4']))
 for i in range(5):
  box(7.83,y,1.4+i*2.4,.46,3.11,1.71,glass)
  box(7.56,y,2.3+i*2.4,.67,3.72,.12,cream)
  for d in [-1,1]:box(7.54,y+.72*d,1.4+i*2.4,.095,.096,1.82,nav)
for j in range(19):
 x=-28+j*3.5;h=8+R()*19
 box(x,24,h/2,3.47,5,h,pick(['929ac1','788bac','e4a78b','ad8daf','c69292']))
 for z in range(1,int(h)):
  box(x,21.43,z,.0+3.22,.16,.59,'516a94')
  for i in [-1,0,1]:box(x+i,21.33,z,.17,.08,.7,'c8a4a2')
for d in [-1,1]:box(2,14,3.31+d*.31,27,1.84,.19,nav)
for i in range(-3,8):beam((i*2,13,3),(i*2+1,13,3.6),.112,red);beam((i*2+1,13,3.6),(i*2+2,13,3),.112,red)
for i in range(11):box(-1.78+i*.87,8.4,-.055,.47,3.12,.019,'f7dcba')
for j in range(-1,5):
 y=1.96+j*4
 box(1.814,y,2.27,.089,.1,4.54,nav)
 box(1.814,y,4.56,.39,.46,.072,nav)
 box(1.814,y,4.28,.31,.32,.48,'!ffdc76')
 box(1.814,y,.39,.195,.2,.78,'3a3453')
 for d in [-1,1]:box(1.814,y,.73+d*.095,.202,.205,.049,gold)
 beam((1.81,y,4.76),(1.81,y+4,4.76),.025,nav)
 for i in range(12):
  yy=y+i*.333;h=3.43+.35*(i/6-1)**2
  beam((1.81,yy,h),(1.81,yy+.333,3.43+.35*((i+1)/6-1)**2),.023,nav)
  oval(1.81,yy,h-.09,.104,.104,.154,'!ffe19e')
 if j>=0:
  beam((-2,y,3.24),(2,y,3.46),.019,nav)
  for i in range(8):
   x=-1.72+i*.45
   oval(x,y,3.09+.055*x,.211,.20,.29,'!ff502c' if i%2 else '!ffdf87')
   box(x,y,2.938+.055*x,.09,.09,.061,nav)
# flowering tree crowns and loose petals on paving
for x,y in [(1.81,3.1),(1.83,10),(7.35,1),(7.35,6),(7.35,12),(-1.5,9)]:
 for j in range(6):
  X=x+1.37*cos(j);Y=y+1.4*sin(j);z=3.57+R()
  beam((x,y,1.62),(X,Y,z),.104,'5e3540')
  for i in range(4):leaf(X+R()-.5,Y+R()-.5,z+R()-.42,1.63,1.5,1.21,pick(['ffb8bd','ff7298','ed6382','ffddd0']))
 beam((x,y,0),(x,y,2.45),.21,'582d3c')
for i in range(125):
 x=R()*3.12-1.32
 if abs(x)>.47:leaf(x,R()*15-6,.012,.078,.033,.015,pick(['ff98a2','ffdbd3','ff7796']),0,0,R()*6)
P.done()
