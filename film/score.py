import numpy as np,soundfile as sf,json
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=48000;N=45*SR;rng=np.random.default_rng(7);B={k:np.zeros((N+SR*4,2)) for k in('mus','fx','wet','vo')}
def put(b,t,x,g=1,pan=0):
    i=int(t*SR);x=np.asarray(x);x=x if x.ndim==2 else np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    if i<0:x=x[-i:];i=0
    n=min(len(x),len(B[b])-i);B[b][i:i+n]+=x[:n]*g
def T(d):return np.arange(int(d*SR))/SR
def filt(x,f,k='low',o=2):return sosfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x,axis=0)
def env(n,a,r):t=np.arange(n)/SR;L=n/SR;return np.clip(t/a,0,1)*np.clip((L-t)/r,0,1)
hz=lambda m:440*2**((m-69)/12)
