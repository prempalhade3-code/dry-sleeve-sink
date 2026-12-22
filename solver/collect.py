"""Gather every number the page shows into site/results.json."""
import json,numpy as np,struct,base64,glob,os
D=json.load(open('solver/designs.json'));O=['classic','vessel','flat','optimal'];J=lambda f:json.load(open(f))
sl=lambda r:r['runback']+r['splashsleeve'];es=lambda r:r['front']+r['deck']
M=[r for r in J('results/main.json') if r['ok']];out=dict(designs=D,ext='.bin',view=dict(dx=.002,fps=75,stature=1.6))
A=[r for r in M if r['st']>=1.5]
def ci(v):
    rng=np.random.default_rng(0);v=np.array(v);b=[rng.choice(v,len(v)).mean() for _ in range(4000)];return [float(np.percentile(b,2.5)),float(np.percentile(b,97.5))]
out['summary']={k:dict(sleeve=float(np.mean([sl(r) for r in A if r['tag']==k])),escape=float(np.mean([es(r) for r in A if r['tag']==k])),front=float(np.mean([r['front'] for r in A if r['tag']==k])),runback=float(np.mean([r['runback'] for r in A if r['tag']==k])),ci=ci([sl(r) for r in A if r['tag']==k]),eci=ci([es(r) for r in A if r['tag']==k]),n=sum(r['tag']==k for r in A)) for k in O}
out['nper']=out['summary']['optimal']['n']
out['stature']={k:[[s,float(np.mean([sl(r) for r in M if r['tag']==k and r['st']==s])),float(np.mean([r['pitch'] for r in M if r['tag']==k and r['st']==s]))] for s in (1.5,1.6,1.7,1.8,1.9)] for k in O}
th=np.linspace(90,28,40);f=np.linspace(0,np.pi,20001);out['split']=dict(theory=[[float(t),float((lambda w:w[f>np.pi/2].sum()/w.sum())(1/(1-np.cos(np.radians(t))*np.cos(f))**2))] for t in th],sph=sorted([[round(r['theta']),r['back'],r['mom'],r['cos']] for r in map(lambda p:json.load(open(p)),glob.glob('results/f_split*.txt'))]))
L=[r for r in map(json.loads,open('results/search.jsonl')) if r['J'] is not None];out['search']=[[0 if r['phase']=='lhs' else 1,round(r['J'],1),round(r['cfg']['Ho']*1e3),round(r['cfg']['alpha']),round(r['cfg']['d']*1e3,1),round(r['cfg']['D']*1e3)] for r in L]
S=lambda R:float(np.mean([np.mean(j)+.5*max(j) for j in [[sl(r)+.3*r['front']+.15*r['deck'] for r in R if r['seed']==s] for s in sorted({r['seed'] for r in R})]]))
