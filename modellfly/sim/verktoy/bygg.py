"""Bygninger med tak tilpasset høydedata, og trær fra OSM pluss høydedata. Skriver bygg.bin/bygg.json og traer.bin."""
import pickle, json, numpy as np, trimesh, math, hashlib
from shapely.geometry import Polygon, MultiPolygon, Point; from shapely import prepared; from shapely.ops import unary_union
from scipy.ndimage import map_coordinates, maximum_filter, gaussian_filter
from PIL import Image, ImageDraw
from bakke import flate, P, Nd, W as Veier, OX, OY, X0, Y0
Z=np.load('hoyde.npz'); D,O=Z['D'],Z['O']; N=3240; bx,by=X0-OX,Y0-OY
def pr(A,x,y): return map_coordinates(A,[N-.5-(np.asarray(y,float)-by),np.asarray(x,float)-bx-.5],order=1,mode='nearest')
rng=np.random.default_rng(5); T={}   # flis -> lister
FARGE={0:[(222,205,170),(205,170,120),(214,196,176),(190,120,90),(200,190,176),(176,160,140),(228,214,190),(186,140,104),(160,165,150),(210,180,140)],1:[(150,82,62),(165,95,70),(176,120,84),(140,74,58),(186,150,110)],2:[(236,234,226),(232,222,190),(150,60,48),(120,136,146),(225,205,140),(110,120,100),(236,234,226)],3:[(170,170,168),(120,118,116),(205,200,192),(90,92,96),(180,150,120)],4:[(140,70,56),(200,196,186),(120,110,100),(90,96,90)],5:[(150,90,70),(170,160,150),(130,130,130)]}
TAK=[(120,62,48),(134,72,54),(72,72,74),(62,62,64),(96,92,88),(110,58,46)]; FLATT=[(84,84,84),(104,102,98),(70,72,74)]
def typ(g,h,A):
    b=g.get('building')
    if b in('garage','garages','shed','cabin','hut','greenhouse','service','roof','kiosk') or A<45 and h<4.5: return 4
    if b in('house','semidetached_house','detached','farm') or (b in('terrace','yes','kindergarten') and h<9): return 2
    if b in('office','commercial','retail','university','hospital','school','civic','sports_centre','hotel','dormitory'): return 3
    if b in('industrial','warehouse'): return 5
    return 0 if h>12.5 and rng.random()<.72 else 1
def legg(fl,V,Nn,UV,F,C,ty):
    q=T.setdefault(fl,[[],[],[],[],[],0]); q[0].append(V); q[1].append(Nn); q[2].append(UV); q[3].append(np.asarray(F)+q[5]); q[4].append(np.tile([*C,ty],(len(V),1))); q[5]+=len(V)
FOT=[]; ant={}; navn=[]
def tri(poly): v,f=trimesh.creation.triangulate_polygon(poly,engine='earcut'); return v,f
for p,hull,g in flate(lambda g:'building' in g and g.get('building')!='no' and g.get('location')!='underground'):
    try: poly=Polygon(p,[h for h in hull if len(h)>3]).buffer(0)
    except Exception: continue
    if poly.geom_type!='Polygon' or poly.area<6 or not(bx+4<poly.centroid.x<bx+N-4 and by+4<poly.centroid.y<by+N-4): continue
    poly=poly.simplify(.12); FOT.append(poly); A=poly.area; x0,y0,x1,y1=poly.bounds; s=max(.7,min(2.,(A/400)**.5))
    gx,gy=np.meshgrid(np.arange(x0,x1,s)+s/2,np.arange(y0,y1,s)+s/2); gx,gy=gx.ravel(),gy.ravel(); import shapely; inn=shapely.contains_xy(poly.buffer(-.4) if A>20 else poly,gx,gy)
    if inn.sum()<3: gx,gy=np.array([poly.representative_point().x]),np.array([poly.representative_point().y])
    else: gx,gy=gx[inn],gy[inn]
    h=pr(O,gx,gy); d=shapely.distance(poly.exterior,shapely.points(gx,gy)); rx,ry=np.array(poly.exterior.coords)[:-1].T; gr=pr(D,rx,ry); g0=gr.min(); top=np.percentile(h,96)-g0
    lv=g.get('building:levels','').split(';')[0]; lv=float(lv) if lv.replace('.','').isdigit() else None
    if top<2.2: top=2.6 if A<80 else (lv or 2)*3.1
    e=np.percentile(h[d<1.6],35)-g0 if (d<1.6).sum()>2 else top-.5; dm=max(d.max(),.5); W=None
    if lv and e<lv*2.2: e=min(top-.3,lv*2.8)
    top=min(top,np.percentile(h,70)-g0+max(2.5,dm*.9)); e=max(e,2.1,top-1.15*dm-.6); top=max(top,e+.25); ty=typ(g,top,A); r=poly.minimum_rotated_rectangle; rc=np.array(r.exterior.coords)[:4]; l1,l2=np.linalg.norm(rc[1]-rc[0]),np.linalg.norm(rc[2]-rc[1]); fyll=A/max(r.area,1)
    fl_=(int((poly.centroid.x-bx)//405),int((poly.centroid.y-by)//405)); C=g.get('building:colour',''); C=tuple(int(C[i:i+2],16) for i in(1,3,5)) if len(C)==7 and C[0]=='#' else FARGE[ty][rng.integers(len(FARGE[ty]))]; C=tuple(int(np.clip(c+rng.integers(-8,9),0,255)) for c in C)
    flatt=top-e<1.3 or (ty==3 and top-e<2.5) or g.get('roof:shape')=='flat'; tk=(FLATT if flatt else TAK); tk=tk[rng.integers(len(tk))]; tk=tuple(int(np.clip(c+rng.integers(-7,8),0,255)) for c in tk)
    kant=[np.array(poly.exterior.coords)]+[np.array(i.coords) for i in poly.interiors]; form='flatt' if flatt else 'valm'
    if not flatt and fyll>.95 and not poly.interiors:   # saltak eller valm etter hva høydene passer med
        a,b=(rc[1]-rc[0],rc[2]-rc[1]); L,B=(a,b) if l1>=l2 else (b,a); o=rc[0]; u=L/np.linalg.norm(L); w=B/np.linalg.norm(B); LL,BB=np.linalg.norm(L),np.linalg.norm(B)
        q=np.c_[gx,gy]-o; s_,t_=q@u,q@w; hs=e+(top-e)*(1-abs(t_/BB*2-1)); hv=e+(top-e)*np.minimum(1,np.minimum(1-abs(t_/BB*2-1),np.minimum(s_,LL-s_)/(BB/2)))
        form='sal' if ((h-g0-hs)**2).mean()<=((h-g0-hv)**2).mean()*1.1 else 'valmr'
    base=g0-1.5; ant[form]=ant.get(form,0)+1; U0=rng.integers(0,50)
    # vegger
    eave=(lambda x,y:e) if form!='sal' else (lambda x,y:e+(top-e)*(1-abs(((np.array([x,y])-o)@w)/BB*2-1)))
    def vegg(k,z_lo,z_hi,ccw):
        V=[];Nn=[];UV=[];F=[]; u_=0.
        for a,b in zip(k[:-1],k[1:]):
            l=np.linalg.norm(b-a)
            if l<.05: continue
            n=np.array([(b-a)[1],-(b-a)[0]])/l*(1 if ccw else -1); m=len(V); ha,hb=z_hi(*a),z_hi(*b); nb=max(1,round(l/3.1)) if l>2.2 else 0; du=nb if nb else 0
            mid=(a+b)/2; hm=z_hi(*mid); P5=[(a,z_lo,0),(b,z_lo,1),(b,g0+hb,1),(a,g0+ha,0)]
            if hm>max(ha,hb)+.3: P5.insert(3,(mid,g0+hm,.5))
            for (q_,z_,f_) in P5: V.append((q_[0],q_[1],z_)); Nn.append((n[0],n[1],0)); UV.append((U0+u_+f_*du,z_-g0))
            F+= [(m,m+i,m+i+1) if ccw else (m,m+i+1,m+i) for i in range(1,len(P5)-1)]; u_+=du
        return V,Nn,UV,F
    er=[k if Polygon(k).exterior.is_ccw else k[::-1] for k in kant]; par=.5 if flatt and ty!=4 else 0.
    for j,k in enumerate(er):
        V,Nn,UV,F=vegg(k if j==0 else k[::-1],base,(lambda x,y:e+par) if form!='sal' else eave,True)
        et_=3.25 if ty==0 else 2.85 if ty<=2 else 3.5; nE=int(np.clip((e+par-(.9 if ty==0 else .55))/et_+.12,0,15))
        if V: legg(fl_,np.array(V),np.array(Nn),np.array(UV),F,C,ty+16*nE)   # hele etasjer kodes sammen med typen, så ingen vinduer kuttes av taket
    # tak, v-koordinat < 0 merker tak
    if form=='flatt': v,f=tri(poly); legg(fl_,np.c_[v,np.full(len(v),g0+e+.02)],np.tile([0,0,1],(len(v),1)),np.c_[v[:,0]%64,np.full(len(v),0)],f,tk,8+(0 if A<120 else 1))
    elif form in('sal','valmr'):
        ut=.35; H=lambda s,t,z:(o[0]+u[0]*s+w[0]*t,o[1]+u[1]*s+w[1]*t,g0+z); m=BB/2; sl=(top-e)/m; ed=e-ut*sl; hp=0 if form=='sal' else min(m,LL/2-.1); a_=-ut; b_=LL+ut; R1,R2=(a_ if form=='sal' else hp),(b_ if form=='sal' else LL-hp)
        Q=[[H(a_,-ut,ed),H(b_,-ut,ed),H(R2,m,top),H(R1,m,top)],[H(b_,BB+ut,ed),H(a_,BB+ut,ed),H(R1,m,top),H(R2,m,top)]]
        if form!='sal': Q+=[[H(b_,-ut,ed),H(b_,BB+ut,ed),H(R2,m,top)],[H(a_,BB+ut,ed),H(a_,-ut,ed),H(R1,m,top)]]
        for q in Q:
            q=np.array(q); n=np.cross(q[1]-q[0],q[2]-q[0]); n/=np.linalg.norm(n); 
            if n[2]<0: q=q[::-1]; n=-n
            legg(fl_,q,np.tile(n,(len(q),1)),np.c_[np.linalg.norm(q[:,:2]-q[0,:2],axis=1),(q[:,2]-g0)],[(0,i,i+1) for i in range(1,len(q)-1)],tk,10)
    else:   # valm/mansard for vilkårlig grunnplan: innrykket flate på mønehøyde
        inn=lambda d_: poly.buffer(-d_,join_style=2,mitre_limit=3).intersection(poly.buffer(-d_*.6))
        d2=min(dm*.92,(top-e)/.75); inn_=inn(d2)
        for _ in range(6):
            if not inn_.is_empty and inn_.area>.5: break
            d2*=.8; inn_=inn(d2)
        G=[q for q in (inn_.geoms if hasattr(inn_,'geoms') else [inn_]) if q.geom_type=='Polygon' and q.area>.3]
        for q in G: v,f=tri(q); legg(fl_,np.c_[v,np.full(len(v),g0+top)],np.tile([0,0,1],(len(v),1)),np.c_[v[:,0]%64,np.zeros(len(v))],f,tk,9)
        ri=poly.difference(unary_union(G)) if G else poly
        for q in (ri.geoms if ri.geom_type=='MultiPolygon' else [ri]):
            if q.geom_type!='Polygon' or q.area<.2: continue
            v,f=tri(q); z=np.where(shapely.distance(poly.boundary,shapely.points(v))<d2*.5,e,top)+g0; t=np.c_[v,z][f]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); l=np.linalg.norm(n,axis=1); ok=l>1e-6; t,n=t[ok],n[ok]/l[ok][:,None]; n[n[:,2]<0]*=-1
            legg(fl_,t.reshape(-1,3),np.repeat(n,3,0),np.c_[(t.reshape(-1,3)[:,0]+t.reshape(-1,3)[:,1])%64,t.reshape(-1,3)[:,2]-g0],np.arange(len(t)*3).reshape(-1,3),tk,10)
    if g.get('name') : navn.append([g['name'],round(poly.centroid.x,1),round(poly.centroid.y,1),round(float(top),1)])
print('bygg',len(FOT),ant,'hjørner',sum(q[5] for q in T.values()))
# detaljer nær bakken: lykter, benker, flaggstenger, hekker, gjerder og murer fra OSM. Type 12 = glatt, 13 = hekk, 14 = netting, 15 = mur
def boks(cx,cy,z0,z1,lx,ly,a,C,ty=12):
    c_,s__=math.cos(a),math.sin(a); H=np.array([(-lx,-ly),(lx,-ly),(lx,ly),(-lx,ly)])/2; H=np.c_[cx+H[:,0]*c_-H[:,1]*s__,cy+H[:,0]*s__+H[:,1]*c_]; V=[];Nn=[];F=[]
    for i in range(4):
        p,q=H[i],H[(i+1)%4]; d=q-p; l=np.linalg.norm(d); m=len(V); V+=[(*p,z0),(*q,z0),(*q,z1),(*p,z1)]; Nn+=[(d[1]/l,-d[0]/l,0)]*4; F+=[(m,m+1,m+2),(m,m+2,m+3)]
    m=len(V); V+=[(*p,z1) for p in H]; Nn+=[(0,0,1)]*4; F+=[(m,m+1,m+2),(m,m+2,m+3)]; V=np.array(V,float)
    legg((int((cx-bx)//405),int((cy-by)//405),1),V,np.array(Nn,float),np.c_[(V[:,0]+V[:,1])%600,V[:,2]-z0],F,C,ty)
def inne(x,y): return bx+4<x<bx+N-4 and by+4<y<by+N-4
nd={}
for i,(lo,la,t) in Nd.items():
    if i not in P or not inne(*P[i]): continue
    x,y=P[i]; k=t.get('highway') or t.get('man_made') or t.get('amenity') or t.get('leisure'); z=float(pr(D,[x],[y])[0]); a=(int(i)*37%628)/100
    if k=='street_lamp': boks(x,y,z-.3,z+5.6,.13,.13,a,(86,90,92)); boks(x,y,z+5.6,z+5.75,.75,.26,a,(58,60,62))
    elif k=='flagpole': boks(x,y,z-.3,z+8.5,.11,.11,a,(236,236,234))
    elif k=='bench':
        a=math.radians(90-float(t['direction'])) if t.get('direction','').isdigit() else a; boks(x,y,z+.40,z+.46,.45,1.6,a,(128,92,58)); boks(x-.2*math.cos(a),y-.2*math.sin(a),z+.52,z+.88,.05,1.6,a,(128,92,58)); [boks(x+q*-math.sin(a),y+q*math.cos(a),z-.1,z+.40,.4,.07,a,(52,54,56)) for q in(-.6,.6)]
    elif k=='picnic_table': boks(x,y,z+.70,z+.76,.75,1.7,a,(140,104,68)); [boks(x+q*math.cos(a),y+q*math.sin(a),z+.42,z+.47,.26,1.7,a,(140,104,68)) for q in(-.68,.68)]; boks(x,y,z-.1,z+.70,.5,.1,a,(110,82,54))
    elif k=='waste_basket': boks(x,y,z-.1,z+.85,.42,.42,a,(60,84,62))
    else: continue
    nd[k]=nd.get(k,0)+1
def langs(k,h,b,C,ty,steg=5.):
    for p,q in zip(k[:-1],k[1:]):
        p,q=np.array(p),np.array(q); l=np.linalg.norm(q-p)
        if l<.3: continue
        m=max(1,round(l/steg)); a=math.atan2(*(q-p)[::-1])
        for j in range(m):
            u=p+(q-p)*(j/m); v=p+(q-p)*((j+1)/m)
            if not inne(*u) or not inne(*v): continue
            zu,zv=pr(D,[u[0],v[0]],[u[1],v[1]])
            if ty==14:
                n=np.array([-(q-p)[1],(q-p)[0]])/l; s0=(j/m)*l; V=np.array([(*u,zu),(*v,zv),(*v,zv+h),(*u,zu+h)]); legg((int((u[0]-bx)//405),int((u[1]-by)//405),1),V,np.tile([*n,0],(4,1)),np.array([(s0%300,0),(s0%300+l/m,0),(s0%300+l/m,h),(s0%300,h)]),[(0,1,2),(0,2,3)],C,14); boks(*u,zu-.2,zu+h+.04,.07,.07,a,(96,100,100))
            else: c=(u+v)/2; boks(*c,min(zu,zv)-.3,max(zu,zv)+h,l/m+(.25 if ty==13 else .02),b,a,C,ty)
for w,(n,g) in Veier.items():
    k=[P[i] for i in n if i in P]; t=g.get('barrier'); h=g.get('height','').replace(' m','').replace(',','.'); h=float(h) if h.replace('.','').isdigit() else None
    if len(k)<2 or g.get('location')=='underground': continue
    if t=='hedge': langs(k,min(h or 1.4,3.),.8,(62,86,38),13,4.)
    elif t=='fence': ('wood' in g.get('fence_type','') and langs(k,min(h or 1.1,2.5),.05,(150,132,108),12)) or 'wood' in g.get('fence_type','') or langs(k,min(h or 1.3,6.),0,(112,118,116),14)
    elif t=='wall': langs(k,min(h or .8,3.),.35,(148,144,136),15)
    else: continue
    nd[t]=nd.get(t,0)+1
print('detaljer',nd)
B=b''; M=[]
for fl,q in sorted(T.items(),key=lambda a:(len(a[0]),a[0])):
    i,j=fl[:2]
    V,Nn,UV,F,C=[np.concatenate(k) for k in q[:5]]; n=len(V); cx,cy=bx+i*405+202.5,by+j*405+202.5; z0=float(V[:,2].min()); assert np.abs(V[:,:2]-[cx,cy]).max()<655,(i,j)
    # orienter trekantene etter normalen
    t=V[F]; fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); sn=(fn*Nn[F[:,0]]).sum(1)<0; F[sn]=F[sn][:,::-1]
    a=np.zeros((n,4),np.int16); a[:,0]=np.round((V[:,0]-cx)*50); a[:,1]=np.round((V[:,2]-z0)*50); a[:,2]=np.round(-(V[:,1]-cy)*50); nn=np.zeros((n,4),np.int8); nn[:,0]=Nn[:,0]*127; nn[:,1]=Nn[:,2]*127; nn[:,2]=-Nn[:,1]*127; uv=np.round(UV*50).clip(-32768,32767).astype(np.int16); c=C.astype(np.uint8); f=F.astype(np.uint32)
    M.append([round(cx,1),round(z0,3),round(-cy,1),n,f.size,len(B),len(fl)-2]); B+=a.tobytes()+nn.tobytes()+uv.tobytes()+c.tobytes()+f.tobytes()
open('bygg.bin','wb').write(B); json.dump(M,open('bygg.json','w')); print(len(B)/1e6,'MB',len(M),'fliser')
# trær
im=Image.new('L',(N,N),0); dr=ImageDraw.Draw(im); px=lambda k:[(x-bx,by+N-y) for x,y in k]
for q in FOT: dr.polygon(px(q.buffer(1.3).exterior.coords),fill=255)
H=np.where(np.asarray(im)>0,0,O-D); H[(H<2.6)|(H>38)]=0; Hs=gaussian_filter(H,1.1); TR=[]; tatt=np.zeros((N,N),bool)
def sett(x,y,h,r,kilde):
    TR.append((x,y,float(pr(D,[x],[y])[0]),h,r,kilde)); i,j=int(by+N-y),int(x-bx); R=max(2,int(r*1.15)); yy,xx=np.ogrid[-R:R+1,-R:R+1]; a=tatt[max(0,i-R):i+R+1,max(0,j-R):j+R+1]; m=(yy**2+xx**2<=R*R)[:a.shape[0],:a.shape[1]]; a|=m
for i,(lo,la,t) in Nd.items():
    if t.get('natural')=='tree':
        x,y=P[i]
        if not(bx+3<x<bx+N-3 and by+3<y<by+N-3): continue
        a,b=int(by+N-y),int(x-bx); h=float(H[max(0,a-2):a+3,max(0,b-2):b+3].max()); h=h if h>2.6 else float(rng.uniform(4,7)); sett(x,y,h,float(np.clip(h*.27*rng.uniform(.85,1.2),1.1,6.5)),1)
k=maximum_filter(Hs,7)==Hs; ii,jj=np.nonzero(k&(Hs>2.2)); o_=np.argsort(-Hs[ii,jj])
for a,b in zip(ii[o_],jj[o_]):
    if tatt[a,b]: continue
    h=float(H[max(0,a-1):a+2,max(0,b-1):b+2].max()); sett(b+bx+.5,by+N-a-.5,h,float(np.clip(h*.27*rng.uniform(.85,1.2),1.1,6.)),0)
TR=np.array(TR,np.float32); np.save('traer.npy',TR); print('trær',len(TR),np.percentile(TR[:,3],[10,50,90,99])); json.dump(navn,open('navn.json','w'))
