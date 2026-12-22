"""Fresh-seed verification of the winner against conventional sinks. python3 solver/verify.py <stage>"""
import json,sys,os,numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.argv,ARG=[sys.argv[0]],sys.argv[1:]
import importlib.util
sp=importlib.util.spec_from_file_location('s','solver/search.py');S=importlib.util.module_from_spec(sp);sp.loader.exec_module(S)
D=json.load(open('solver/designs.json'))
def many(jobs):
    f=[S.pool.submit(S.sim,c,st,seed,dx,**kw) for _,c,st,seed,dx,kw in jobs];return [dict(tag=j[0],st=j[2],seed=j[3],dx=j[4],kw=j[5],**x.result()) for j,x in zip(jobs,f)]
