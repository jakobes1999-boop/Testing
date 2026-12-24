"""Overslag: innløpsform og startlengde for KORP mini."""
import numpy as np, fremdrift as f
A=f.areal(30,13)
# K_tot = kanal/vifte 0.15 + leppetap*(viftareal/innlop)^2
for navn,KL in(("skarp kant",.9),("avrundet kant",.15)):
  for ut in(.85,1.0):
    print(navn,"utlop",ut,{ai:[round(f.vifte(110,v,ut,A,K=.15+KL/ai**2)) for v in(0,10)] for ai in(.8,1.0,1.2,1.5)})
def start(CLmax,mu,m=.235,mt=.045,S=.1058,Tf=.9,CD=.09,CL=.25):
  Vr=1.15*np.sqrt(2*m*9.81/(1.225*S*CLmax)); v=0;s=0;dt=.005;t=0
  while v<Vr and t<30:
    q=.5*1.225*v*v; T=Tf*f.vifte(110,v,.9,A,K=.3)/1000*9.81; a=(T-q*S*CD-mu*(max(m*9.81-q*S*CL,0)+mt*9.81))/(m+mt); v+=a*dt; s+=v*dt; t+=dt
  return round(Vr,1),round(s,1)
for mu,n in((.05,"asfalt"),(.25,"kort gress"),(.45,"hoyere gress")):
  print(n,"uten flaps",start(.8,mu),"med flaps",start(1.0,mu,CD=.13,CL=.45))
