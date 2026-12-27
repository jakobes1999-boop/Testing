"""Høydedata (2 m) for Oslo vest og sentrum. Rute i lokale koordinater: x -8400..2600, y -5200..1800 om Voldsløkka."""
import subprocess, time, os; from concurrent.futures import ThreadPoolExecutor
OX,OY=262952,6652842; X0,Y0,NX,NY=OX-8400,OY-5200,11000,7000; J=[]
for lag in ("dtm","dom"):
    for x in range(X0,X0+NX,1000):
        for y in range(Y0,Y0+NY,1000): J.append((f"h/{lag}_{x}_{y}.tif",f"https://wcs.geonorge.no/skwms1/wcs.hoyde-{lag}-nhm-25833?service=WCS&version=1.0.0&request=GetCoverage&coverage=nhm_{lag}_topo_25833&CRS=EPSG:25833&BBOX={x},{y},{x+1000},{y+1000}&WIDTH=500&HEIGHT=500&FORMAT=GeoTIFF"))
def f(j):
    if os.path.exists(j[0]) and os.path.getsize(j[0])>10000: return j[0],"har"
    for k in range(4):
        r=subprocess.run(["curl","-s","-m","100","-o",j[0],"-w","%{http_code} %{size_download} %{content_type}",j[1]],capture_output=True,text=True).stdout
        if r.startswith("200") and "xml" not in r and int(r.split()[1])>10000: return j[0],r
        time.sleep(3)
    return j[0],"FEIL "+r
with ThreadPoolExecutor(4) as p:
    for r in p.map(f,J): print(*r,flush=True)
print("FERDIG")
