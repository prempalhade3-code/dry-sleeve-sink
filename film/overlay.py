# engineering graphics: 3D anchors projected with each frame's real camera. usage: overlay.py <srcdir> <dstdir> frames...
import sys,json,os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FP='/Applications/Blender.app/Contents/Resources/5.3/datafiles/fonts/';S=2;W,H=1920*S,1080*S;_f={}
def font(z,w=500,mono=False):
    k=(z,w,mono)
    if k not in _f:
        f=ImageFont.truetype(FP+('DejaVuSansMono.woff2' if mono else 'Inter.woff2'),int(z*S))
        if not mono:
            try:
                ax=f.get_variation_axes();f.set_variation_by_axes([w if b'eight' in a['name'] or 'eight' in str(a['name']) else (min(max(z,a['minimum']),a['maximum'])) for a in ax])
            except Exception:pass
        _f[k]=f
    return _f[k]
WH=(240,247,250);CY=(94,220,255);RD=(255,92,60);AM=(255,178,80);GR=(120,235,190)
def e(a,b,x):t=min(max((x-a)/(b-a),0),1);return t*t*(3-2*t)
def win(a,b,x,i=5,o=5):return e(a,a+i,x)*(1-e(b-o,b,x))
class O:
    def __init__(s,f):
        s.im=Image.new('RGBA',(W,H),(0,0,0,0));s.d=ImageDraw.Draw(s.im);s.f=f;c=json.load(open(f'film/cam/{f:04d}.json'));s.M=np.array(c['M']);s.A=c['A']
    def p(s,q):
        q=s.A[q] if isinstance(q,str) else q;v=s.M@np.array([*q,1.]);return ((v[0]/v[3]*.5+.5)*1920,(.5-v[1]/v[3]*.5)*1080)
    def line(s,a,b,c=WH,w=2,al=1):s.d.line([(a[0]*S,a[1]*S),(b[0]*S,b[1]*S)],fill=(*c,int(255*al)),width=int(w*S))
    def dot(s,a,r=5,c=WH,al=1):s.d.ellipse([(a[0]-r)*S,(a[1]-r)*S,(a[0]+r)*S,(a[1]+r)*S],fill=(*c,int(255*al)))
    def ring(s,a,r,c=WH,w=2,al=1):s.d.ellipse([(a[0]-r)*S,(a[1]-r)*S,(a[0]+r)*S,(a[1]+r)*S],outline=(*c,int(255*al)),width=int(w*S))
    def t(s,x,y,t,z=30,c=WH,al=1,w=500,an='ls',mono=False):s.d.text((x*S,y*S),t,font=font(z,w,mono),fill=(*c,int(255*max(0,min(1,al)))),anchor=an)
    def pw(s,x,y,P,z,al):
        for a,b in P:
            if a:s.t(x,y,a,z,WH,al,550);x+=font(z,550).getlength(a)/S
            else:s.t(x+1,y-z*.42,b,z*.62,WH,al,550);x+=font(z*.62,550).getlength(b)/S+3
    def panel(s,x0,y0,x1,y1,al,c=(5,10,15)):s.d.rounded_rectangle([x0*S,y0*S,x1*S,y1*S],14*S,fill=(*c,int(205*al)))
    def dim(s,a,b,u,label,sub='',c=WH,al=1,side=1,z=40,bg=False):
        # dimension line drawn in 3D between a and b, grown by u
        A,B=np.array(s.p(a)),np.array(s.p(b));m=(A+B)/2;A,B=m+(A-m)*u,m+(B-m)*u;s.line(A,B,c,2.4,al);d=B-A;n=np.array([-d[1],d[0]])/(np.linalg.norm(d)+1e-6)*11
        for q in(A,B):s.line(q-n,q+n,c,2.4,al)
        if u>.5:
            h=abs(d[0])>abs(d[1]);x,y=(m[0],m[1]-16*side if side>0 else m[1]+46) if h else (m[0]+22*side,m[1]+12);an='ms' if h else ('ls' if side>0 else 'rs')
            if bg:L=font(z,650).getlength('000 mm')/S/2+14;s.panel(x-L,y-z*.9,x+L,y+z*.28,al*e(.5,1,u))
            s.t(x,y,label,z,c,al*e(.5,1,u),650,an)
            if sub:s.t(x,y+30,sub,21,WH,.75*al*e(.5,1,u),450,an)
    def call(s,q,dx,dy,label,sub='',c=WH,al=1,u=1,z=34):
        a=s.p(q);b=(a[0]+dx*u,a[1]+dy*u);s.ring(a,8,c,2.4,al);s.line(a,b,c,2,al);x2=b[0]+(46 if dx>0 else -46)*u;s.line(b,(x2,b[1]),c,2,al);an='ls' if dx>0 else 'rs';x=x2+(12 if dx>0 else -12);s.t(x,b[1]+11,label,z,c,al*u,650,an)
        if sub:s.t(x,b[1]+42,sub,22,WH,.78*al*u,450,an)
def scalebar(o,x,y,al):
    st=[(0,(26,80,170)),(.45,(20,150,250)),(.9,(70,235,240)),(1.3,(255,220,110)),(1.9,(255,110,60))]
    for i in range(300):
        v=i/300*1.9;k=max(j for j in range(5) if st[j][0]<=v);k=min(k,3);u=(v-st[k][0])/(st[k+1][0]-st[k][0]);c=tuple(int(a+(b-a)*u) for a,b in zip(st[k][1],st[k+1][1]));o.d.rectangle([(x+i)*S,y*S,(x+i+1)*S,(y+10)*S],fill=(*c,int(255*al)))
    o.t(x,y-12,'Water speed, m/s',21,WH,.85*al)
    for v,l in((0,'0'),(1,'1.0'),(1.9,'1.9+')):o.t(x+v/1.9*300,y+36,l,20,WH,.8*al,an='ms')
