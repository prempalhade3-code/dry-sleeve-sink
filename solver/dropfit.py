import numpy as np,glob
for f in sorted(glob.glob('results/dr_*')):
    L=[list(map(float,l.split())) for l in open(f)];R=L[0][1];A=np.array(L[1:]);t,a=A[:,0],A[:,1];best=None
    for T in np.arange(.08,.45,.003):
        for tau in (.03,.05,.08,.12,.2,.4):
            e=np.exp(-t/tau);M=np.c_[e*np.cos(2*np.pi*t/T),e*np.sin(2*np.pi*t/T),np.ones_like(t)]
            c=np.linalg.lstsq(M,a,rcond=None)[0];r=((M@c-a)**2).sum()/((a-a.mean())**2).sum()
            if best is None or r<best[0]:best=(r,T,tau)
    T0=2*np.pi*np.sqrt(1000*R**3/(8*.072));print(f,'T',round(best[1],3),'theory',round(T0,3),'sigma_eff/sigma',round((T0/best[1])**2,2),'resid',round(best[0],3))
