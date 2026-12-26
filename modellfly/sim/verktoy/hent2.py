import subprocess, os, time, numpy as np
a=np.linspace(10.738,10.792,6); b=np.linspace(59.9245,59.9515,6)
for i in range(5):
    for k in range(5):
        f=f"osm/{i}_{k}.xml"
        if os.path.exists(f) and open(f,'rb').read()[-8:].strip().endswith(b"</osm>"): continue
        for t in range(3):
            r=subprocess.run(["curl","-s","-m","60","-o",f,"-w","%{http_code}","https://api.openstreetmap.org/api/0.6/map?bbox=%.5f,%.5f,%.5f,%.5f"%(a[i],b[k],a[i+1],b[k+1])],capture_output=True,text=True).stdout
            if r=="200": break
            time.sleep(5)
        print(f,r,flush=True); time.sleep(1)
