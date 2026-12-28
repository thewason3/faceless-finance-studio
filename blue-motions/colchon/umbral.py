"""Check Blue's skinned vertices against the door panels at the frame rate of the film."""
from pathlib import Path
from math import pi,sin,cos
import numpy as np
p=Path("cache")
vert=np.fromfile(p/"vert","f").reshape(-1,20)
points=np.c_[vert[:,:3],np.ones(len(vert),'f')]
def ease(start,end,t):
    f=min(1,max(0,(t-start)/(end-start)))
    return f*f*(3-2*f)
def walk(t):
    theta=t-12.5+pi/2-.31*(1-ease(10.9,12.5,t))
    x=7.662+1.2*(1-cos(max(0,theta)))
    z=-1.2+1.2*(sin(max(0,theta))+min(0,theta))
    return x,z,.73*sin(max(0,theta))
def opening(t):
    return .78*(ease(10.34,10.87,t)-ease(11.89,12.54,t))
if __name__=='__main__':
    crossings=[]
    for i in range(237,301):
        t=i/24
        mats=np.fromfile(p/str(i),'f').reshape(-1,4,4)
        skin=np.einsum('nkij,nk->nij',mats[vert[:,12:16].astype('i')],vert[:,16:])
        X,Y,Z,_=np.einsum('ni,nij->nj',points,skin).T
        x,z,a=walk(t)
        lateral=abs(x+X*cos(a)+Z*sin(a)-7.66)
        depth=z+Z*cos(a)-X*sin(a)
        wall=abs(depth+1.74)<.16
        assert not np.any(wall & (lateral>.775)), i
        contact=abs(depth+1.44)<.09
        if contact.any():
            gap=opening(t)-max(lateral[contact])
            crossings.append((i,float(gap)))
            assert gap>0,(i,gap)
    print('Frames',crossings[0][0],crossings[-1][0],'min. lateral gap',round(min(g for _,g in crossings),3))
