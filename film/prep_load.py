import numpy as np,os
def load(n):
    fp=f'film/sim/{n}.fr';d=np.memmap(fp,np.int32,'r',shape=(os.path.getsize(fp)//4,));i=0;F=[]
    while i<len(d):
        k=int(d[i])
        if k<0:return F,np.fromfile(fp,np.uint8,offset=(i+2)*4)[:int(d[i+1])]
        F.append(np.array(d[i+1:i+1+8*k]).reshape(k,8));i+=1+8*k
    return F,None
