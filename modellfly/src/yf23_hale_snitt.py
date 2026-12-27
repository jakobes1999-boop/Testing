import sys; sys.path.insert(0,'.'); from yf23_hale import *; M=sys.argv[1]
k=y.skall(); k=max(k.split(only_watertight=False),key=lambda q:q.area); B=lambda x0,x1,y0,y1,z0,z1: trimesh.creation.box(bounds=((x0,y0,z0),(x1,y1,z1)))
P=deler(0); st,ht=P["_ender"]; k=I(k,B(330,710,-110,120,-60,4.)); 
opp=lambda pts,w: trimesh.convex.convex_hull(np.array([q+[i*w,j*w,z] for q in pts for i in (1,-1) for j in (1,-1) for z in (-w,40)]))
lomme=[B(388,412,38.8,57.5,-4.,40), opp([st+[-4,0,0],st+[6,0,0]],2.2), opp([st,ht],1.6), opp([P["arm"].vertices[P["arm"].vertices[:,2].argmin()],P["arm"].center_mass],4.2), opp([y.akse(1)[0]-y.akse(1)[1]*14,y.akse(1)[0]],3.6)]
print("start",k.volume,k.bounds.round(0).tolist())
for q in lomme:
    q.fix_normals(); q=D(q,y.stralerør(1.2)); print(round(q.volume), q.bounds.round(0).tolist()); k=D(k,q); print("  igjen",round(k.volume))
k=D(k,y.flapkutt(1,.6)); print("etter flaps",round(k.volume)); k=D(k,y.flapkutt(-1,.6)); print(round(k.volume),k.bounds.round(0).tolist(),k.is_watertight,k.body_count); k.apply_translation((-585,0,0)); k.export(M+"/h_snitt.stl")
