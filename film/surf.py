# particles -> water surface meshes, one npz per film frame, plus the raw particles
import numpy as np,pysplashsurf as ps,sys,os,time
def frames(path):
    d=np.memmap(path,np.int32,'r');i=0;out=[]
    while i<len(d):
        n=int(d[i])
        if n<0:
            m=int(d[i+1]);fate=np.frombuffer(d[i+2:].tobytes(),np.uint8)[:m];return out,fate
        if i+1+8*n>len(d):break
        a=d[i+1:i+1+8*n].reshape(n,8);out.append(a);i+=1+8*n
    return out,None
