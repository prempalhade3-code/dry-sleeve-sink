"""Latin-hypercube exploration then CMA-ES refinement. Every design is simulated for three statures."""
import os, numpy as np, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
VARS=dict(Ho=(.02,.20),reach=(.11,.26),alpha=(-15,55),d=(.008,.020),b=(.14,.21),D=(.10,.20),p=(1.5,5),q=(1.6,6),yd=(-.5,.6),lip=(0,.08),fd=(0,.05),n=(2,5))
K=list(VARS);lo=np.array([VARS[k][0] for k in K]);hi=np.array([VARS[k][1] for k in K]);ST=(1.50,1.67,1.85)
pool=ThreadPoolExecutor(6);out=open('results/search.jsonl','a')
def sim(cfg,st,seed,dx=4,**kw):
    a=[f'{k}={v:.5g}' for k,v in {**cfg,**kw}.items()]
    return json.loads(subprocess.run(['nice','./solver/run',*a,f'stature={st}',f'seed={seed}',f'dx={dx}'],capture_output=True,text=True,timeout=300).stdout)
def score(rs):
    if not all(r['ok'] for r in rs):return None
    j=[r['runback']+r['splashsleeve']+.3*r['front']+.15*r['deck']+200*max(0,r['lean']-.60)+400*max(0,.90-r['hit']) for r in rs]
    return float(np.mean(j)+.5*max(j))
def batch(X,phase,seed):
    cf=[dict(zip(K,map(float,lo+np.clip(x,0,1)*(hi-lo)))) for x in X]
    fs=[[pool.submit(sim,c,s,seed) for s in ST] for c in cf];J=[]
    for c,f in zip(cf,fs):
        rs=[g.result() for g in f];j=score(rs);J.append(j);out.write(json.dumps(dict(phase=phase,seed=seed,cfg=c,J=j,r=rs))+'\n');out.flush()
    return J
