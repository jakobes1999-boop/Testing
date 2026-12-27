"""Bakkedekke som vektkart. nær: 0,2 m/px over Voldsløkka, fjern: 0,8 m/px over hele kartet."""
import pickle, numpy as np, pyproj, json; from PIL import Image, ImageDraw
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union, polygonize
OX,OY=262952,6652842; X0,Y0=261823,6650460; NN=3240; tr=pyproj.Transformer.from_crs(4326,25833,always_xy=True)
Nd,W,R=pickle.load(open('osm.pkl','rb')); ids=list(Nd); q=np.array([Nd[i][:2] for i in ids]); ex,ny=tr.transform(q[:,0],q[:,1]); P={i:(a-OX,b-OY) for i,a,b in zip(ids,ex,ny)}
def ring(n): return [P[i] for i in n if i in P]
def flate(t):   # alle polygoner som passer: veier + relasjoner
    for k,(n,g) in W.items():
        if n[0]==n[-1] and len(n)>3 and t(g): yield ring(n),[],g
    for k,(m,g) in R.items():
        if g.get('type')=='multipolygon' and t(g):
            o=[ring(W[r][0]) for ty,r,ro in m if ty=='way' and r in W and ro!='inner']; i=[ring(W[r][0]) for ty,r,ro in m if ty=='way' and r in W and ro=='inner']
            o=list(polygonize(unary_union([LineString(a) for a in o if len(a)>1]))) if o else []; i=list(polygonize(unary_union([LineString(a) for a in i if len(a)>1]))) if i else []
            for a in o: yield list(a.exterior.coords),[list(b.exterior.coords) for b in i if a.contains(b.representative_point())],g
BR=dict(motorway=14,trunk=12,trunk_link=6,primary=10,secondary=9,tertiary=8,unclassified=6.5,residential=6.5,living_street=5.5,service=4,pedestrian=6,footway=2.4,cycleway=2.6,path=1.3,steps=2.2,track=2.6,platform=3)
GR=('gravel','fine_gravel','compacted','unpaved','ground','dirt','pebblestone'); PV=('paving_stones','sett','concrete','cobblestone','concrete:plates')
def tegn(x0,y0,B,px,ss=2):
    n=px*ss; s=n/B; K=[Image.new('L',(n,n),0) for _ in range(7)]; D=[ImageDraw.Draw(k) for k in K]; T=lambda p:[((a-x0)*s,(y0+B-b)*s) for a,b in p]
    def poly(i,p,h=(),andre=True,v=255):
        if len(p)<3: return
        for j in range(7):
            if j==i or andre: D[j].polygon(T(p),fill=v if j==i else 0)
    def linje(i,p,w):
        if len(p)<2: return
        for j in range(7): D[j].line(T(p),fill=255 if j==i else 0,width=max(1,round(w*s)),joint='curve'); [D[j].ellipse([a-w*s/2,b-w*s/2,a+w*s/2,b+w*s/2],fill=255 if j==i else 0) for a,b in (T(p)[0],T(p)[-1])]
    # 0 asfalt 1 belegning 2 grus 3 klippet gress 4 kunstgress 5 vann 6 sand/rød grus
    def f(i,t):
        for p,h,g in flate(t): poly(i,p); [D[i].polygon(T(q),fill=0) for q in h if len(q)>2]
    f(0,lambda g:g.get('amenity')=='parking' or g.get('landuse') in('industrial','commercial','retail','railway'))
    f(3,lambda g:g.get('landuse') in('recreation_ground',)); f(2,lambda g:g.get('leisure')=='playground'); 
    f(3,lambda g:g.get('landuse') in('grass','village_green','flowerbed') or g.get('leisure')=='garden')
    f(5,lambda g:g.get('natural')=='water' or g.get('waterway')=='riverbank'); 
    for k,(n,g) in W.items():
        if g.get('waterway') in('river','stream') and g.get('tunnel') in (None,'no') and len(n)>1: linje(5,ring(n),9 if g['waterway']=='river' else 1.5)
        if g.get('railway') in('rail','subway','light_rail') and g.get('tunnel') in (None,'no') and len(n)>1: linje(2,ring(n),4.5)
    f(1,lambda g:g.get('man_made') in('pier','quay','breakwater')); f(1,lambda g:'highway' in g and g.get('area')=='yes')
    for k,(n,g) in W.items():
        if g.get('man_made')=='pier' and n[0]!=n[-1] and len(n)>1: linje(1,ring(n),3.5)
    L=[(BR[g['highway']],ring(n),g) for k,(n,g) in W.items() if g.get('highway') in BR and g.get('tunnel') in (None,'no') and g.get('area')!='yes' and len(n)>1]
    for w,p,g in sorted(L,key=lambda q:q[0]):
        su=g.get('surface',''); i=2 if su in GR or (not su and g['highway'] in('path','track')) else 1 if su in PV else 0
        if g.get('width','').replace('.','').isdigit(): w=float(g['width'])
        linje(i,p,w)
    f(4,lambda g:g.get('leisure')=='pitch' and g.get('surface')=='artificial_turf'); f(6,lambda g:g.get('leisure')=='pitch' and g.get('surface') in('clay','sand')); f(3,lambda g:g.get('leisure')=='pitch' and g.get('surface') in('grass',)); f(0,lambda g:g.get('leisure')=='pitch' and g.get('surface') in('asphalt','tartan','concrete',None) and g.get('sport') in('basketball','skateboard','multi'))
    K=[np.asarray(k.resize((px,px),Image.BOX)) for k in K]
    A=np.stack([K[0],K[1],K[2]],-1); Bm=np.stack([K[3],K[4],np.maximum(K[5]//2, (K[6]//2+128)*(K[6]>8))],-1); return A,Bm
if __name__=="__main__":
  exec("""
lys=np.load('lys.npz')
for navn,x0,y0,B,px in (('naer',-410.,-410.,820.,4096),('fjern',X0-OX,Y0-OY,3240.,4096)):
    A,Bm=tegn(x0,y0,B,px); Image.fromarray(A.astype(np.uint8)).save(f'{navn}_a.png'); Image.fromarray(Bm.astype(np.uint8)).save(f'{navn}_b.png'); print(navn,A.mean((0,1)),Bm.mean((0,1)))
Image.fromarray(np.stack([lys['sk'],lys['ao'],lys['ao']*0],-1)).save('lys.png')
bn=[]
for p,h,g in flate(lambda g:g.get('leisure')=='pitch'):
    r=Polygon(p).minimum_rotated_rectangle; bn.append([[[round(a,2) for a in q] for q in list(r.exterior.coords)[:4]],g.get('sport','').split(';')[0],g.get('surface',''),g.get('name','')])
json.dump(bn,open('baner.json','w')); pickle.dump(P,open('P.pkl','wb')); print(len(bn),'baner')
""")
