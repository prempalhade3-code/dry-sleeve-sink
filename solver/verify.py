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
