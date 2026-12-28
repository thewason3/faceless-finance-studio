from estudio_v3.motor import B,ball,q,M,E,I,line,s
import numpy as np
from math import *
red='ec283b';blue='1550dc';gold='ffb921';ink='18132a';milk='fffaed';teal='0f8981';rose='ce214e';navy='162c59';wood='994832';cream='ffdc9e'
roles={
 'traje':('f8a56b','172a46','221828','101931',1),
 'figura':('ffb478','172a46','221828','101931',1),
 'blue':('ffad68',blue,'201425','19315a',.90),
 'mama':('e68b55',rose,'43182b','38214b',1.05),
 'papa':('cc7140','184282','271727','11264b',1.12),
 'abuela':('db895d','7142b0','efe3df','452362',.97),
 'ladron':('f8a56b','364063','121729',ink,1),
 'vecina':('d27b53',teal,'56222b',navy,.95),
 'vecino':('b96a41','ff8c16','281733',teal,.99),
 'agente':('f6a761','315584',ink,navy,.98)}
def lerp(a,b,p):return a+(b-a)*p
def beat(t,a,b,c,d):return E(a,b,t)-E(c,d,t)
def piece(g,a,b,w,c,depth=1):
 x,y,z=np.subtract(b,a)
 B(0,0,0,w,hypot(x,y,z)+w*.24,w*depth,c,g=g@M(*np.mean([a,b],axis=0),a=atan2(-x,y))@M(r=atan2(z,hypot(x,y))))
def play(name,t,x,z,turn=0,look=0,tilt=0,nod=0,fear=0,anger=0,smile=0,say=0,walk=0,cycle=0,hands=None,crouch=0,seat=0,blink=0,point=0,scale=1,grip=0):
 skin,c,hair,pants,k=roles[name];mom=name=='mama';dad=name=='papa';kid=name=='blue';gran=name=='abuela';thief=name=='ladron';woman=mom or gran or name=='vecina';cop=dad or name=='agente'
 fake=name=='figura'
 suit=fake or name=='traje'
 if fake:t=0
 k*=scale;g=M(x,0,z,s=k,b=-turn)
 # The front faces +Z. Legs solve the ankle path, with stance and swing separated.
 hyp=.99-.24*crouch+.036*walk*abs(sin(2*pi*cycle))-.095*seat
 for d in [-1,1]:
  u=(cycle+(.5 if d==1 else 0))%1;v=max(0,2*u-1)
  ankle=(d*.215,.139+walk*.235*sin(pi*v)**2,walk*(.28-1.12*u+1.12*E(0,1,v))+.51*seat)
  a=np.array([d*.215,hyp,0]);j=np.array(ankle);vec=j-a
  knee=(a+j)*.5+np.array([0,vec[2],-vec[1]])/max(.01,np.linalg.norm(vec))*sqrt(max(.002,.45**2-(np.linalg.norm(vec)/2)**2))
  knee=knee*(1-seat)+seat*np.array([d*.23,.79,.51])
  piece(g,a,knee,.354,pants);piece(g,knee,j,.333,pants)
  f=g@M(*ankle,r=.25*sin(2*pi*v)*walk)
  B(0,0,.089,.367,.211,.535,c if kid else ink,g=f)
  B(0,-.099,.089,.379,.079,.567,milk if kid else '422339',g=f)
  if kid:
   B(0,.02,.287,.371,.169,.161,milk,g=f)
   for i in range(2):B(0,.109,.065+.078*i,.241,.022,.035,milk,g=f)
 breath=sin(3.7*t+x);twist=.083*walk*sin(cycle*2*pi)
 trunk=g@M(0,hyp,0,b=twist,r=.13*walk+.12*crouch+.014*breath,a=.019*sin(4*t+x))
 W=1.04 if dad else .884
 def A(x,y,z,l,h,w,col):B(x,y,z,l,h,w,col,g=trunk,tex=3)
 A(0,.412,0,W,.93,.539,c)
 A(0,.024,0,W+.025,.112,.566,ink if cop else pants)
 if kid:
  A(0,.494,.279,.421,.748,.035,gold)
  A(0,.818,-.113,.96,.205,.689,gold)
  for d in [-1,1]:
   A(.223*d,.411,.31,.037,.723,.036,milk)
   A(.104*d,.655,.327,.029,.32,.032,milk)
   A(.104*d,.506,.341,.048,.071,.045,ink)
   piece(trunk,(d*.236,.636,.314),(d*.415,.831,.311),.088,blue)
 elif cop:
  A(0,.47,.274,.067,.735,.034,navy);A(0,.031,.301,.177,.109,.044,gold)
  for d in [-1,1]:
   A(d*.287,.381,.298,.31,.24,.033,navy);A(d*.287,.477,.317,.325,.057,.041,c)
   A(d*.397,.87,0,.239,.081,.49,navy)
   for j in [-1,0,1]:
    A(d*.284+j*.065,.423,.336,.044,.046,.019,[red,milk,gold][j+1])
    A(d*.403,.918,j*.091,.165,.021,.038,gold)
  B(0,0,0,.162,.162,.043,gold,g=trunk@M(.235,.65,.307,a=pi/4))
  A(.235,.661,.34,.069,.072,.021,navy)
  for j in range(3):A(0,.224+.204*j,.311,.039,.039,.028,gold)
 elif suit:
  A(0,.51,.28,.32,.681,.035,milk)
  for d in [-1,1]:
   piece(trunk,(d*.25,.82,.319),(d*.039,.237,.319),.114,'284980')
   B(0,0,0,.142,.102,.055,red,g=trunk@M(.083*d,.741,.367,a=d*.15))
   A(.294*d,.269,.282,.205,.057,.041,'324975')
  A(0,.737,.392,.089,.083,.06,'970b2e')
  A(.278,.545,.288,.154,.056,.037,milk)
  for i in range(2):A(0,.12+i*.126,.362,.037,.037,.027,gold)
 elif thief:
  for i in range(4):A(0,.2+i*.191,.012,W+.011,.09,.56,'dee3da')
  A(0,.756,0,.95,.115,.635,red)
  B(0,.47,-.502,.761,.829,.481,'bc8342',g=trunk)
 elif woman:
  A(0,-.098,0,.993,.384,.604,c)
  A(0,-.253,0,1.01,.059,.62,gold if gran else cream)
  if mom:
   A(0,.248,.303,.652,.815,.057,'ffda83')
   A(0,.079,.348,.387,.177,.048,'ff9a50')
   for d in [-1,1]:A(d*.251,.753,.301,.085,.245,.05,cream)
  for i in range(9):
   ang=(i-4)*.304
   ball(.321*sin(ang),.935-.229*cos(ang),.336,.066,.073,.067,milk if gran else gold,trunk)
  if gran:A(0,.368,.296,.052,.532,.034,'ac74ea')
 h=trunk@M(0,1.342+.014*breath,.014,b=-look*.48,a=tilt+.018*sin(3*t),r=nod-.07*fear)
 def H(x,y,z,l,a,w,col):B(x,y,z,l,a,w,col,g=h)
 H(0,0,0,1.035,.963,.945,skin)
 H(0,.443,-.049,1.093,.179,1.042,hair)
 H(0,.016,-.414,1.095,.803,.255,hair)
 for d in [-1,1]:
  H(.539*d,-.047,-.011,.123,.206,.198,skin)
  H(.494*d,.216,-.043,.117,.393,.85,hair)
  if woman:
   H(.516*d,-.089,-.28,.164,.87,.446,hair)
   H(.559*d,-.193,.129,.098,.132,.088,gold)
 if kid or cop:
  hat=red if kid else navy
  H(0,.572,-.02,1.166,.309,1.073,hat)
  H(0,.443,-.609 if kid else .482,1.194,.089,.567,red if kid else ink)
  H(0,.73,-.035,.174,.064,.171,hat)
  H(0,.52,.523,.535 if kid else 1.15,.126,.048,milk if kid else gold)
  if kid:
   H(0,.637,.527,.456,.121,.034,ink)
   for i in range(4):H((i-1.5)*.105,.521,.557,.04,.045,.018,ink)
  else:
   B(0,0,0,.186,.186,.058,gold,g=h@M(0,.639,.558,a=pi/4));H(0,.64,.592,.083,.079,.021,navy)
 if suit:
  for i in range(4):B(0,0,0,.3,.228+.036*i,.32,hair,g=h@M(-.391+.244*i,.44,.362,a=.16))
  H(.322,.499,.422,.166,.039,.246,'613c2a')
 if thief:
  H(0,.462,0,1.143,.366,1.05,ink);H(0,.36,0,1.194,.147,1.106,'252440')
  H(0,.008,.469,1.052,.348,.064,ink)
 if woman:
  H(0,.491,-.009,1.163,.236,1.04,hair)
  H(.096,.684,-.211,.667,.403,.61,hair)
  H(.091,.561,-.126,.716,.082,.698,gold if gran else red)
  for j in range(5):B(0,0,0,.26,.225,.184,hair,g=h@M(.214*(j-2),.403-.055*sin(j),.439,a=-.24))
  if mom:H(-.465,.437,.474,.22,.089,.109,gold)
 elif kid:
  for j in range(5):B(0,0,0,.191,.174+.07*cos(5*j),.136,hair,g=h@M(.204*(j-2),.363,.464,a=-.14))
 if dad:
  for d in [-1,1]:B(0,0,0,.232,.081,.072,hair,g=h@M(d*.105,-.199,.508,a=-d*.194))
 if gran:H(0,.008,.544,.205,.031,.059,ink)
 eye=max(.035,(1-blink)*(1-exp(-((t-(.37+len(name)*.29+2.66*round((t-.37-len(name)*.29)/2.66)))/.049)**2)))
 for d in [-1,1]:
  ex=.222*d;ez=.517 if thief or gran else .487
  if gran:H(ex,-.026,.506,.398,.349,.069,'341b3a')
  if eye>.16:
   H(ex,-.018,ez+.012,.29 if not gran else .332,eye*(.226+.085*fear-.041*anger),.051,milk)
   H(ex+.052*look,-.024+.03*nod,ez+.047,.149-.032*fear,eye*(.207-.018*fear-.059*anger),.039,ink)
   H(ex+.052*look-.026,.019,ez+.073,.053,.054*eye,.014,milk)
   if woman:H(ex,.089*eye+.038*fear,ez+.049,.306,.023,.034,ink)
  else:H(ex,-.022,ez+.038,.265,.026,.023,ink)
  B(0,0,0,.292,.054 if not dad else .074,.057,hair if not gran else '695073',g=h@M(ex,.167+.063*fear-.065*anger+.023*d*smile,ez+.061,a=d*(anger*.32-fear*.255+.06*smile)))
  H(.352*d,-.195,.476,.11,.039,.015,'d36a48')
 height=.018+.113*fear+.103*say+.026*smile;w=.286+.074*smile-.085*fear
 for i in range(-6,7):
  u=i/6.47;l=height*sqrt(1-u*u);y=-.288+.056*(smile-.61*fear)*u*u-.028*dad
  H(w*u*.5,y,.491,w/12,l,.041,'3a1428')
  if l>.071:H(w*u*.5,y+l*.28,.515,w/12,l*.249,.014,milk)
  if l>.121:H(w*u*.5,y-l*.25,.515,w/12,l*.23,.014,'fe696c')
 out=[]
 for j,d in enumerate([-1,1]):
  hand=hands[j] if hands and hands[j] is not None else (d*(W/2+.162),-.045+.06*breath+.222*walk,.154+walk*d*.56*cos(2*pi*cycle))
  hand=np.array(hand);shoulder=np.array([d*(W/2+.099),.698,0])
  elbow=(hand+shoulder)*.5+np.array([d*.114,-.164,-.146])
  piece(trunk,shoulder,elbow,.349 if dad else .293,c)
  piece(trunk,elbow,hand,.272 if dad else .238,skin if cop else c)
  cuff=hand*.79+elbow*.21
  piece(trunk,cuff,hand,.251,navy if cop else milk if kid else c)
  if kid:piece(trunk,lerp(shoulder,elbow,.37),lerp(shoulder,elbow,.51),.31,milk)
  f=trunk@M(*hand);out.append(f)
  if suit:
   B(0,.02,.019,.282,.155,.195,skin,g=f)
   B(0,.123,.006,.282,.066,.243,milk,g=f)
   if fake:B(0,-.108,.019,.282,.163,.19,skin,g=f)
   else:
    for i in range(4):
     u=i-1.5
     B(0,0,0,.059,.186-.018*abs(u),.146,skin,g=f@M(.082*u,-.114+.061*grip,.032+grip*.074,a=.063*u,r=-grip*1.17))
   B(-.154*d,-.024,.081,.087,.16,.108,skin,g=f@M(a=-.24*d))
   continue
  B(0,0,.036,.223,.218,.199,skin,g=f)
  for i in range(3):B(.064*(i-1),-.046,.133,.058,.126,.068,skin,g=f)
  B(-.116*d,.026,.082,.079,.118,.108,skin,g=f)
  if point==d:piece(f,(0,.064,.09),(d*.285,.16,.19),.089,skin)
 return out
