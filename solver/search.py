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
if __name__=='__main__':
    rng=np.random.default_rng(7);n=len(K);N=150
    X=(np.argsort(rng.random((N,n)),0)+rng.random((N,n)))/N;PRE=[json.loads(l) for l in open('results/search.jsonl')] if os.path.exists('results/search.jsonl') else [];PRE=[r for r in PRE if r['phase']=='lhs']
    J=[r['J'] for r in PRE] if len(PRE)==N else batch(X,'lhs',1)   # resume if the sampling stage is complete
    ok=[i for i in range(N) if J[i] is not None];top=sorted(ok,key=lambda i:J[i])[:7]
    lam,mu=20,7;w=np.log(mu+.5)-np.log(np.arange(1,mu+1));w/=w.sum();me=1/(w**2).sum()
    m=w@X[top];s=.16;C=np.eye(n);ps=np.zeros(n);pc=np.zeros(n)
    cs=(me+2)/(n+me+5);ds=1+cs;cc=4/(n+4);c1=2/((n+1.3)**2+me);cm=min(1-c1,2*(me-2+1/me)/((n+2)**2+me));chi=n**.5*(1-1/(4*n)+1/(21*n*n))
    for g in range(9):
        d,B=np.linalg.eigh(C);A=B*np.sqrt(np.maximum(d,1e-10));Y=(A@rng.standard_normal((n,lam))).T
        Xg=np.clip(m+s*Y,0,1);Y=(Xg-m)/s;Jg=[j if j is not None else 1e6 for j in batch(Xg,f'gen{g+1}',10+g)]
        o=np.argsort(Jg)[:mu];y=w@Y[o];m=m+s*y;ps=(1-cs)*ps+np.sqrt(cs*(2-cs)*me)*(B/np.sqrt(np.maximum(d,1e-10))@B.T@y);pc=(1-cc)*pc+np.sqrt(cc*(2-cc)*me)*y
        C=(1-c1-cm)*C+c1*np.outer(pc,pc)+cm*(Y[o].T*w)@Y[o];s*=np.exp(cs/ds*(np.linalg.norm(ps)/chi-1))
        print('gen',g+1,'best',round(min(Jg),1),'median',round(float(np.median(Jg)),1),'step',round(float(s),3),dict(zip(K,np.round(lo+m*(hi-lo),4).tolist())),flush=True)
    json.dump(dict(zip(K,(lo+m*(hi-lo)).tolist())),open('results/mean.json','w'))
