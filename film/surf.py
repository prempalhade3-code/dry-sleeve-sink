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
if __name__=='__main__':
    n,dx=sys.argv[1],float(sys.argv[2])*1e-3;F,fate=frames(f'film/sim/{n}.fr');print(n,len(F),len(F[-1]),None if fate is None else np.bincount(fate))
    RR=float(sys.argv[6]) if len(sys.argv)>6 else 1.45
    a,b,st=int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);os.makedirs(f'film/sim/{n}_m',exist_ok=True);r=dx/2;t=time.time()
    for k in range(a,min(b,len(F)),st):
        P=F[k].view(np.float32)[:,:3].astype(np.float32).copy()
        if len(P)<20:continue
        o=ps.reconstruction_pipeline(P,particle_radius=r*RR,smoothing_length=2.0,cube_size=.62,iso_surface_threshold=.6,mesh_smoothing_iters=18,mesh_smoothing_weights=True,normals_smoothing_iters=6,mesh_cleanup=True,decimate_barnacles=True,compute_normals=True)
        m=o[0] if isinstance(o,tuple) else o;q=m.mesh;np.savez(f'film/sim/{n}_m/{k:04d}.npz',v=np.asarray(q.vertices,np.float32),t=np.asarray(q.triangles,np.int32))
    print('t',time.time()-t,len(q.vertices),len(q.triangles))
