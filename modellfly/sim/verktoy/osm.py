"""Leser ut området fra Oslo.osm.pbf i samme form som osm.pkl (noder, veier, relasjoner)."""
import osmium, pickle, pyproj, time
t0=time.time(); tr=pyproj.Transformer.from_crs(25833,4326,always_xy=True); OX,OY=262952,6652842; X=(-8500,2700); Y=(-5300,1900)
q=[tr.transform(OX+a,OY+b) for a in X for b in Y]; lo0,lo1=min(p[0] for p in q),max(p[0] for p in q); la0,la1=min(p[1] for p in q),max(p[1] for p in q)
VT=('highway','building','landuse','leisure','natural','waterway','railway','amenity','area','surface','sport','name','height','building:levels','building:colour','roof:shape','tunnel','type','location','place','man_made','layer','bridge','tourism')
loc={}; N={}; W={}; R={}
for o in osmium.FileProcessor('oslo.pbf'):
    if o.is_node():
        l=o.location
        if lo0<=l.lon<=lo1 and la0<=l.lat<=la1:
            loc[o.id]=(l.lon,l.lat)
            if len(o.tags)>0: t={k.k:k.v for k in o.tags if k.k in VT}; 
            else: t=None
            if t: N[o.id]=(l.lon,l.lat,t)
    elif o.is_way():
        n=[r.ref for r in o.nodes]
        if any(i in loc for i in n): W[o.id]=(n,{k.k:k.v for k in o.tags if k.k in VT})
    elif o.is_relation():
        t={k.k:k.v for k in o.tags if k.k in VT}
        if t.get('type')=='multipolygon':
            m=[(x.type,x.ref,x.role) for x in o.members]; m=[('way' if a=='w' else a,b,c) for a,b,c in m]
            if any(a=='way' and b in W for a,b,c in m): R[o.id]=(m,t)
Nd={i:(a,b,N[i][2] if i in N else {}) for i,(a,b) in loc.items()}
pickle.dump((Nd,W,R),open('osm.pkl','wb')); print(len(Nd),len(W),len(R),'bygg',sum('building' in w[1] for w in W.values()),round(time.time()-t0),'s')
