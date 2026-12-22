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
def pluck(m,d=.7,br=.45):
    f=hz(m);p=int(SR/f);n=int(d*SR);b=filt(rng.uniform(-1,1,p*3),min(9000,f*14))[p:2*p];y=np.empty(n);y[:p]=b
    k=.985 if m<60 else .975
    for s in range(p,n,p):
        e=min(p,n-s);q=y[s-p:s];y[s:s+e]=(k*(br*q+(1-br)*np.roll(q,1)))[:e]
    return y*np.exp(-np.arange(n)/SR*4.5)*env(n,.001,.03)
def saw(f,t,det=(0,),h=24):
    y=0
    for c in det:
        ff=f*2**(c/1200);ph=rng.uniform(0,6.28)
        for k in range(1,min(h,int(9000/f))+1):y=y+np.sin(2*np.pi*ff*k*t+ph*k)/k
    return y/len(det)
def pad(ms,d,a=.3,r=.6,cut=1800,g=.12):
    t=T(d);L=sum(saw(hz(m),t,(-9,4,11),16) for m in ms);R=sum(saw(hz(m),t,(-5,7,-12),16) for m in ms);return filt(np.stack([L,R],1),cut)*env(len(t),a,r)[:,None]*g
def choir(ms,d,a=.25,r=1.):
    t=T(d);o=np.zeros((len(t),2))
    for m in ms:
        for c in range(2):
            vib=1+.0035*np.sin(2*np.pi*(5.1+.3*c)*t+rng.uniform(0,6));ph=np.cumsum(hz(m)*vib*2**(rng.uniform(-7,7)/1200))/SR*2*np.pi;o[:,c]+=sum(np.sin(k*ph)/k**.9 for k in range(1,20))
    y=sum(filt(o,[f*.88,f*1.12],'band')*g for f,g in((700,1.),(1150,.7),(2700,.28)));return (y+.12*filt(o,500))*env(len(t),a,r)[:,None]*.16
def kick(g=1):t=T(.38);return np.tanh(np.sin(2*np.pi*(46*t+34*(1-np.exp(-t*32))/ 9))*np.exp(-t*9)*1.6)*g
def hat(d=.05):x=rng.normal(0,1,int(.16*SR));return filt(x,7500,'high')*np.exp(-T(.16)/d*1.3)*.35
def clap():
    x=rng.normal(0,1,int(.3*SR));t=T(.3);return filt(x,[900,4200],'band')*(np.exp(-t*19)+.6*np.exp(-((t-.012)/.003)**2))*.7
def sub(m,d):t=T(d);f=hz(m);return np.tanh(1.5*(np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)))*env(len(t),.008,.06)*.5
def boom(d=2.2):t=T(d);return np.tanh(2*np.sin(2*np.pi*(34*t+26*(1-np.exp(-t*7))/7*1.6))*np.exp(-t*2.1))+filt(rng.normal(0,1,len(t)),900)*np.exp(-t*14)*.8
def whoosh(d,up=True,lo=250,hi=6000):
    n=int(d*SR);x=rng.normal(0,1,(n,2));u=np.linspace(0,1,n);y=np.zeros_like(x);K=12
    for k in range(K):
        f=lo*(hi/lo)**(k/(K-1));c=(k/(K-1)) if up else 1-k/(K-1);y+=filt(x,[f*.8,min(f*1.25,20000)],'band')*np.exp(-((u-c)/.13)**2)[:,None]
    return y*((u**1.6) if up else np.sin(np.pi*u)**.7)[:,None]*1.2
def drip(f=900,g=1):t=T(.16);return np.sin(2*np.pi*(f*t+f*3.2*t*t*2.2))*np.exp(-t*34)*g+np.r_[filt(rng.normal(0,1,240),4000)*.3*np.linspace(1,0,240),np.zeros(len(t)-240)]
def splat():t=T(.5);x=rng.normal(0,1,len(t));return filt(x,1500)*np.exp(-t*24)*1.5+filt(x,[300,900],'band')*np.exp(-t*11)+np.sin(2*np.pi*(95*t-60*t*t))*np.exp(-t*15)*1.1
def stream(d,a=.2,r=.3,g=1):
    n=int(d*SR);x=rng.normal(0,1,(n,2));y=filt(x,[500,5200],'band')*.5;m=1+.35*filt(rng.normal(0,1,n),9)*22;y*=np.clip(m,.4,1.8)[:,None]
    for _ in range(int(d*26)):
        q=drip(rng.uniform(500,1700),rng.uniform(.05,.28));i=rng.integers(0,max(1,n-len(q)));p=rng.uniform(.2,.8);y[i:i+len(q)]+=np.stack([q*p,q*(1-p)],1)
    return y*env(n,a,r)[:,None]*g
def tick(f=2400,g=.3):t=T(.03);return np.sin(2*np.pi*f*t)*np.exp(-t*190)*g
def blip(f,g=.2):t=T(.09);return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*45)*g
def bell(m,d=1.6,g=.2):t=T(d);f=hz(m);return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*(2.2+k*2.3))/(k+1) for k,r in enumerate((1,2.01,3.02,5.4)))*g
def servo(d,f0,f1):t=T(d);u=t/d;f=f0+(f1-f0)*(3*u*u-2*u**3);return filt(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.4+rng.normal(0,.25,len(t)),1600)*env(len(t),.05,.12)*.35
F=lambda f:f/24
# ---- 1 the droplet
t=T(3.3);dr=filt(saw(hz(38),t,(-6,6),12)+.6*saw(hz(45),t,(-4,9),12),420)*np.linspace(.15,1,len(t))**1.3*.24;put('mus',0,dr)
tr=(saw(hz(81),t,(-10,8),8)*.5+saw(hz(82),t,(5,-6),8)*.5)*(.55+.45*np.sign(np.sin(2*np.pi*13*t)))*np.linspace(0,1,len(t))**2.2*.05;put('wet',0,filt(tr,5000))
for b,g in((0.05,.7),(.30,.45),(1.05,.8),(1.30,.5),(1.95,.95),(2.18,.6),(2.70,1.1),(2.90,.8)):put('mus',b,filt(kick(),160)*g*1.1)
put('fx',1.7,whoosh(1.58,True,180,3500),.42);put('fx',F(78),splat(),.95);put('wet',F(78),splat(),.4)
# ---- 2 the problem: sneaking pizzicato
put('fx',F(92),stream(F(178-92)+.1,.05,.12),.30);bt=.299
seq=[(0,50),(1,57),(2,53),(3,57),(4,49),(5,57),(6,52),(7,57),(8,48),(9,57),(10,53),(11,57)]
for i,m in seq:
    tt=F(92)+i*bt;put('mus',tt,pluck(m),.52,-.25);put('wet',tt,pluck(m),.12)
    if i in(2,3,6,7,10,11):put('mus',tt,pluck(m+12),.30,.3)
for i,m in((1.5,69),(2.5,72),(5.5,69),(6.5,73),(9,74),(9.5,72),(10,69),(10.5,65)):put('mus',F(92)+i*bt,pluck(m,.5),.42,.35)
put('fx',F(178),stream(.25,.001,.22),.25);put('mus',F(178),pluck(38,1.4),.7);put('mus',F(178),pluck(50,1.2),.4)
for tt,f in((8.62,820),(9.12,1040),(9.55,760),(9.98,930)):put('fx',tt,drip(f),.34,rng.uniform(-.4,.4));put('wet',tt,drip(f),.30)
# ---- 3 freeze and dissolve
put('fx',F(250)-.02,boom(1.2),.35);put('wet',F(250),bell(86,2.4),.55);t=T(2.6);put('wet',F(250),filt(np.stack([saw(hz(m),t,(-14,3,12),10) for m in(62,69)],1),2600)*np.linspace(0,1,len(t))[:,None]**1.5*.085)
put('fx',F(262),whoosh(2.1,True,160,9000),.75)
for i in range(38):tt=F(264)+2.05*(i/38)**.62;put('wet',tt,blip(hz(74+[0,3,5,7,10,12][i%6]+12*(i%3==0)),.09),1,rng.uniform(-.8,.8))
put('fx',F(312)-.01,boom(2.4),.80)
# ---- 4..5 electronic groove
def groove(t0,beats,bl,bass,lv,arp,hats=True,clp=True,ac=2600):
    for b in range(beats):
        tt=t0+b*bl;put('mus',tt,kick(),.62*lv)
        if clp and b%2==1:put('mus',tt,clap(),.26*lv);put('wet',tt,clap(),.08)
        r=bass[(b//2)%len(bass)]
        for s in range(4):
            u=tt+s*bl/4
            if s:put('mus',u,sub(r,bl/4*.85),.34*lv)
            if hats:put('mus',u,hat(.03 if s!=2 else .09),(.24 if s==2 else .12)*lv,.3*(-1)**s)
            if arp:m=r+24+arp[(b*4+s)%len(arp)];x=filt(saw(hz(m),T(bl/4*.95),(-6,6),14),ac)*env(int(bl/4*.95*SR),.003,.05);put('mus',u,x,.085*lv,.55*(-1)**(b+s));put('wet',u,x,.028*lv)
groove(13.0,12,6.17/12,[38,38,34,36,38,33],.62,[0,7,12,15,12,7,3,7],hats=True,clp=False,ac=1500)
put('mus',13.0,pad([50,57,62],3.2,.4,.5,900));put('mus',16.1,pad([46,53,62],3.1,.3,.4,1200))
put('fx',F(312)+.05,stream(6.0,.4,.4),.07);put('fx',F(374),servo(.5,180,90),.5);put('fx',F(376),boom(1.0),.40)
for i in range(13):put('fx',F(382)+i*.21+rng.uniform(0,.08),splat()[:9000],.10,rng.uniform(-.7,.7))
put('fx',18.2,whoosh(.98,True,300,9000),.5);put('fx',F(460),boom(1.4),.5)
groove(F(460),6,.5,[38,41,36],.95,[0,7,12,14,15,14,12,7],ac=3400);put('mus',F(460),pad([50,57,65],3.0,.05,.3,2400))
for i in range(64):tt=F(461)+1.95*(i/64)**.8;put('fx',tt,blip(500+i*19,.10),.8,np.sin(i*.9)*.8)
put('wet',F(508),bell(81,1.8),.5);put('wet',F(508)+.08,bell(86,1.8),.45);put('fx',F(504),servo(.7,120,260),.4)
# ---- 5b the cheat
t0=F(532);put('fx',t0-.35,whoosh(.4,False,300,5000),.4);put('fx',t0,stream(4.0,.1,.3),.055)
for i,m in enumerate([50,None,57,None,53,None,57,None,49,None,56,None,52,None,57]):
    if m:put('mus',t0+i*.262,pluck(m),.46,-.2);put('mus',t0+i*.262+.131,pluck(m+15 if i%4==0 else m+12,.4),.26,.3)
put('wet',t0+2.72,bell(93,.8),.25)
st=F(532+99);put('fx',st-.30,whoosh(.32,True,200,4000),.7);put('fx',st,boom(1.6),1.05);put('fx',st,filt(rng.normal(0,1,int(.12*SR)),2500)*np.exp(-T(.12)*45),1.2);put('wet',st,clap(),.7)
# ---- 6 the answer
h=F(664);bl=6.75/14;put('fx',h-.55,whoosh(.55,True,200,8000),.55);put('fx',h,boom(2.6),.75)
for i,(ch,ro) in enumerate((([50,57,62,66],38),([47,54,62,66],35),([43,55,59,62],31),([45,57,61,64],33))):
    d=[4,4,3,3][i];tt=h+[0,4,8,11][i]*bl;put('mus',tt,pad(ch,d*bl+.35,.12,.4,2100,.10));put('wet',tt,choir([c+12 for c in ch[1:]],d*bl+.4,.2,.5),.30)
    for b in range(d*2):put('mus',tt+b*bl/2,sub(ro,bl/2*.8),.30)
    for b in range(d*4):put('wet',tt+b*bl/4,pluck(ch[b%4]+24,.5),.16,.6*(-1)**b);put('mus',tt+b*bl/4,pluck(ch[b%4]+24,.4),.13,.6*(-1)**b)
for b in range(14):
    if b>=4:put('mus',h+b*bl,kick(),.45)
    if b>=4 and b%2:put('mus',h+b*bl,clap(),.20)
put('fx',F(670),servo(1.68,70,210),.55);put('fx',F(711),boom(.8),.35)
for f in(714,727,740):put('fx',F(f),tick(1800),.9);put('wet',F(f),bell(86,.8),.18)
put('fx',F(760),stream(2.75,.3,.3),.10);put('fx',F(826)-.7,whoosh(.7,True,300,9000),.55)
# ---- 7 the proof
p=F(826);put('fx',p,boom(1.8),.7);groove(p,5,.5,[38,35,31],1.05,[0,4,7,12,16,12,7,4],ac=4200);groove(p+2.5+.25,6,.5,[31,33,38],1.0,[0,7,12,16,12,7,4,12],ac=4600)
put('mus',p,pad([50,57,62,66],2.7,.05,.3,3000,.10));put('mus',p+2.7,pad([55,59,62,67],1.6,.05,.3,3000,.10));put('mus',p+4.2,pad([57,61,64,69],1.1,.05,.2,3200,.10));put('mus',p+5.2,pad([50,62,66,69],1.0,.05,.4,3600,.11))
put('fx',p,stream(2.7,.1,.2),.12)
for i in range(30):tt=F(892)+2.1*i/30;put('fx',tt,drip(500+i*32),.17,-.5 if i%3 else .5)
put('fx',F(946),boom(2.2),.85);put('wet',F(946),choir([62,66,69,74],1.6,.03,.8),.5)
# ---- 8 glory, towel
put('wet',F(970),choir([50,57,62,66,69,74],2.35,.10,.35),.95);put('mus',F(970),pad([38,50,57,66],2.0,.05,.08,2600,.10))
for i,m in enumerate((74,78,81,86,90)):put('wet',F(972)+i*.09,bell(m,1.6),.30)
t=T(.34);u=t/.34;scr=filt(rng.normal(0,1,len(t)),[500,3500],'band')*(np.abs(np.sin(2*np.pi*(3.2*u+1.5*u*u)))**.7)+np.sin(2*np.pi*np.cumsum(700-560*u)/SR)*.35;put('fx',F(1018)-.10,scr*env(len(t),.004,.05),.8)
for tt,f in((43.05-.35,880),(44.45,700)):put('fx',tt,drip(f),.42);put('wet',tt,drip(f),.45)
for i,m in enumerate((57,56,55,50)):put('mus',44.02+i*.16,pluck(m,.5 if i<3 else .9),.50 if i<3 else .75);put('wet',44.02+i*.16,pluck(m,.5),.12)
# ---- voice
L=json.load(open('film/script.json'));duck=np.ones(N+SR*4)
for i,l in enumerate(L):
    a,sr=sf.read(f'film/vo/{i:02d}.wav');a=resample_poly(a,2,1);a=filt(a,75,'high');a=a+.22*filt(a,2800,'high')+.18*filt(a,[110,240],'band');a=np.tanh(a/np.abs(a).max()*1.5)/np.tanh(1.5);put('vo',l['at'],np.stack([a,a],1),.62)
    s=int(l['at']*SR);e=s+len(a);duck[max(0,s-2400):e+4000]=.55
k=np.hanning(9601);duck=fftconvolve(duck,k/k.sum(),'same')
ir=rng.normal(0,1,(int(2.6*SR),2))*np.exp(-np.arange(int(2.6*SR))/SR*2.7)[:,None];ir=filt(filt(ir,6500),200,'high');ir[:int(.018*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
def rev(x):return np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
wet=rev(B['wet']+.05*B['fx']+.045*B['vo']);mus=B['mus']*1.45
cutoff=np.ones(len(wet));i=int(F(1018)*SR);cutoff[i-3000:i+3000]=np.linspace(1,.05,6000);cutoff[i+3000:i+int(.9*SR)]=.05;j=i+int(.9*SR);cutoff[j:]=1.0;cutoff[j:j+4800]=np.linspace(.05,1,4800)
mix=((mus+B['wet']*.7+wet*1.0*cutoff[:,None])*duck[:,None]+B['fx']*.95*(.35+.65*duck)[:,None])*.62+B['vo']*.98
mix=mix[:N];mix=filt(mix,28,'high');pk=np.abs(mix).max();print('peak',pk);mix=np.tanh(mix*1.05)*.94;mix[-2400:]*=np.linspace(1,0,2400)[:,None];sf.write('film/mix.wav',mix.astype(np.float32),SR)
for a in range(0,45,3):print(a,round(20*np.log10(np.sqrt((mix[a*SR:(a+3)*SR]**2).mean())+1e-9),1),end=' | ')

print()
def db(x):return round(20*np.log10(np.sqrt((x**2).mean())+1e-6))
print('sec mix mus fx wet vo')
for a in range(45):
    q=slice(a*SR,(a+1)*SR);print(a,db(mix[q]),db(mus[q]*.62),db(B['fx'][q]*.45),db(wet[q]*.38),db(B['vo'][q]*1.18),end=' | ' if a%4<3 else '\n')
