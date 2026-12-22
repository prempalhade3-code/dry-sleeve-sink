"""Pack solver frames into persistent slots so the viewer can interpolate. int16 xyz, uint8 speed, uint8 pressure, uint8 fate, pad -> 10 bytes split in planes."""
import numpy as np,sys,struct,json
src,dst=sys.argv[1:3];b=open(src,'rb').read();o=0;F=[]
while True:
    n=struct.unpack_from('<i',b,o)[0];o+=4
    if n<0:break
    F.append(np.frombuffer(b,dtype=[('q','<f4',7),('id','<i4')],count=n,offset=o));o+=32*n
NF=int(sys.argv[3]) if len(sys.argv)>3 else 999
F=F[:NF]
nf=struct.unpack_from('<i',b,o)[0];fate=np.frombuffer(b,'u1',nf,o+4)
slot={};free=[];top=0;S=[]
for f in F:
    ids=set(f['id'].tolist())
    # a slot is reused only after one empty frame, so interpolation never links two different particles
    dead=[i for i in slot if i not in ids];rel=[slot.pop(i) for i in dead]
    s=np.empty(len(f),int)
    for k,i in enumerate(f['id'].tolist()):
        if i not in slot:
            if free:slot[i]=free.pop()
            else:slot[i]=top;top+=1
        s[k]=slot[i]
    free+=rel;S.append(s)
N=top;R=float(sys.argv[4])*1.7e-3 if len(sys.argv)>4 else .0044;P=np.full((len(F),N,3),-32768,'<i2');A=np.zeros((len(F),N,2),'u1');fa=np.zeros((len(F),N),'u1')
for k,(f,s) in enumerate(zip(F,S)):
    q=f['q'];P[k,s]=np.clip(np.round(q[:,:3]*40000),-32767,32767);A[k,s,0]=np.clip(np.hypot(np.hypot(q[:,3],q[:,4]),q[:,5])*100,0,255);A[k,s,1]=np.clip(np.sqrt(np.maximum(q[:,6],0))*4,0,255);x=q[:,:3];c=np.floor(x/R).astype(int)-np.floor(x.min(0)/R).astype(int)+1;dm=c.max(0)+2;cnt=np.zeros(len(x),int);kk=(c[:,0]*dm[1]+c[:,1])*dm[2]+c[:,2];od=np.argsort(kk);sk=kk[od]
    for a in(-1,0,1):
        for b_ in(-1,0,1):
            t=kk+(a*dm[1]+b_)*dm[2];l=np.searchsorted(sk,t-1,'left');r=np.searchsorted(sk,t+1,'right');n=r-l;I=np.repeat(np.arange(len(x)),n);J=od[np.arange(n.sum())-np.repeat(np.cumsum(n)-n,n)+np.repeat(l,n)]
            np.add.at(cnt,I,((x[I]-x[J])**2).sum(1)<R*R)
    fa[k,s]=fate[f['id']]+8*np.clip(np.round((cnt-1)/9*31),0,31).astype('u1')
h=json.dumps(dict(frames=len(F),slots=N)).encode();h+=b' '*(-len(h)%4)
with open(dst,'wb') as w:
    w.write(struct.pack('<I',len(h))+h);w.write(P.tobytes());w.write(A[:,:,0].tobytes());w.write(A[:,:,1].tobytes());w.write(fa.tobytes())
print(len(F),'frames',N,'slots',round(np.mean([len(f) for f in F])),'mean')
