"""Pakker kartdata for simulatoren: mindre lyskart, hindringskart, åser og by rundt."""
import numpy as np, tifffile, json, os; from PIL import Image, ImageDraw; from scipy.ndimage import uniform_filter, maximum_filter, gaussian_filter, zoom
from bakke import flate, OX, OY, X0, Y0
U='/home/user/Testing/modellfly/sim/data/'; Z=np.load('hoyde.npz'); D,O=Z['D'],Z['O']; L=np.load('lys.npz'); N=3240; bx,by=X0-OX,Y0-OY
sk=np.sqrt(np.clip(L['sk'].astype(float)/255,0,1))*255; Image.fromarray(np.stack([sk.round().astype(np.uint8),L['ao'],np.zeros_like(L['ao'])],-1)).save(U+'lys.jpg',quality=90,subsampling=0)
im=Image.new('L',(N,N),0); dr=ImageDraw.Draw(im); px=lambda k:[(x-bx,by+N-y) for x,y in k]
for p,h,g in flate(lambda g:'building' in g):
    if len(p)>3: dr.polygon(px(p),fill=1); [dr.polygon(px(q),fill=0) for q in h if len(q)>2]
B=np.asarray(im); H=np.clip(O-D,0,63); H[H<1.6]=0; mx=lambda A:A.reshape(N//2,2,N//2,2).max((1,3)); Image.fromarray((np.round(mx(H)*2).clip(0,127).astype(np.uint8)|(mx(B)*128).astype(np.uint8))).save(U+'hinder.png',optimize=True)
dom,dtm,vid=(tifffile.imread(f+'.tif').astype(float) for f in('mid_dom','mid_dtm','vid_dtm')); dtm[dtm<-20]=0; dom=np.clip(dom,dtm,dtm+60); nd=dom-dtm
rng=np.random.default_rng(2); vann=(maximum_filter(dtm,3)+maximum_filter(-dtm,3)<.05)|(dtm<.8); vann=uniform_filter(vann.astype(float),3)>.5; skog=gaussian_filter((nd>4).astype(float),5)>.52; skog|=(dtm>235)
gr=np.stack([.17+.05*rng.random(nd.shape),.23+.05*rng.random(nd.shape),.10*np.ones_like(nd)],-1); tk=np.array([(.42,.20,.14),(.28,.27,.27),(.55,.52,.47),(.36,.18,.12),(.62,.58,.52),(.2,.2,.21)])[rng.integers(0,6,nd.shape)]; by_=np.where((nd>3)[...,None],tk,np.stack([.27+.06*rng.random(nd.shape)]*2+[.22*np.ones_like(nd)],-1)); tr=(nd>3)&(rng.random(nd.shape)<.45); by_[tr]=(.13,.20,.07)
sg=np.stack([.085+.035*np.clip(nd/20,0,1),.135+.05*np.clip(nd/20,0,1),.055+.01*nd/20],-1)*(.8+.4*rng.random(nd.shape))[...,None]; c=np.where(skog[...,None],sg,by_*.6+gr*.4); c[vann]=(.10,.16,.22); c=np.where(vann[...,None],c,gaussian_filter(c,(.5,.5,0))); Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).save(U+'midt.jpg',quality=86)
hs=np.where(vann,dtm,gaussian_filter(dtm+nd*.75,.7)); q=hs.reshape(500,2,500,2).mean((1,3)); np.round((q+60)*50).clip(0,65535).astype('<u2').tofile(U+'h_midt.bin'); v=vid.copy(); v[v<-15]=0; q=v.reshape(400,2,400,2).mean((1,3)); np.round((q+60)*50).clip(0,65535).astype('<u2').tofile(U+'h_vid.bin')
os.system(f'rm -f {U}lys.png; ls -la {U} | awk \'{{print $5,$9}}\'')
