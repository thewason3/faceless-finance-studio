import numpy as np
from PIL import Image
from pathlib import Path
p=Path('cache')
a=np.fromfile(p/'vert','f').reshape(-1,20)
v=np.c_[a[:,:3],np.ones(len(a),'f')]
atlas=Image.new('RGBA',(2560,2560))
for n in range(100):
 mat=np.fromfile(p/str(n),'f').reshape(-1,4,4)
 mats=np.einsum('nkij,nk->nij',mat[a[:,12:16].astype('i')],a[:,16:])
 co=np.einsum('ni,nij->nj',v,mats)[:,[0,2,1]]
 co[:,1]*=-1
 co[:,2]-=co[:,2].min()-.003
 co.tofile(p/f'{n}.co')
 atlas.paste(Image.open(p/f'{n}.png'),(256*(n%10),256*(n//10)))
atlas.save(p/'face.png')
