"""Terreng, høyde på overflaten, skygge og bakkedekke for Sagene bydel. Lokale koordinater: x øst, y nord, origo på matchbanen."""
import glob, re, pickle, numpy as np, tifffile, pyproj, math
from PIL import Image, ImageDraw
X0,Y0=261823,6650460; N=3240; OX,OY=262952,6652842   # UTM33, origo midt på Voldsløkka
def mos(l):
    A=np.zeros((4000,4000),np.float32)
    for f in glob.glob(f'h/{l}_*.tif'):
        x,y=map(int,re.findall(r'_(\d+)_(\d+)',f)[0]); a=tifffile.imread(f); i=x-X0; j=y-Y0; A[4000-j-1000:4000-j,i:i+1000]=a
    return A[4000-N:,:N]           # rad 0 = nord
D=mos('dtm'); O=mos('dom'); D[D<-50]=0; O=np.maximum(O,D); O[O>D+90]=D[O>D+90]
np.savez_compressed('hoyde.npz',D=D,O=O)
# solskygge: høyden som må overstiges for å få sol. Sol i sørvest, 42 grader (juli kl. 15)
AZ,EL=math.radians(222),math.radians(42)     # retning mot sola, fra nord med klokka
dx,dy=math.sin(AZ),math.cos(AZ)              # øst, nord
from scipy.ndimage import map_coordinates, gaussian_filter, uniform_filter
yy,xx=np.mgrid[0:N,0:N].astype(np.float32); Sk=np.full((N,N),-1e3,np.float32); t=1.
while t<75:                                   # høyeste skyggestråle over hvert punkt
    q=map_coordinates(O,[yy-dy*t,xx+dx*t],order=1,mode='nearest')-t*math.tan(EL); Sk=np.maximum(Sk,q); t+=1. if t<20 else 1.6
SkT=np.clip(Sk-D,0,63.75)
# himmelandel (ambient occlusion) fra 12 retninger
ao=np.zeros((N,N),np.float32)
for k in range(12):
    a=k*math.pi/6; h=np.zeros((N,N),np.float32)
    for t in (1.5,3,5,8,12,18,27,40): h=np.maximum(h,(map_coordinates(O,[yy-math.cos(a)*t,xx+math.sin(a)*t],order=1,mode='nearest')-D)/t)
    ao+=1/(1+np.maximum(h,0)**2)
ao/=12
np.savez_compressed('lys.npz',sk=np.round(SkT*4).astype(np.uint8),ao=np.round(ao*255).astype(np.uint8)); print('skygge ok',SkT.mean(),ao.mean())
