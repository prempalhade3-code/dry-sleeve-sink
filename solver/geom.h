// Parametric sink, spout, arm posture and signed-distance fields. SI units.
// x lateral, y away from the user (y=0 is the front edge), z up (z=0 is the rim plane).
#pragma once
#include <cmath>
#include <vector>
#include <map>
#include <string>
#include <algorithm>
#include <functional>
#include <thread>
struct V3{float x=0,y=0,z=0;};
inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
inline V3 operator*(V3 a,float s){return{a.x*s,a.y*s,a.z*s};}
inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float len(V3 a){return sqrtf(dot(a,a));}
inline V3 norm(V3 a){float l=len(a);return a*(1/(l>1e-12f?l:1e-12f));}
inline float clampf(float v,float a,float b){return std::min(std::max(v,a),b);}
inline float sstep(float a,float b,float x){float t=clampf((x-a)/(b-a),0,1);return t*t*(3-2*t);}
inline float smin(float a,float b,float k){float h=std::max(k-fabsf(a-b),0.f)/k;return std::min(a,b)-h*h*k*.25f;}
inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
typedef std::map<std::string,double> P;

struct Sink{
  float Ho,reach,alpha,d,Q,a,b,m,D,n,p,q,yd,lip,fd,Hrim,yc;
  Sink(){}
  Sink(P&c){auto g=[&](const char*k,double v){return (float)(c.count(k)?c[k]:v);};
    Ho=g("Ho",.11);reach=g("reach",.2);alpha=g("alpha",0)*M_PI/180;d=g("d",.012);Q=g("Q",1e-4);
    a=g("a",.23);b=g("b",.17);m=g("m",.045);D=g("D",.15);n=g("n",2.3);p=g("p",2);q=g("q",3);
    yd=g("yd",0);lip=g("lip",0);fd=g("fd",0);Hrim=g("Hrim",.85);yc=m+b;}
  V3 outlet()const{return{0,reach,Ho};}
  V3 jet()const{return{0,sinf(alpha),-cosf(alpha)};}
  float ztop(float x,float y)const{return -fd*(1-sstep(m,m+.12f,y))*(1-sstep(.13f,.21f,fabsf(x)));}
  float F(V3 v)const{float t=std::max(-v.z/D,0.f),k=v.z<0?-v.z/D:0;
    float cy=yc+yd*b*k;float s=powf(powf(fabsf(v.x)/a,n)+powf(fabsf(v.y-cy)/b,n)+1e-9f,1/n);
    s/=1-lip*expf(-(k/.14f)*(k/.14f));
    return powf(s,q)+powf(t,p)-1;}
  float cavity(V3 v)const{const float e=5e-4f;float f=F(v);
    V3 g{F({v.x+e,v.y,v.z})-F({v.x-e,v.y,v.z}),F({v.x,v.y+e,v.z})-F({v.x,v.y-e,v.z}),F({v.x,v.y,v.z+e})-F({v.x,v.y,v.z-e})};
    float G=len(g)/(2*e);return clampf(f/std::max(G,1.5f),-.06f,.06f);}
  float body(V3 v)const{float c=cavity(v),zt=ztop(v.x,v.y);
    float shell=smax(c-.011f,v.z-zt,.004f);
    float qx=fabsf(v.x)-(a+m-.03f),qy=fabsf(v.y-yc)-(b+m-.03f);
    float r=sqrtf(std::max(qx,0.f)*std::max(qx,0.f)+std::max(qy,0.f)*std::max(qy,0.f))+std::min(std::max(qx,qy),0.f)-.03f;
    float deck=smax(r,fabsf(v.z-zt+.009f)-.009f,.006f);
    return smax(smin(shell,deck,.012f),-c,.009f);}
  // spout: tube along a cubic bezier rising behind the basin and arriving along the jet axis
  V3 bez(float t)const{V3 o=outlet(),j=jet();V3 base{0,2*b+2*m-.028f,0};
    float up=std::max(Ho*1.15f,.09f)+.07f*std::max(0.f,(float)sin(alpha))*2;
    V3 c1=base+V3{0,0,up*1.25f},c2=o-j*(up*.95f);float u=1-t;
    return base*(u*u*u)+c1*(3*u*u*t)+c2*(3*u*t*t)+o*(t*t*t);}
  float spout(V3 v)const{float best=1;V3 pr=bez(0);for(int i=1;i<=40;i++){V3 c=bez(i/40.f),ab=c-pr;float h=clampf(dot(v-pr,ab)/dot(ab,ab),0,1);
      best=std::min(best,len(v-(pr+ab*h)));pr=c;}
    float r=d*.5f+.0045f;float tube=best-r;V3 o=outlet();float cut=len(v-o)<d+.012f?dot(v-o,jet()):-1.f;
    V3 rel=v-o;float ax=dot(rel,jet());float bore=len(rel-jet()*ax)-d*.5f;
    float s=smax(tube,cut,.002f);s=smax(s,-std::max(bore,-ax-.012f),.001f);
    V3 bs=bez(0);float rr=hypotf(v.x-bs.x,v.y-bs.y)-.024f;float fl=smax(rr,fabsf(v.z-.004f)-.004f,.003f);
    return smin(s,fl,.008f);}
};

struct Arm{V3 S,E,W,H,u,hu,l,w;float side,zoff;};   // shoulder, elbow, wrist, hand centre
struct Pose{Arm arm[2];float pitch,gap,lean;bool ok;};
inline Pose solvePose(const Sink&s,float stature,float shift=0,float gap0=.085f){
  Pose best;best.ok=false;
  for(float ab=.35f;ab<2.6f;ab+=.45f)for(float g=gap0;g>=.029f;g-=.01f){
    // hands sit on the falling stream, not on the outlet axis
    float U=s.Q/(M_PI*s.d*s.d/4),vz=U*cosf(s.alpha),drop=g+.036f,tt=(-vz+sqrtf(vz*vz+2*9.81f*drop))/9.81f;
    V3 hc=s.outlet()+V3{0,U*sinf(s.alpha)*tt,-drop};hc.y-=shift;
    Pose P;P.gap=g;P.ok=true;
    for(int k=0;k<2;k++){Arm&A=P.arm[k];A.side=k?-1:1;A.zoff=k?-.0165f:.0165f;
      float L1=.186f*stature,L2=.146f*stature+.052f,hip=.53f*stature,tr=.288f*stature;
      V3 H=hc+V3{0,0,A.zoff};float lean=.09f;V3 S;float D;
      for(;;lean+=.01f){S={A.side*.120f*stature,-.13f+tr*sinf(lean),hip+tr*cosf(lean)-s.Hrim};D=len(H-S);if(D<.965f*(L1+L2)||lean>1.0f)break;}
      if(lean>1.0f){P.ok=false;}
      P.lean=lean;D=std::max(D,fabsf(L1-L2)+.02f);D=std::min(D,.999f*(L1+L2));
      V3 e=norm(H-S);float aa=(L1*L1-L2*L2+D*D)/(2*D),hh=sqrtf(std::max(L1*L1-aa*aa,0.f));
      V3 pole=norm(V3{A.side*ab,-.25f,-1});V3 pd=norm(pole-e*dot(pole,e));
      A.S=S;A.H=H;A.E=S+e*aa+pd*hh;A.u=norm(H-A.E);
      A.W=H-A.u*.052f;A.l=norm(cross(A.u,V3{0,0,1}));A.w=cross(A.l,A.u);
      float t=.17f;A.hu=norm(A.u*cosf(t)-A.w*sinf(t));            // neutral wrist, hand drooping 10 deg
      if(asinf(A.u.z)*57.3f<-75)P.ok=false;
      for(float q=0;q<=1;q+=.02f){V3 c=A.W+(A.E-A.W)*q;float r=.024f+.016f*q;     // forearm must clear the front rim
        if(c.y<s.m+.05f&&c.y>-.01f&&c.z-r<s.ztop(c.x,c.y)+.010f)P.ok=false;}
    }
    P.pitch=-asinf(P.arm[0].u.z)*57.2958f;     // + : forearm falls toward the hand
    V3 hb=P.arm[1].H;if(s.F(hb-V3{0,0,.045f})>0)P.ok=false;   // knuckles clear the bowl
    if(P.ok)return P;best=P;best.ok=false;}
  return best;}
inline float capsule(V3 v,V3 a,V3 b,float r0,float r1){V3 ab=b-a;float h=clampf(dot(v-a,ab)/dot(ab,ab),0,1);return len(v-(a+ab*h))-(r0+(r1-r0)*h);}
inline float handSDF(const Arm&A,V3 v){
  V3 hl=norm(cross(A.hu,V3{0,0,1})),hw=cross(hl,A.hu);V3 r=v-A.H;float X=dot(r,hl),Y=dot(r,A.hu),Z=dot(r,hw);
  float qx=fabsf(X)-.029f,qy=fabsf(Y)-.034f,qz=fabsf(Z+.10f*X*X/.03f)-.002f;
  float palm=sqrtf(std::max(qx,0.f)*std::max(qx,0.f)+std::max(qy,0.f)*std::max(qy,0.f)+std::max(qz,0.f)*std::max(qz,0.f))+std::min(std::max(qx,std::max(qy,qz)),0.f)-.0125f;
  float best=palm;float L[4]={.066f,.075f,.070f,.054f};
  for(int i=0;i<4;i++){float fx=(-.0295f+.0197f*i)*A.side;V3 a{fx,.040f,0},b{fx*1.08f,.040f+L[i]*.52f,-.004f},c{fx*1.10f,.040f+L[i],-.016f};
    V3 p{X,Y,Z};float f=std::min(capsule(p,a,b,.0092f,.0086f),capsule(p,b,c,.0086f,.0074f));best=smin(best,f,.007f);}
  V3 p{X,Y,Z};float s=A.side;best=smin(best,capsule(p,{-s*.026f,-.028f,-.004f},{-s*.050f,.008f,-.010f},.0125f,.0100f),.012f);
  best=smin(best,capsule(p,{-s*.050f,.008f,-.010f},{-s*.054f,.036f,-.013f},.0100f,.0082f),.005f);
  // wrist and forearm: elliptical taper
  V3 fr=v-A.W;float ay=dot(fr,A.u),fx=dot(fr,A.l),fz=dot(fr,A.w);float L2=len(A.E-A.W);float h=clampf(-ay/L2,0,1);
  float bulge=sstep(0,.55f,h);float rx=.027f+.017f*bulge,rz=.0195f+.019f*bulge;float yy=ay-clampf(ay,-L2,.012f);
  float k=sqrtf((fx*fx)/(rx*rx)+(fz*fz)/(rz*rz));float dd=(k-1)*std::min(rx,rz);if(k>1)dd=sqrtf(fx*fx+fz*fz)*(1-1/k);
  dd=yy==0?dd:sqrtf(std::max(dd,0.f)*std::max(dd,0.f)+yy*yy)+std::min(dd,0.f);
  return smin(best,dd,.016f);}
const float CUFF=.080f,SLEEVE=.006f;
inline float armCoord(const Arm&A,V3 v){return dot(A.W-v,A.u);} // distance up the arm from the wrist crease
inline float armSDF(const Pose&P,V3 v){return std::min(handSDF(P.arm[0],v),handSDF(P.arm[1],v));}

struct Grid{V3 o;float dx;int nx,ny,nz;std::vector<float>f;
  void build(V3 lo,V3 hi,float d,std::function<float(V3)>fn){o=lo;dx=d;nx=ceilf((hi.x-lo.x)/d)+1;ny=ceilf((hi.y-lo.y)/d)+1;nz=ceilf((hi.z-lo.z)/d)+1;f.resize((size_t)nx*ny*nz);
    for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++)f[((size_t)k*ny+j)*nx+i]=fn({lo.x+i*d,lo.y+j*d,lo.z+k*d});}
  inline float at(V3 p,V3*g)const{float x=(p.x-o.x)/dx,y=(p.y-o.y)/dx,z=(p.z-o.z)/dx;
    x=clampf(x,0,nx-1.001f);y=clampf(y,0,ny-1.001f);z=clampf(z,0,nz-1.001f);int i=x,j=y,k=z;x-=i;y-=j;z-=k;
    const float*q=&f[((size_t)k*ny+j)*nx+i];int Y=nx,Z=nx*ny;
    float a=q[0],b=q[1],c=q[Y],d=q[Y+1],e=q[Z],f1=q[Z+1],g1=q[Z+Y],h=q[Z+Y+1];
    float l0=a+(b-a)*x,l1=c+(d-c)*x,l2=e+(f1-e)*x,l3=g1+(h-g1)*x;float m0=l0+(l1-l0)*y,m1=l2+(l3-l2)*y;
    if(g){g->z=m1-m0;g->y=(l1-l0)*(1-z)+(l3-l2)*z;float d0=b-a,d1=d-c,d2=f1-e,d3=h-g1;g->x=(d0+(d1-d0)*y)*(1-z)+(d2+(d3-d2)*y)*z;*g=norm(*g);}
    return m0+(m1-m0)*z;}
};
