from estudio_v3.reparto import *
for j in range(4):
 start(300,'pista' if j!=0 else 'casa')
 if j<3:actor(33.36,0,0,-.25,j!=0,bet=1,wink=int(j==2),shock=int(j==0),look=-.13)
 else:blue(0,0,.75)
 B(0,-.06,0,12,.12,12,'b75939');cam((0,1.18,1.93),(0,1.139,0),2.04)
 cv2.imwrite('/tmp/ac%d.jpg'%j,finish()[:,:,::-1])
