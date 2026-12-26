import numpy as np, json; from PIL import Image
from bakke import OX,OY,X0,Y0
from scipy.ndimage import map_coordinates, uniform_filter
Z=np.load('hoyde.npz'); D=Z['D']; N=3240; bx,by=X0-OX,Y0-OY; U='../sim/data/'
import os; os.makedirs(U,exist_ok=True)
pr=lambda A,x,y: map_coordinates(A,[N-.5-(y-by),x-bx-.5],order=1,mode='nearest')
g=np.arange(-410,410.1,1.); x,y=np.meshgrid(g,g[::-1]); np.round((pr(D,x,y)-60)*200).clip(0,65535).astype(np.uint16).tofile(U+'h_naer.bin')          # 821x821, 1 m, rad 0 nord
gx=bx+np.arange(0,811)*4.; gy=by+3240-np.arange(0,811)*4.; x,y=np.meshgrid(gx,gy); np.round((pr(uniform_filter(D,3),x,y)-60)*200).clip(0,65535).astype(np.uint16).tofile(U+'h_fjern.bin')  # 811x811, 4 m
L=Image.open('lys.png'); L.save(U+'lys.png',optimize=False)
for f in('naer_a','naer_b','fjern_a','fjern_b'): Image.open(f+'.png').save(U+f+'.png',optimize=True)
T=np.load('traer.npy'); q=np.zeros((len(T),6),np.int16); q[:,0]=np.round(T[:,0]*20)//1 if abs(T[:,0]).max()<1638 else np.round(T[:,0]*10); s=20 if abs(T[:,:2]).max()<1638 else 10; q[:,0]=np.round(T[:,0]*s); q[:,1]=np.round(-T[:,1]*s); q[:,2]=np.round(T[:,2]*100); q[:,3]=np.round(T[:,3]*100); q[:,4]=np.round(T[:,4]*100); q[:,5]=T[:,5]; q.tofile(U+'traer.bin'); print('trær skala',s,D.min(),D.max(), 'origo',pr(D,np.array([0.]),np.array([0.])))
for f in('bygg.bin','bygg.json','baner.json','navn.json'): open(U+f,'wb').write(open(f,'rb').read())
json.dump({'bx':bx,'by':by,'N':N,'trs':s},open(U+'meta.json','w'))
def tx(i,o,s=1024,q=82): Image.open('../tex/'+i).convert('RGB').resize((s,s),Image.LANCZOS).save(U+o,quality=q)
tx('Grass001/Grass001_1K-JPG_Color.jpg','gress1.jpg'); tx('Grass004/Grass004_1K-JPG_Color.jpg','gress2.jpg'); tx('Grass005/Grass005_1K-JPG_Color.jpg','gress3.jpg'); tx('asphalt_04_diff.jpg','asfalt.jpg'); tx('gravel_floor_diff.jpg','grus.jpg',512); tx('PaintedPlaster017/PaintedPlaster017_1K-JPG_Color.jpg','puss.jpg',512); tx('Grass004/Grass004_1K-JPG_NormalGL.jpg','gress_n.jpg',512,88)
os.system('cp ../tex/himmel.hdr '+U+'himmel.hdr; ls -la '+U)
