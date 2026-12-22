import numpy as np,sys
sys.path.insert(0,'film')
from prep_load import load
F,fate=load('classic');want=np.zeros(len(fate),bool);want[(fate==2)|(fate==3)]=True;tr={}
for f,r in enumerate(F):
    m=want[r[:,7]]
    for i,p in zip(r[m,7].tolist(),r.view(np.float32)[m,:6]):tr.setdefault(i,[]).append((f,*p.tolist()))
R=[]
for i,q in tr.items():
    q=np.array(q);
    if q[-1,0]>=len(F)-1 or len(q)<8:continue
    a=np.diff(q[:,4:7],axis=0)*96+np.array([0,0,9.81]);ok=np.linalg.norm(a,axis=1)<2.5;k=len(ok)
    while k>0 and ok[k-1]:k-=1
    s=q[k:]
    if len(s)>10:R.append((len(s),i,s))
R.sort(key=lambda r:-r[0])
for n,i,s in R[:14]:print(i,n,'frames',(n/96).__round__(3),'s start',s[0,1:4].round(3),'end',s[-1,1:4].round(3),'v',np.linalg.norm(s[-1,4:7]).round(2))
import pickle;pickle.dump({i:s for n,i,s in R},open('film/sim/flights.pkl','wb'));print(len(R))
