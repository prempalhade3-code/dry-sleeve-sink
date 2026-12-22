"""Fresh-seed verification of the winner against conventional sinks. python3 solver/verify.py <stage>"""
import json,sys,os,numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.argv,ARG=[sys.argv[0]],sys.argv[1:]
import importlib.util
sp=importlib.util.spec_from_file_location('s','solver/search.py');S=importlib.util.module_from_spec(sp);sp.loader.exec_module(S)
D=json.load(open('solver/designs.json'))
def many(jobs):
    f=[S.pool.submit(S.sim,c,st,seed,dx,**kw) for _,c,st,seed,dx,kw in jobs];return [dict(tag=j[0],st=j[2],seed=j[3],dx=j[4],kw=j[5],**x.result()) for j,x in zip(jobs,f)]
def summ(R,tags,note=''):
    for t in tags:
        r=[x for x in R if x['tag']==t];ok=[x for x in r if x['ok']]
        sl=np.array([x['runback']+x['splashsleeve'] for x in ok]);es=np.array([x['front']+x['deck'] for x in ok])
        print(note,t,f'ok {len(ok)}/{len(r)} sleeve {sl.mean():.1f} max {sl.max():.1f} runback {np.mean([x["runback"] for x in ok]):.1f} escape {es.mean():.1f} front {np.mean([x["front"] for x in ok]):.1f} hit {min(x["hit"] for x in ok):.2f} lean {max(x["lean"] for x in ok):.2f} sec {np.mean([x["sec"] for x in ok]):.0f}')
stage=ARG[0]
if stage=='pick':
    L=[json.loads(l) for l in open('results/search.jsonl')];L=sorted([r for r in L if r['J'] is not None],key=lambda r:r['J'])
    C={f'top{i}':r['cfg'] for i,r in enumerate(L[:5])}
    if os.path.exists('results/mean.json'):C['mean']=json.load(open('results/mean.json'))
    R=many([(n,c,st,101+k,3.25,{'T':1.6}) for n,c in C.items() for st in S.ST for k in range(2)])
    for n in C:
        J=[S.score([x for x in R if x['tag']==n and x['seed']==101+k]) for k in range(2)];print(n,J,{k:round(v,3) for k,v in C[n].items()})
    summ(R,C)
if stage=='main':
    R=many([(n,c,st,201+k,3,{'T':2.2}) for n,c in D.items() for st in (1.25,1.5,1.6,1.7,1.8,1.9) for k in range(3)]);json.dump(R,open('results/main.json','w'));summ(R,D)
if stage=='robust':
    J=[]
    for n,c in D.items():
        for sh in(-.03,-.015,.015,.03):J+=[(n,c,st,301,3,{'T':1.8,'shift':sh}) for st in(1.5,1.7)]
        for q in(4,8):J+=[(n,c,st,302,3,{'T':1.8,'Q':q/6e4}) for st in(1.5,1.7)]
    R=many(J);json.dump(R,open('results/robust.json','w'));summ(R,D)
if stage=='res':
    R=many([(n,c,st,401,dx,{'T':1.6}) for dx in(2,2.5,3,4) for n,c in D.items() for st in((1.5,1.7) if dx>2 else (1.5,))]);json.dump(R,open('results/res.json','w'))
    for dx in(2,2.5,3,4):summ([r for r in R if r['dx']==dx],D,f'dx={dx}')
if stage=='ablate':
    o=D['optimal'];b=D['classic'];G={'spout':['Ho','reach'],'tilt':['alpha'],'bore':['d'],'size':['b','D'],'shape':['p','q','yd','n'],'edge':['lip','fd']}
    C={'classic':b,'optimal':o}
    for g,k in G.items():C['add_'+g]={**b,**{x:o[x] for x in k}};C['drop_'+g]={**o,**{x:b[x] for x in k}}
    C={k:v for k,v in C.items()};
    R=many([(n,c,st,501+k,3.25,{'T':1.8}) for n,c in C.items() for st in S.ST for k in range(2)]);json.dump(R,open('results/ablate.json','w'));summ(R,C)
if stage=='drain':
    C={k:D[k] for k in('classic','optimal')}
    R=many([(n,c,st,601+k,3.25,{'T':1.8,'drainx':.09}) for n,c in C.items() for st in S.ST for k in range(2)]);json.dump(R,open('results/drain.json','w'));summ(R,C,'drain 90 mm to one side')
