import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
L=lambda i:np.asarray(Image.open(f'film/final/{i:04d}.png').convert('L').resize((240,135),Image.BOX),np.float32)
with ThreadPoolExecutor(4) as x:A=np.stack(list(x.map(L,range(1080))))
d=np.abs(np.diff(A,axis=0)).mean((1,2));cuts=[92,178,250,312,460,532,664,826,892,970,1018]
print('mean/std range',A.mean((1,2)).min().round(1),A.std((1,2)).min().round(1))
print('frozen pairs',[i for i in range(1079) if d[i]<.02][:20])
o=[]
for i in range(3,1075):
    if any(abs(i+1-c)<2 for c in cuts):continue
    w=np.median(np.r_[d[i-3:i],d[i+1:i+4]])
    if d[i]>2.5*w+1:o.append((i+1,round(float(d[i]),1),round(float(w),1)))
print('jumps',o)
# flicker: single frame deviating from the average of its neighbours, brightness only
m=A.mean((1,2));print('brightness blips',[(i,round(float(m[i]-(m[i-1]+m[i+1])/2),2)) for i in range(1,1079) if abs(m[i]-(m[i-1]+m[i+1])/2)>.8 and not any(abs(i-c)<2 for c in cuts)])
