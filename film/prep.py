import numpy as np,json,os,subprocess,sys
sys.path.insert(0,'film')
from concurrent.futures import ThreadPoolExecutor
def load(n):
    fp=f'film/sim/{n}.fr';d=np.memmap(fp,np.int32,'r',shape=(os.path.getsize(fp)//4,));i=0;F=[]
    while i<len(d):
        k=int(d[i])
        if k<0:return F,np.fromfile(fp,np.uint8,offset=(i+2)*4)[:int(d[i+1])]
        F.append(np.array(d[i+1:i+1+8*k]).reshape(k,8));i+=1+8*k
for n in('classic','optimal'):
    F,fate=load(n);last={};want=set(np.where((fate==2)|(fate==3))[0].tolist());tr={}
    w=np.zeros(len(fate),bool);w[list(want)]=True
    for f,r in enumerate(F):
        m=w[r[:,7]];x=r.view(np.float32)[m,:6]
        for i,p in zip(r[m,7].tolist(),x):tr.setdefault(i,[]).append((f,*p.tolist()))
    H=[];T=[]
    for i,q in tr.items():
        f,x,y,z,a,b,c=q[-1]
        if f>=len(F)-1:continue
        H.append((f+1,x+a/96,y+b/96,z+c/96,(a*a+b*b+c*c)**.5))
        q=np.array(q)[:,:4]
        T.append(q)
    H=np.array(H,np.float32);np.save(f'film/sim/{n}.hits.npy',H);print(n,'hits',len(H),'mL',len(H)*.0016**3*1e6,'impact speed median',np.median(H[:,4]),'by t',np.histogram(H[:,0],8)[0])
    sel=[t for t in T if len(t)>12];np.save(f'film/sim/{n}.tracks.npy',np.array(sel,object),allow_pickle=True);print(' tracks',len(sel))
print('particle ids',len(fate))
L=[json.loads(l) for l in open('results/search.jsonl')];print('search rows',len(L),L[0].keys());os.makedirs('film/sim/grid',exist_ok=True);os.makedirs('film/sim/morph',exist_ok=True)
json.dump([dict(J=r['J'],cfg=r['cfg']) for r in L],open('film/grid.json','w'))
def g(a):
    i,c=a;subprocess.run(['nice','solver/fmesh',f'out=film/sim/grid/{i}','res=6']+[f'{k}={v}' for k,v in c.items()],capture_output=True)
with ThreadPoolExecutor(4) as e:list(e.map(g,[(i,r['cfg']) for i,r in enumerate(L)]))
D=json.load(open('film/designs.json'));A=dict(D['classic']);B=D['optimal'];NM=48
def m(i):
    t=i/(NM-1);t=t*t*(3-2*t);c={k:A[k]+(B[k]-A[k])*t for k in B};subprocess.run(['nice','solver/fmesh',f'out=film/sim/morph/{i}','res=2.4']+[f'{k}={v}' for k,v in c.items()],capture_output=True)
with ThreadPoolExecutor(2) as e:list(e.map(m,range(NM)))
print(len(os.listdir('film/sim/grid')),len(os.listdir('film/sim/morph')),sum(os.path.getsize('film/sim/grid/'+f) for f in os.listdir('film/sim/grid'))/1e6)
