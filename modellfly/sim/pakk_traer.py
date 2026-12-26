"""Etter bak_traer.js: farge ut over kantene, egen alfa, og kontrollbilde."""
import numpy as np, json, os, sys; from PIL import Image; from scipy.ndimage import distance_transform_edt
U=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data/'); m=json.load(open(U+'tre.json')); W,H=m['W'],m['H']; F=np.fromfile('/tmp/tre_farge.raw',np.uint8).reshape(H,W,4).copy(); N=np.fromfile('/tmp/tre_norm.raw',np.uint8).reshape(H,W,4).copy()
a=F[...,3]>127; i=distance_transform_edt(~a,return_distances=False,return_indices=True); F[...,:3]=F[...,:3][i[0],i[1]]; N[...,:3]=N[...,:3][i[0],i[1]]
Image.fromarray(F[...,:3]).save(U+'tre_farge.jpg',quality=88,subsampling=0); Image.fromarray(np.where(a,255,0).astype(np.uint8)).save(U+'tre_alfa.png',optimize=True); Image.fromarray(N[...,:3]).resize((W//2,H//2),Image.LANCZOS).save(U+'tre_norm.jpg',quality=88)
if len(sys.argv)>1: b=np.full((H,W,3),(150,170,200),np.uint8); b[a]=np.clip(F[a][:,:3]*2.2,0,255); C=W//8; im=Image.new('RGB',(C*4,C*3)); [im.paste(Image.fromarray(b[H-(r*2+1)*C:H-r*2*C,:C]),((r%4)*C,(r//4)*C)) for r in range(m['rader']//2)]; im.save(sys.argv[1])
print([(f,os.path.getsize(U+f)) for f in('tre_farge.jpg','tre_alfa.png','tre_norm.jpg')])
