import subprocess, sys, time, numpy as np, pyproj
from concurrent.futures import ThreadPoolExecutor
LON=(10.738,10.792); LAT=(59.9245,59.9515)
tr=pyproj.Transformer.from_crs(4326,25833,always_xy=True)
xs,ys=zip(*[tr.transform(a,b) for a in LON for b in LAT]); X0,X1,Y0,Y1=int(min(xs))-20,int(max(xs))+20,int(min(ys))-20,int(max(ys))+20
print("utm33",X0,X1,Y0,Y1,X1-X0,Y1-Y0)
J=[]
n=1000
for lag,url,cov in (("dtm","https://wcs.geonorge.no/skwms1/wcs.hoyde-dtm-nhm-25833","nhm_dtm_topo_25833"),("dom","https://wcs.geonorge.no/skwms1/wcs.hoyde-dom-nhm-25833","nhm_dom_topo_25833")):
    for x in range(X0,X1,n):
        for y in range(Y0,Y1,n):
            J.append((f"h/{lag}_{x}_{y}.tif",f"{url}?service=WCS&version=1.0.0&request=GetCoverage&coverage={cov}&CRS=EPSG:25833&BBOX={x},{y},{x+n},{y+n}&WIDTH={n}&HEIGHT={n}&FORMAT=GeoTIFF"))
def f(j):
    for k in range(4):
        r=subprocess.run(["curl","-s","-m","100","-o",j[0],"-w","%{http_code} %{size_download} %{content_type}",j[1]],capture_output=True,text=True).stdout
        if r.startswith("200") and "xml" not in r and int(r.split()[1])>10000: return j[0],r
        time.sleep(3)
    return j[0],"FEIL "+r
O=[]
a=np.linspace(*LON,6); b=np.linspace(*LAT,6)
for i in range(5):
    for k in range(5): O.append((f"osm/{i}_{k}.xml","https://api.openstreetmap.org/api/0.6/map?bbox=%.5f,%.5f,%.5f,%.5f"%(a[i],b[k],a[i+1],b[k+1])))
with ThreadPoolExecutor(4) as p, ThreadPoolExecutor(2) as q:
    A=p.map(f,J); B=q.map(f,O)
    for r in A: print(*r,flush=True)
    for r in B: print(*r,flush=True)
