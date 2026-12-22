import json,subprocess,sys
D=json.load(open('film/designs.json'));P=[]
J=dict(classic=dict(dx=1.6,T=2.9,f0=0,fps=96),optimal=dict(dx=1.6,T=2.9,f0=0,fps=96),reject=dict(dx=1.8,T=1.6,f0=0,fps=96,shift=-.09))
Q=sys.argv[1] if len(sys.argv)>1 else ''
for n,c in J.items():
    c=dict(c);
    if Q=='quick':c.update(dx=3,T=1.3)
    a=['nice','solver/film',f'arm=film/sim/{n}.arm',f'frames=film/sim/{n}{Q}.fr','stature=1.72','counter=1','force=1','seed=3','grid=2.5']+[f'{k}={v}' for k,v in {**D[n],**c}.items()]
    P.append((n,subprocess.Popen(a,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)))
for n,p in P:print(n,p.communicate()[0],p.returncode,flush=True)
