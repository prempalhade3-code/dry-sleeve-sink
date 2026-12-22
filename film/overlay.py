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
def draw(f):
    o=O(f);A=o.A
    if f<92:
        a=win(16,74,f,6,4)
        if a>0:
            p=o.p('drop');r=74+3*math.sin(f*.3);u=e(16,24,f);[o.d.arc([(p[0]-r)*S,(p[1]-r)*S,(p[0]+r)*S,(p[1]+r)*S],q+f*.8,q+f*.8+52*u,fill=(*WH,int(230*a)),width=int(2.6*S)) for q in(0,90,180,270)]
            o.t(p[0]+r+26,p[1]-6,'Droplet 45,385',34,WH,a,650);o.t(p[0]+r+26,p[1]+28,'Path from the simulation, 11× slow motion',22,WH,.85*a)
    elif 268<=f<312:
        a=win(276,312,f,8,3);n=int(33419*e(276,300,f));o.t(96,960,f'{n:,}',84,WH,a,700);o.panel(70,866,560,1052,a);o.t(96,960,f'{n:,}',84,WH,a,700);o.t(98,1000,'water particles, each solved for',25,WH,.9*a);o.t(98,1032,'pressure, viscosity and surface tension',25,WH,.9*a)
    elif 312<=f<460:
        k=f-312;a=win(4,64,k);scalebar(o,96,960,win(4,146,k)*(1-.6*e(62,80,k)))
        if a>0:o.t(96,120,'Classic basin, cut in half',40,WH,a,650);v=win(14,64,k);[o.line(o.p((0,ya,z_)),o.p((0,.48,z_)),AM,1.4,.5*v) for ya,z_ in((.44,.85),(.305,.70))];o.dim((0,.47,.85),(0,.47,.70),e(14,26,k),'150 mm','deep',AM,v)
        b=win(70,147,k)
        if b>0:o.panel(66,64,840,184,b);o.t(96,120,'Red: water on its way to a sleeve',40,RD,b,650);o.t(96,158,'About 99% arrives as splash. About 1% runs up the arm.',26,WH,.9*b)
    elif 460<=f<532:
        k=f-460;n=int(round(322*e(2,44,k)));a=win(0,72,k,3,4);o.panel(66,40,520,300,a);o.panel(66,926,388,1040,a);o.t(96,190,str(n),150,WH,a,750);o.t(102,236,'sinks simulated',34,WH,a,500);o.t(102,272,'(8 more were impossible to reach into)',22,WH,.75*a*e(36,46,k))
        for i in range(260):
            u=i/259;st=[(0,(26,217,158)),(.25,(26,115,217)),(.55,(168,168,172)),(1,(222,50,24))];j=max(q for q in range(4) if st[q][0]<=u);j=min(j,2);v=(u-st[j][0])/(st[j+1][0]-st[j][0]);c=tuple(int(x+(y-x)*v) for x,y in zip(st[j][1],st[j+1][1]));o.d.rectangle([(96+i)*S,980*S,(97+i)*S,992*S],fill=(*c,int(255*a)))
        o.t(96,966,'Score',22,WH,.9*a);o.t(96,1020,'best',20,WH,.8*a);o.t(356,1020,'worst',20,WH,.8*a,an='rs');b=win(50,72,k,5,3)
        if b>0:
            q=o.p('best');u=e(50,58,k);bx,by=1500,170;o.ring(q,9,WH,3,b);o.line(q,(q[0]+(bx-q[0])*u,q[1]+(by+45-q[1])*u),WH,2.6,b);v=b*e(54,60,k);o.panel(bx,by-22,bx+330,by+104,v);o.t(bx+26,by+34,'This one',44,GR,v,700);o.t(bx+26,by+76,'lowest score of all',25,WH,.9*v)
    elif 532<=f<664:
        k=f-532;a=win(12,50,k)
        if a>0:o.call('hands',210,-250,'Hands','completely dry',WH,a,e(12,20,k));o.call('stream',-330,-215,'Water','completely elsewhere',CY,win(18,50,k),e(18,26,k))
    elif 664<=f<826:
        k=f-664;D,B,an=A['D'],A['B'],A['ang'];a=win(2,92,k,5,5);yb=A['rimF'][1];zf=.85-A['D']/1000
        if a>0:
            o.t(96,120,'Classic' if k<8 else 'Optimised' if k>44 else 'Classic → optimised',40,WH,a,650);yc=(A['rimF'][1]+A['rimB'][1])/2
            yo=A['rimB'][1]+.085;[o.line(o.p((0,yy,z_)),o.p((0,yo+.01,z_)),AM,1.4,.5*a) for yy,z_ in((A['rimB'][1]+.05,.85),(yc+.09,zf))];o.dim((0,yo,.85),(0,yo,zf),1,f'{D:.0f} mm','deep',AM,a);o.dim((0,A['rimF'][1],.885),(0,A['rimB'][1],.885),1,f'{B:.0f} mm','',AM,a,z=36,bg=True)
        b=win(50,158,k,6,4)
        if b>0:
            q=A['outl'];L=.115;g=math.radians(16);p0=o.p(q);v=o.p((0,q[1],q[2]-L));j=o.p((0,q[1]+L*math.sin(g),q[2]-L*math.cos(g)));u=e(50,60,k)
            if k<96:
                for i in range(0,10,2):o.line([p0[c]+(v[c]-p0[c])*i/10*u for c in(0,1)],[p0[c]+(v[c]-p0[c])*(i+1)/10*u for c in(0,1)],WH,2,.7*b)
                o.line(p0,[p0[c]+(j[c]-p0[c])*u for c in(0,1)],CY,4,b);arc=[o.p((0,q[1]+.08*math.sin(g*i/12*u),q[2]-.08*math.cos(g*i/12*u))) for i in range(13)];[o.line(arc[i],arc[i+1],CY,3,b) for i in range(12)]
                o.t(j[0]+16,(p0[1]+j[1])/2+14,'16°',46,CY,b*u,700);o.call('outl',-190,-70,'14 mm outlet','slower water at the same flow',WH,win(60,96,k),e(60,68,k),30)
            c=win(74,158,k,6,4);o.pw(96,900,[('Wall profile  s',''),('','4.80'),(' + t',''),('','4.55'),(' = 1','')],34,c);o.pw(96,940,[('Classic  s',''),('','3'),(' + t',''),('','2'),(' = 1','')],25,.85*c);o.t(96,975,'Higher powers: steeper walls,',22,WH,.85*c);o.t(96,1003,'flatter floor',22,WH,.85*c)
        if k>=96:scalebar(o,1500,985,win(98,160,k))
    elif 826<=f<892:
        k=f-826;a=win(4,64,k)
        for q,l,s_,c in(('L','Classic','150 mm deep',RD),('R','Optimised','187 mm deep, 70 mm longer',CY)):
            p=o.p(A[q]);o.t(p[0],1000,l,46,c,a,700,'ms');o.t(p[0],1036,s_,25,WH,.9*a,450,'ms')
    elif 892<=f<970:
        k=f-892;a=win(3,78,k,5,1)
        for i,(l,c,dx) in enumerate((('Classic',RD,-1),('Optimised',CY,1))):
            p=o.p(A['lev%d'%i]);x=p[0]+dx*112;an='rs' if dx<0 else 'ls';o.line((p[0]+dx*46,p[1]),(x-dx*12,p[1]),c,2.4,a);o.t(x,p[1]+20,f"{max(A['q%d'%i],0):.1f} mL",64,c,a,700,an);o.t(x,p[1]+54,l,27,WH,.9*a,500,an)
        b=win(54,78,k,3,1)
        if b>0:z=1+.5*(1-e(54,59,k));o.t(1560,330,'−64%',150*z if z>1.01 else 150,WH,b,800,'ms');o.t(1560,385,'water on sleeves',36,WH,b,500,'ms')
        o.t(96,120,'Simulated 20-second wash,',24,WH,.85*a);o.t(96,152,'mean of 15 runs per sink',24,WH,.85*a)
    elif 1050<=f:
        a=e(1050,1058,f);o.t(96,955,'The dry sleeve sink',52,WH,a,700);o.t(98,1000,'Tested in simulation only. Prototype: pending. Towel: also pending.',27,WH,.95*a)
    return o.im
def comp(src,dst,f):
    b=Image.open(f'{src}/{f:04d}.png').convert('RGB')
    if b.size!=(1920,1080):b=b.resize((1920,1080),Image.LANCZOS)
    g=draw(f).resize((1920,1080),Image.LANCZOS);al=g.getchannel('A')
    if al.getbbox():
        sh=al.filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(v*.95)));b=Image.composite(Image.new('RGB',b.size,(4,8,12)),b,sh.point(lambda v:int(v*.62)));b.paste(g.convert('RGB'),(0,0),al)
    b.save(f'{dst}/{f:04d}.png',compress_level=1)
if __name__=='__main__':
    os.makedirs(sys.argv[2],exist_ok=True);[comp(sys.argv[1],sys.argv[2],int(f)) for f in sys.argv[3:]]
