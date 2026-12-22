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
if os.path.exists('results/ablate.json'):
    B=[r for r in J('results/ablate.json') if r['ok']];G=[('classic','Classic oval, unchanged',0),('add_edge','+ rim shape',0),('add_bore','+ outlet bore',0),('add_shape','+ bowl shape only',0),('add_size','+ bowl size only',0),('add_spout','+ outlet position',0),('add_tilt','+ stream angle',0),('drop_size','All changes except bowl size',1),('optimal','All changes together',1)]
    out['ablate']=[[n,S([r for r in B if r['tag']==k]),h,float(np.mean([sl(r) for r in B if r['tag']==k])),float(np.mean([es(r) for r in B if r['tag']==k]))] for k,n,h in G if any(r['tag']==k for r in B)]
    print('drop',{k:round(S([r for r in B if r['tag']==k]),1) for k in sorted({r['tag'] for r in B})})
out['fields']={}
for k in ('classic','optimal'):
    p=f'results/{k}.field'
    if not os.path.exists(p):continue
    b=open(p,'rb').read();ny,nz=struct.unpack_from('<2i',b);y0,z0=struct.unpack_from('<2f',b,8);a=np.frombuffer(b,'<f4',4*ny*nz,16).reshape(4,nz,ny);w=a[0];n=np.maximum(w,1);vy,vz,pr=a[1]/n,a[2]/n,a[3]/n
    e=lambda x:base64.b64encode(np.clip(np.round(x),0,255).astype('u1').tobytes()).decode()
    out['fields'][k]=dict(ny=ny,nz=nz,y0=y0,z0=z0,w=e(255*np.minimum(1,w/max(np.percentile(w[w>0],55),1))),s=e(np.hypot(vy,vz)/2.3*255),p=e(np.sqrt(np.maximum(pr,0)/1500)*255),vy=e(vy*40+128),vz=e(vz*40+128))
out['bytes']={os.path.basename(p):os.path.getsize(p) for p in glob.glob('site/*.bin')}
json.dump(out,open('site/results.json','w'),separators=(',',':'))
for k in O:print(k,{a:(round(b,1) if isinstance(b,float) else b) for a,b in out['summary'][k].items()},[[a,round(b,1),round(c)] for a,b,c in out['stature'][k]])
