import sys; sys.path.insert(0,'.'); from yf23_hale import *; M=sys.argv[1]; L=lambda n,m: m.copy().apply_translation((-585,0,0)).export(f"{M}/{n}.stl"); cc=trimesh.util.concatenate
ytre=U(y.ytre(haler=False),y.kappe(1)); unna=U(y.kanal(1),y.stralerør(1.2),S((436,0,1.5),(476,0,1.5),18.9),S((445,18,1.5),(445,190,1.5),2.2))
hb=fri_hale(1,20,.8,2.5); hb=max(hb.split(only_watertight=False),key=lambda m:abs(m.volume)); A0=y.hale(1,0,0.)
p0,u=y.akse(1); n=np.array([0,-u[2],u[1]]); 
def areal(m): 
    from shapely.geometry import Polygon; from shapely.ops import unary_union
    q=np.stack([m.vertices[:,0],(m.vertices-p0)@u],-1)[m.faces]; v,w=q[:,1]-q[:,0],q[:,2]-q[:,0]; a=np.abs(v[:,0]*w[:,1]-v[:,1]*w[:,0])/2; return a.sum()/2
print("areal igjen %.3f"%(areal(hb)/areal(A0)),"tett",hb.is_watertight)
for a in (-20,-10,0,10,20):
    P=deler(a); f=feil(P,ytre,unna); h=drei(hb,1,a); q=I(h,ytre); print(a,"kollisjon hale/kropp",round(rom_(q),1),"mek",{k:v for k,v in f.items() if sum(v)>.5},"stang %.2f mm"%np.linalg.norm(P["_ender"][0]-P["_ender"][1]))
k=y.skall(); k=max(k.split(only_watertight=False),key=lambda q:q.area); ringflap=[y.flapkutt(s,.6) for s in (1,-1)]; k=D(k,*ringflap); L("h_kropp",k); h=y.hoved(); L("h_flaps",cc([I(h,y.flapkutt(s)) for s in (1,-1)])); L("h_ror",y.stralerør(.3))
hl=lambda sd,a: speil(drei(hb,1,a),sd)
for n_,(a,b) in dict(noytral=(0,0),opp=(20,20),ned=(-20,-20),gir=(20,-20)).items(): L("h_hale_"+n_,cc([hl(1,a),hl(-1,b)]))
for a in (0,20):
    P=deler(a)
    for q in ("aksling","lager","arm","servo","servoarm","stang"): L(f"h_{q}{a}",P[q])
    L(f"h_enkelt{a}",hl(1,a))
L("h_enkelt-20",hl(1,-20))
