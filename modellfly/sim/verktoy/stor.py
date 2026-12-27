"""Det store kartet (tilvalg): 10,5 x 7 km fra Eiksmarka til Bjørvika i 2 m oppløsning. python stor.py <hoyde|lys|bakke i|bygg|traer|pakk>"""
import sys, glob, re, json, math, os, numpy as np; from PIL import Image
OX,OY=262952,6652842; XA,YA,BX,BY=-8400,-5200,10500,7000; NX,NY=BX//2,BY//2; DX0,DY0,DN=261823-OX,6650460-OY,3240   # DX0..: det detaljerte området rundt Voldsløkka
U=sys.argv[2] if len(sys.argv)>2 and sys.argv[1] in('pakk',) else './'
inne_det=lambda x,y,m=0: (x>DX0+m)&(x<DX0+DN-m)&(y>DY0+m)&(y<DY0+DN-m)
def data(): Z=np.load('hoyde.npz'); return Z['D'],Z['O']
def pr(A,x,y,o=1): from scipy.ndimage import map_coordinates; return map_coordinates(A,[(YA+BY-np.asarray(y,float))/2-.5,(np.asarray(x,float)-XA)/2-.5],order=o,mode='nearest')
def hoyde():
    import tifffile
    def mos(l):
        A=np.zeros((3500,5500),np.float32)
        for f in glob.glob(f'h/{l}_*.tif'):
            x,y=map(int,re.findall(r'_(\d+)_(\d+)',f)[0]); i=(x-OX-XA)//2; j=(y-OY-YA)//2; A[3500-j-500:3500-j,i:i+500]=tifffile.imread(f)
        return A[:,:NX]
    D,O=mos('dtm'),mos('dom'); D[D<-50]=0; O=np.maximum(O,D); O[O>D+130]=D[O>D+130]; np.savez('hoyde.npz',D=D,O=O); print('høyde',D.min(),D.max(),(O-D).max())
def lys():
    from scipy.ndimage import map_coordinates; D,O=data(); az,el=math.radians(222),math.radians(42); dx,dy=math.sin(az),math.cos(az); yy,xx=np.mgrid[0:NY,0:NX].astype(np.float32); Sk=np.full(D.shape,-1e3,np.float32); t=1.
    while t<110: q=map_coordinates(O,[yy-dy*t/2,xx+dx*t/2],order=1,mode='nearest')-t*math.tan(el); Sk=np.maximum(Sk,q); t+=2 if t<30 else 4
    ao=np.zeros(D.shape,np.float32)
    for k in range(8):
        a=k*math.pi/4; h=np.zeros(D.shape,np.float32)
        for t in (3,6,12,24): h=np.maximum(h,(map_coordinates(O,[yy-math.cos(a)*t/2,xx+math.sin(a)*t/2],order=1,mode='nearest')-D)/t)
        ao+=1/(1+np.maximum(h,0)**2)
    np.savez('lys.npz',sk=np.clip(Sk-D,0,40),ao=ao/8); print('lys')
def bakke(i):
    import bakke_stor as b; from scipy.ndimage import gaussian_filter, zoom, map_coordinates; D,O=data(); L=np.load('lys.npz'); B=3500; px=2560; x0=XA+(i%3)*B; y0=YA+(i//3)*B; A,M=b.tegn(x0,y0,B,px); A=A.astype(np.float32)/255; M=M.astype(np.float32); kl,ku=M[...,0:1]/255,M[...,1:2]/255; va=np.clip((M[...,2]-25)/60,0,1)*(M[...,2]<140); sa=(M[...,2]>150)*1.
    g=(np.arange(px)+.5)*B/px; x,y=np.meshgrid(x0+g,y0+B-g); d=pr(D,x,y); nd=np.clip(pr(O,x,y)-d,0,60); sk=pr(L['sk'],x,y); ao=pr(L['ao'],x,y); rng=np.random.default_rng(i)
    bygg=Image.new('L',(px*2,px*2),0); from PIL import ImageDraw; dr=ImageDraw.Draw(bygg); s=px*2/B
    for p,h,t in b.flate(lambda t:'building' in t):
        if len(p)>3 and min(q[0] for q in p)<x0+B and max(q[0] for q in p)>x0 and min(q[1] for q in p)<y0+B and max(q[1] for q in p)>y0: dr.polygon([((a-x0)*s,(y0+B-c)*s) for a,c in p],fill=255)
    bg=np.asarray(bygg.resize((px,px),Image.BOX)).astype(np.float32)/255; hav=d<.45; hav=gaussian_filter(hav.astype(np.float32),1.2)>.55; va=np.maximum(va,hav); tre=gaussian_filter(((nd>3.5)&(bg<.3)).astype(np.float32),1.)
    n=lambda k:zoom(rng.random((px//k+2,px//k+2)),k,order=1)[:px,:px,None].astype(np.float32); n1,n2,n3=n(40),n(9),rng.random((px,px,1)).astype(np.float32); V=lambda *c:np.array(c,np.float32)
    if not os.path.exists('tett.npy'): raise SystemExit('kjør tett først')
    by_=np.clip((pr(np.load('tett.npy'),x,y)-.29)/.10,0,1)[...,None]   # tett by: belegning mellom husene i stedet for gress
    c=V(.072,.105,.032)*(.72+.45*n1+.15*n2+.12*n3); c=c*(1-by_)+V(.17,.165,.155)*(.8+.25*n1+.12*n2+.08*n3)*by_; c=c*(1-kl)+V(.085,.128,.036)*(.8+.3*n1+.1*n3)*kl; c=c*(1-ku)+V(.06,.125,.045)*(.92+.12*n3)*ku; gr,be,asf=A[...,2:3],A[...,1:2],A[...,0:1]
    c=c*(1-gr)+V(.21,.195,.165)*(.8+.25*n2+.15*n3)*gr; c=c*(1-be)+V(.25,.235,.215)*(.85+.2*n2+.1*n3)*be; c=c*(1-asf)+V(.105,.105,.11)*(.82+.25*n1+.12*n3)*asf; c=c*(1-sa[...,None])+V(.36,.24,.16)*sa[...,None]
    c=c*(1-.75*tre[...,None])+V(.036,.062,.018)*(.7+.6*n2)*.75*tre[...,None]; sol=1-np.clip((sk-.25)/.6,0,1); f=.36+.64*sol; l=np.stack([f,f+.03*(1-sol),f+.10*(1-sol)],-1)*(.45+.55*ao[...,None]**.8); l=np.where(hav[...,None],1,l); c=c*l; c=c*(1-bg[...,None])+V(.09,.088,.085)*bg[...,None]; vf=np.where(hav[...,None],V(.022,.045,.06),V(.03,.045,.035)); c=c*(1-va[...,None])+vf*va[...,None]
    im=np.clip(c,0,1)**(1/2.2); Image.fromarray((im*255).round().astype(np.uint8)).save(f's_bakke{i}.jpg',quality=84,subsampling=0); print('bakke',i,os.path.getsize(f's_bakke{i}.jpg')/1e6)
def tett():
    import bakke_stor as b; from scipy.ndimage import gaussian_filter; from PIL import ImageDraw; im=Image.new('L',(NX,NY),0); dr=ImageDraw.Draw(im)
    for p,h,t in b.flate(lambda t:'building' in t):
        if len(p)>3: dr.polygon([((a-XA)/2,(YA+BY-c)/2) for a,c in p],fill=1)
    B=np.asarray(im).astype(np.float32); D,O=data(); land=(D>.45).astype(np.float32); t=gaussian_filter(B,22)/np.maximum(gaussian_filter(land,22),.15); np.save('tett.npy',t.astype(np.float32)); print('tett',np.percentile(t,[50,80,90,95,99]).round(3))
def bygg():
    import bakke_stor as b, shapely; from shapely.geometry import Polygon; from shapely.ops import unary_union; D,O=data(); rng=np.random.default_rng(5); CH=500.
    FARGE={0:[(222,205,170),(205,170,120),(214,196,176),(190,120,90),(200,190,176),(176,160,140),(228,214,190),(186,140,104),(160,165,150),(210,180,140)],1:[(150,82,62),(165,95,70),(176,120,84),(140,74,58),(186,150,110)],2:[(236,234,226),(232,222,190),(150,60,48),(120,136,146),(225,205,140),(110,120,100),(236,234,226)],3:[(170,170,168),(120,118,116),(205,200,192),(90,92,96),(180,150,120)],4:[(140,70,56),(200,196,186),(120,110,100),(90,96,90)],5:[(150,90,70),(170,160,150),(130,130,130)]}
    TAK=[(120,62,48),(134,72,54),(72,72,74),(62,62,64),(96,92,88),(110,58,46)]; FLATT=[(84,84,84),(104,102,98),(70,72,74)]
    def typ(g,h,A,y):
        t=g.get('building')
        if t in('garage','garages','shed','cabin','hut','greenhouse','service','roof','kiosk','carport') or A<45 and h<4.5: return 4
        if t in('house','semidetached_house','detached','farm') or (t in('terrace','yes','kindergarten','residential') and h<9.5 and A<700): return 2
        if t in('office','commercial','retail','university','hospital','school','civic','sports_centre','hotel','dormitory','public','government','train_station') or h>32: return 3
        if t in('industrial','warehouse'): return 5
        return 0 if h>12.5 and rng.random()<.72 else 1
    C={}; navn=[]; ant={}
    for p,hull,g in b.flate(lambda g:'building' in g and g.get('building')!='no' and g.get('location')!='underground'):
        if len(p)<4: continue
        q=np.array(p); cx,cy=q.mean(0)
        if not(XA+6<cx<XA+BX-6 and YA+6<cy<YA+BY-6) or inne_det(cx,cy,4): continue
        try: P=Polygon(p,[h for h in hull if len(h)>3]).buffer(0).simplify(.45)
        except Exception: continue
        if P.geom_type!='Polygon' or P.area<17: continue
        cx,cy=P.centroid.x,P.centroid.y; A=P.area; x0,y0,x1,y1=P.bounds; s=max(1.2,min(5.,(A/60)**.5)); gx,gy=np.meshgrid(np.arange(x0,x1,s)+s/2,np.arange(y0,y1,s)+s/2); gx,gy=gx.ravel(),gy.ravel(); inn=shapely.contains_xy(P.buffer(-.8) if A>60 else P,gx,gy)
        if inn.sum()<3: r_=P.representative_point(); gx,gy=np.array([r_.x]),np.array([r_.y])
        else: gx,gy=gx[inn],gy[inn]
        h=pr(O,gx,gy); d=shapely.distance(P.exterior,shapely.points(gx,gy)); rx,ry=np.array(P.exterior.coords)[:-1].T; g0=pr(D,rx,ry).min(); top=np.percentile(h,96)-g0; lv=g.get('building:levels','').split(';')[0]; lv=float(lv) if lv.replace('.','').isdigit() else None
        if top<2.2: top=2.6 if A<80 else (lv or 2)*3.1
        ka=d<2.6; e=np.percentile(h[ka],38)-g0 if ka.sum()>2 else top-.5; dm=max(d.max(),.5)
        if lv and e<lv*2.2: e=min(top-.3,lv*2.8)
        top=min(top,np.percentile(h,70)-g0+max(2.5,dm*.9)); e=max(e,2.1,top-1.15*dm-.6); top=max(top,e+.25); ty=typ(g,top,A,cy); r=P.minimum_rotated_rectangle
        if r.geom_type!='Polygon': continue
        rc=np.array(r.exterior.coords)[:4]; l1,l2=np.linalg.norm(rc[1]-rc[0]),np.linalg.norm(rc[2]-rc[1]); fyll=A/max(r.area,1); K=g.get('building:colour',''); K=tuple(int(K[i:i+2],16) for i in(1,3,5)) if re.match(r'#[0-9a-fA-F]{6}$',K) else FARGE[ty][rng.integers(len(FARGE[ty]))]; K=[int(np.clip(c+rng.integers(-8,9),0,255)) for c in K]
        flatt=top-e<1.4 or (ty==3 and top-e<3) or ty==5 or g.get('roof:shape')=='flat' or A>2500; tk=FLATT if flatt else TAK; tk=[int(np.clip(c+rng.integers(-7,8),0,255)) for c in tk[rng.integers(len(tk))]]
        if flatt and ty==4: tk=K
        form=0; ekstra=[]
        if not flatt and fyll>.90 and not P.interiors:
            a,b_=(rc[1]-rc[0],rc[2]-rc[1]); L,B=(a,b_) if l1>=l2 else (b_,a); o=rc[0]; LL,BB=np.linalg.norm(L),np.linalg.norm(B); u,w=L/LL,B/BB; q=np.c_[gx,gy]-o; s_,t_=q@u,q@w; hs=e+(top-e)*(1-abs(t_/BB*2-1)); hv=e+(top-e)*np.minimum(1,np.minimum(1-abs(t_/BB*2-1),np.minimum(s_,LL-s_)/(BB/2)))
            form=1 if ((h-g0-hs)**2).mean()<=((h-g0-hv)**2).mean()*1.1 else 2; P=r; ekstra=[o,o+L,o+L+B,o+B]
        elif not flatt:
            d2=min(dm*.85,(top-e)/.75)
            for _ in range(5):
                I=P.buffer(-d2,join_style=2,mitre_limit=3).simplify(.3)
                if I.geom_type=='Polygon' and I.area>1 and not I.interiors: break
                d2*=.75
            if I.geom_type=='Polygon' and I.area>1 and not I.interiors and not P.interiors: form=3; ekstra=list(I.exterior.coords)[:-1]
            else: form=0; e=(e+top)/2
        er=P.exterior.coords[:-1] if P.exterior.is_ccw else P.exterior.coords[:-1][::-1]; hu=[list(i.coords)[:-1] for i in P.interiors][:3] if form==0 else []; k=(int((cx-XA)//CH),int((cy-YA)//CH)); ox,oy=XA+(k[0]+.5)*CH,YA+(k[1]+.5)*CH; et_=3.25 if ty==0 else 2.85 if ty<=2 else 3.5; par=.5 if form==0 and ty!=4 else 0; nE=int(np.clip((e+par-(.9 if ty==0 else .55))/et_+.12,0,15)) if top<60 else 15
        ant[form]=ant.get(form,0)+1; co=lambda L:[int(round(v)) for a_ in L for v in((a_[0]-ox)*50,(a_[1]-oy)*50)]; H=[len(er),len(ekstra),len(hu)*256+form,ty+16*nE,round(g0*20),round(e*50),round(top*50),K[0]*256+K[1]-32768,K[2]*256+tk[0]-32768,tk[1]*256+tk[2]-32768]+[len(x) for x in hu]+co(er)+co(ekstra)+[v for x in hu for v in co(x)]
        if max(map(abs,H))>32767: continue
        C.setdefault(k,[]).append((A*(top+3),H))
        if A>250:   # tårn og påbygg som stikker klart over hovedtaket
            from scipy.ndimage import label; i0,i1=max(0,int((x0-XA)//2)),min(NX,int((x1-XA)//2)+1); j0,j1=max(0,int((YA+BY-y1)//2)),min(NY,int((YA+BY-y0)//2)+1); w=O[j0:j1,i0:i1]-g0; X_=XA+(np.arange(i0,i1)+.5)*2; Y_=YA+BY-(np.arange(j0,j1)+.5)*2; XX,YY=np.meshgrid(X_,Y_); thr=max(e,float(np.percentile(h,55))-g0) if form==0 else top; m=(w>thr+max(5,.18*thr))&shapely.contains_xy(P.buffer(1.) if form!=1 and form!=2 else P,XX,YY); lb,nl=label(m)
            for z in range(1,min(nl,12)+1):
                q=lb==z
                if q.sum()<7 or q.sum()*4>.6*A: continue
                R=shapely.MultiPoint(np.c_[XX[q],YY[q]]).minimum_rotated_rectangle
                if R.geom_type!='Polygon': continue
                R=R.buffer(1.,join_style=2); R=R.minimum_rotated_rectangle; c=np.array(R.exterior.coords)[:4]; hh_=w[q]; tp=float(np.percentile(hh_,92)); md=float(np.percentile(hh_,45))
                if R.exterior.is_ccw is False: c=c[::-1]
                l1,l2=np.linalg.norm(c[1]-c[0]),np.linalg.norm(c[2]-c[1])
                if max(l1,l2)>4*min(l1,l2) or tp>140: continue
                if l1<l2: c=np.roll(c,-1,0)
                spir=tp-md>6; F_=2 if spir else 0; e_=md if spir else tp; tH=[4,4 if spir else 0,F_,ty+16*(0 if spir else 15) if ty<4 else 3,round(g0*20),round(e_*50),round(max(tp,e_+.3)*50)]+H[7:10]+co(c)+(co(c) if spir else [])
                if max(map(abs,tH))<=32767: C[k].append((1e5+A,tH)); ant['tårn']=ant.get('tårn',0)+1
        if g.get('name') and (A>700 or top>22): navn.append([g['name'],round(cx,1),round(cy,1),round(float(top),1),round(A)])
    ix=[]; ut=[]; n=0
    for (i,j),L in sorted(C.items()):
        L.sort(key=lambda q:-q[0]); v=np.array([x for _,H in L for x in H],np.int16); ix.append([round(XA+(i+.5)*CH),round(YA+(j+.5)*CH),len(L),n,len(v)]); ut.append(v); n+=len(v)
    np.concatenate(ut).tofile('s_hus.bin'); json.dump(ix,open('s_hus.json','w')); navn.sort(key=lambda q:-q[4]*q[3]); json.dump([q[:4] for q in navn[:420]],open('s_navn.json','w'),ensure_ascii=False); print('bygg',sum(v for a,v in ant.items() if a!='tårn'),ant,n*2/1e6,'MB',len(navn),[q[0] for q in navn[:25]])
def traer():
    from scipy.ndimage import maximum_filter, gaussian_filter, uniform_filter; import bakke_stor as b; from PIL import ImageDraw; D,O=data(); nd=np.clip(O-D,0,45); im=Image.new('L',(NX,NY),0); dr=ImageDraw.Draw(im)
    for p,h,t in b.flate(lambda t:'building' in t):
        if len(p)>3: dr.polygon([((a-XA)/2,(YA+BY-c)/2) for a,c in p],fill=1,outline=1)
    B=np.asarray(maximum_filter(np.asarray(im),3))>0; g=gaussian_filter(nd,.8); tett=uniform_filter((nd>4).astype(np.float32),25); fp=lambda r:np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r; t1=(g==maximum_filter(g,footprint=fp(2)))&(tett<.55); t2=(g==maximum_filter(g,footprint=fp(4)))&(tett>=.55); T=(t1|t2)&(nd>4.5)&~B&(D>.6); r,c=np.nonzero(T); x=XA+(c+.5)*2; y=YA+BY-(r+.5)*2; u=~inne_det(x,y); r,c,x,y=r[u],c[u],x[u],y[u]; h=np.clip(nd[r,c]*1.03,4.5,34); rng=np.random.default_rng(3); q=np.zeros((len(x),6),np.int16); s=3.8; q[:,0]=np.round((x+rng.uniform(-.6,.6,len(x)))*s); q[:,1]=np.round(-(y+rng.uniform(-.6,.6,len(x)))*s); q[:,2]=np.round(D[r,c]*70); q[:,3]=np.round(h*100); q[:,4]=np.round(np.where(tett[r,c]>=.55,np.clip(h*.27,2,5.2),np.clip(h*.24,1.4,4.6))*100); q=q[rng.permutation(len(q))]; q[:,:5].tofile('s_traer.bin'); print('trær',len(q),'høyeste',D[r,c].max())
def pakk():
    from scipy.ndimage import uniform_filter; import bakke_stor as b, shutil; from PIL import ImageDraw; D,O=data(); gx=XA+np.arange(BX//5+1)*5.; gy=YA+BY-np.arange(BY//5+1)*5.; x,y=np.meshgrid(gx,gy); h=np.round((pr(uniform_filter(D,3),x,y)+5)*100).clip(0,65535).astype(np.int32); d=np.diff(h,axis=1,prepend=0); d=np.diff(d,axis=0,prepend=0).astype(np.int16); v=d.astype('<i2').view(np.uint8).reshape(-1,2); np.r_[v[:,0],v[:,1]].tofile(U+'s_h.bin'); print('høydekart',h.shape)
    im=Image.new('L',(NX,NY),0); dr=ImageDraw.Draw(im)
    for p,hu,t in b.flate(lambda t:'building' in t):
        if len(p)>3: dr.polygon([((a-XA)/2,(YA+BY-c)/2) for a,c in p],fill=1)
    H=np.clip(O-D,0,126); H[H<2]=0; mx=lambda A:A.reshape(NY//2,2,NX//2,2); m2=np.sort(mx(H).transpose(0,2,1,3).reshape(NY//2,NX//2,4),-1)[...,2]; bb=mx(np.asarray(im)).sum((1,3))>1; Image.fromarray(np.where(bb,128,0).astype(np.uint8)|np.round(m2).clip(0,127).astype(np.uint8)).save(U+'s_hinder.png',optimize=True)
    json.dump(dict(x0=XA,y0=YA,bx=BX,by=BY,d=5,trs=3.8,sted=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'steder.json')))),open(U+'s_meta.json','w'),ensure_ascii=False)
    for f in ['s_hus.bin','s_hus.json','s_navn.json','s_traer.bin']+[f's_bakke{i}.jpg' for i in range(6)]: shutil.copy(f,U+f)
    os.system(f"ls -la {U}s_* | awk '{{print $5,$9}}'")
if __name__=='__main__': k=sys.argv[1]; bakke(int(sys.argv[2])) if k=='bakke' else globals()[k]()
