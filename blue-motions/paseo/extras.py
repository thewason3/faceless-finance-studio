# Mascota alada
insect=obj('Monarca')
P=Part();oval(0,0,0,.027,.034,.102,nav)
for d in (-1,1):beam((0,0,.04),(d*.031,0,.077),.006,nav)
P.done('Antenas',insect)
for d in (-1,1):
 P=Part()
 for h,l in [(.037,.146),(-.034,.099)]:
  for Y,scale,col in [(0,1,'271c45'),(-.005,.83,'ff530c'),(-.011,.55,'!ffbc1d')]:
   oval(d*l*.46,Y,h,l*scale,.022,.085*scale,col,0,-d*h*10,0)
  leaf(d*l*.81,-.013,h*1.43,.02,.01,.02,'!fff4a1')
 wing=P.done('Ala',insect)
 for n in range(100):key(wing,n,None,(0,0,d*(.51+.79*sin(n*1.82))))
for n in range(100):
 t=n/20;x=-1.86+1.61*smooth((t-1.39)/1.28)+1.63*smooth((t-2.78)/1.40)
 key(insect,n,(x,3-1.2*t-.58,1.43+.113*sin(6*t-2)+.14*smooth((t-2)/.65)+1.4*smooth((t-3.36)/1.12)),(.15,.4*sin(6*t),-.31))
# Tran­seúntes
for j,(x,y,d,hue) in enumerate([(-.79,12,1,'ec5065'),(1.19,-4.93,1,'0e9189'),(-.80,6.15,-1,'ffac25'),(.39,8,-1,'985cbb'),(.12,13,1,'f04d2f'),(1.12,3,1,'f4843a')]):
 person=obj('Paseante');skin=pick(['ffbb83','cb755d','f49b68']);hair=pick(['50213c','2e1c3a','91403c'])
 P=Part()
 oval(0,0,1,.413,.33,.62,hue);oval(0,0,1.25,.45,.39,.17,hue)
 oval(0,0,1.44,.399,.38,.447,skin);oval(0,.042,1.525,.437,.403,.42,hair)
 for m in [-1,1]:
  oval(m*.078,-.178,1.445,.04,.022,.069,nav);leaf(m*.081,-.189,1.46,.015,.009,.018,cream)
  oval(m*.142,-.107,1.585,.15,.142,.24,hair,0,m*.36,0)
  oval(m*.143,.03,1.1,.042,.361,.358,gold)
  if j%2:oval(m*.212,0,1.45,.078,.145,.165,gold)
  else:oval(m*.147,.13,1.324,.175,.22,.51,hair)
 oval(0,-.18,1.372,.045,.015,.012,nav)
 oval(0,.218,1.036,.383,.21,.477,nav);box(0,.311,1.03,.21,.055,.12,gold)
 P.done('Vecino',person)
 for m in [-1,1]:
  for arm in [False,True]:
   P=Part()
   if arm:
    oval(0,0,-.16,.14,.17,.409,hue);oval(0,-.022,-.391,.11,.122,.294,skin)
   else:
    oval(0,0,-.295,.19,.222,.775,nav);oval(0,-.049,-.68,.17,.301,.131,cream)
   limb=P.done('Paso',person)
   for n in range(100):key(limb,n,(m*(.23 if arm else .094),0,1.177 if arm else .748),(m*(-.46 if arm else .4)*sin(.314*n+j),0,0))
 for n in range(100):key(person,n,(x,y+d*.053*n,.026*cos(.628*n+2*j)-.025),(0,0,pi if d==1 else 0))
# Taxi y autobús
for j in range(2):
 P=Part();color=[gold,red][j];L=3.7+j*2;H=1.44+.91*j
 box(0,0,.529,1.71,L,.58,color);box(0,0,.35,1.72,L+.04,.097,nav)
 box(0,.16,(H+.8)/2,1.564,L-1.32+j,H-.84,glass)
 box(0,.16,H,1.66,L-1.24+j,.12,cream)
 if not j:box(0,0,H+.14,.64,.24,.23,'!ffc52b')
 for d in [-1,1]:
  for a in [-1,1]:
   oval(.828*d,L*.317*a,.298,.211,.606,.606,nav);oval(.922*d,L*.317*a,.298,.051,.373,.373,cream)
   box(.585*d,a*L/2,.636,.328,.045,.19,'!ffeb99' if a<0 else red)
  for k in range(3+2*j):box(.783*d,.16+(L-1.32+j)*(k/(2+j*2)-.5),(.8+H)/2,.066,.092,H-.8,color)
  box(.862*d,0,.663,.034,L,.106,cream)
 box(0,-L/2,.53,.63,.09,.19,nav)
 car=P.done('Tráfico')
 for n in range(100):key(car,n,(3.35+2.42*j,(-25+n*.27) if not j else 24-n*.235,-.074),(0,0,pi if not j else 0))
for i in range(58):
 P=Part();leaf(0,0,0,.081,.026,.043,pick(['ff7798','ffdae5','f75c73']))
 o=P.done('Flor');x=R()*5-2;y=R()*11-4;z=R()*3.2+1.1
 for n in range(0,101,5):key(o,n,(x+.55*sin(i+n*.08)+n*.012,y+.39*cos(i+n*.07),z-.022*n+.11*sin(i+n*.12)),(n*.14,i+n*.085,n*.04))
