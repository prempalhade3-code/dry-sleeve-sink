// Surface-nets mesher for the exact geometry the solver sees. Writes parts with position(int16) normal(int8) ao(uint8) index(uint32).
#include "geom.h"
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <cstdint>
using namespace std;
typedef function<float(V3)> Fn;
struct M{string name;vector<int16_t>p;vector<int8_t>n;vector<uint32_t>i;};
const float SC=40000;   // int16 units per metre (0.025 mm), range +-0.82 m
M mesh(string name,Fn f,V3 lo,V3 hi,float d,Fn ao,int mode=0){ // mode 1: keep x<=0 half and cap it
  Grid g;g.o=lo;g.dx=d;g.nx=ceilf((hi.x-lo.x)/d)+1;g.ny=ceilf((hi.y-lo.y)/d)+1;g.nz=ceilf((hi.z-lo.z)/d)+1;g.f.resize((size_t)g.nx*g.ny*g.nz);
  vector<thread>T;for(int t=0;t<4;t++)T.emplace_back([&,t]{for(int k=t;k<g.nz;k+=4)for(int j=0;j<g.ny;j++)for(int i=0;i<g.nx;i++)g.f[((size_t)k*g.ny+j)*g.nx+i]=f({lo.x+i*d,lo.y+j*d,lo.z+k*d});});for(auto&t:T)t.join();
  M m;m.name=name;int X=g.nx,Y=g.ny,Z=g.nz;vector<int>id((size_t)X*Y*Z,-1);auto at=[&](int i,int j,int k){return g.f[((size_t)k*Y+j)*X+i];};vector<V3>P;
  for(int k=0;k<Z-1;k++)for(int j=0;j<Y-1;j++)for(int i=0;i<X-1;i++){float v[8];int s=0;for(int c=0;c<8;c++){v[c]=at(i+(c&1),j+(c>>1&1),k+(c>>2));s+=v[c]<0;}if(s==0||s==8)continue;
    V3 q;int n=0;for(int a=0;a<8;a++)for(int b=0;b<3;b++){int c=a|(1<<b);if(c==a||(v[a]<0)==(v[c]<0))continue;float t=v[a]/(v[a]-v[c]);V3 A{(float)(a&1),(float)(a>>1&1),(float)(a>>2)},B{(float)(c&1),(float)(c>>1&1),(float)(c>>2)};q=q+A+(B-A)*t;n++;}
    q=q*(1.f/n);id[((size_t)k*Y+j)*X+i]=P.size();P.push_back({lo.x+(i+q.x)*d,lo.y+(j+q.y)*d,lo.z+(k+q.z)*d});}
  m.p.resize(P.size()*3);m.n.resize(P.size()*4);
  auto grad=[&](V3 v){float e=.0006f;return norm(V3{f({v.x+e,v.y,v.z})-f({v.x-e,v.y,v.z}),f({v.x,v.y+e,v.z})-f({v.x,v.y-e,v.z}),f({v.x,v.y,v.z+e})-f({v.x,v.y,v.z-e})});};
  T.clear();for(int t=0;t<4;t++)T.emplace_back([&,t]{for(size_t a=t;a<P.size();a+=4){V3 v=P[a];V3 n=grad(v);for(int r=0;r<3;r++){float s=f(v);v=v-n*clampf(s,-.4f*d,.4f*d);n=grad(v);}
    if(mode==1&&fabsf(v.x)<d*.6f){v.x=0;}
    float o=0,w=1;for(int r=1;r<=6;r++){float h=.0035f*r*r*.55f;o+=w*max(0.f,h-ao(v+n*h))/h;w*=.78f;}o=exp(-.62f*o);
    m.p[a*3]=lround(clampf(v.x*SC,-32767,32767));m.p[a*3+1]=lround(clampf(v.y*SC,-32767,32767));m.p[a*3+2]=lround(clampf(v.z*SC,-32767,32767));m.n[a*4]=n.x*127;m.n[a*4+1]=n.y*127;m.n[a*4+2]=n.z*127;m.n[a*4+3]=clampf(o,0,1)*127;}});for(auto&t:T)t.join();
  auto I=[&](int i,int j,int k){return id[((size_t)k*Y+j)*X+i];};
  auto quad=[&](int a,int b,int c,int e,bool fl){if(a<0||b<0||c<0||e<0)return;if(mode==1&&!m.p[a*3]&&!m.p[b*3]&&!m.p[c*3]&&!m.p[e*3]&&0)return;uint32_t q[6]={(uint32_t)a,(uint32_t)b,(uint32_t)c,(uint32_t)a,(uint32_t)c,(uint32_t)e};if(fl){swap(q[1],q[2]);swap(q[4],q[5]);}for(auto t:q)m.i.push_back(t);};
  for(int k=1;k<Z-1;k++)for(int j=1;j<Y-1;j++)for(int i=1;i<X-1;i++){bool s=at(i,j,k)<0;
    if(s!=(at(i+1,j,k)<0))quad(I(i,j-1,k-1),I(i,j,k-1),I(i,j,k),I(i,j-1,k),!s);
    if(s!=(at(i,j+1,k)<0))quad(I(i-1,j,k-1),I(i,j,k-1),I(i,j,k),I(i-1,j,k),s);
    if(s!=(at(i,j,k+1)<0))quad(I(i-1,j-1,k),I(i,j-1,k),I(i,j,k),I(i-1,j,k),!s);}
  return m;}
M capMesh(Fn f,float y0,float y1,float z0,float z1,float d){M m;m.name="cap";auto put=[&](V3 q){m.p.push_back(0);m.p.push_back(lround(q.y*SC));m.p.push_back(lround(q.z*SC));m.n.insert(m.n.end(),{127,0,0,127});return (uint32_t)(m.p.size()/3-1);};
  for(float y=y0;y<y1;y+=d)for(float z=z0;z<z1;z+=d){V3 c[4]={{0,y,z},{0,y+d,z},{0,y+d,z+d},{0,y,z+d}};float v[4];int s=0;for(int k=0;k<4;k++){v[k]=f(c[k]);s+=v[k]<0;}if(!s)continue;vector<uint32_t>g;for(int k=0;k<4;k++){int n=(k+1)%4;if(v[k]<0)g.push_back(put(c[k]));if((v[k]<0)!=(v[n]<0))g.push_back(put(c[k]+(c[n]-c[k])*(v[k]/(v[k]-v[n]))));}
    for(size_t k=2;k<g.size();k++){m.i.push_back(g[0]);m.i.push_back(g[k-1]);m.i.push_back(g[k]);}}return m;}
int main(int c,char**v){P p;string out;for(int i=1;i<c;i++){string s=v[i];auto e=s.find('=');if(s.substr(0,e)=="out")out=s.substr(e+1);else p[s.substr(0,e)]=atof(s.substr(e+1).c_str());}
  Sink K(p);float d=p.count("res")?p["res"]*1e-3:.003;Pose Q=solvePose(K,p.count("stature")?p["stature"]:1.67);
  auto sleeve=[&](V3 x){float b=1;for(int k=0;k<2;k++){const Arm&A=Q.arm[k];V3 cu=A.W-A.u*CUFF;float s0=armCoord(A,x);float L=len(A.E-A.W);
      float h=clampf(s0/L,0,1),bl=sstep(0,.55f,h);V3 ax=A.W-A.u*clampf(s0,CUFF,L);float r=.027f+.0165f*bl+SLEEVE+.0025f+.0016f*sinf(s0*260+3*sinf(s0*70+atan2f(dot(x-ax,A.l),dot(x-ax,A.w))))*sstep(CUFF+.012f,CUFF+.05f,s0)+.0022f*(1-sstep(CUFF+.012f,CUFF+.018f,s0));
      float t=len(x-ax)-r;t=smax(t,CUFF-s0,.004f);V3 up=norm(A.S-A.E);float t2=capsule(x,A.E,A.E+up*.13f,r,.053f);t2=smax(t2,dot(x-A.E,up)-.11f,.006f);
      // hollow at the cuff
      float bore=max(len(x-ax)-(r-.0055f),s0-CUFF-.02f);t=max(smin(t,t2,.02f),-bore);b=min(b,t);}return b;};
  auto skin=[&](V3 x){float b=1;for(int k=0;k<2;k++){float s0=armCoord(Q.arm[k],x);b=min(b,smax(handSDF(Q.arm[k],x),s0-CUFF-.03f,.002f));}return b;};
  Fn body=[&](V3 x){return K.body(x);},sp=[&](V3 x){return K.spout(x);};
  Fn scene=[&](V3 x){return min(min(x.z<.06f?K.body(x):.06f,K.spout(x)),armSDF(Q,x));},noarm=[&](V3 x){return min(K.body(x),K.spout(x));};
  float W=K.a+K.m+.02f,Y=2*(K.b+K.m)+.02f;vector<M>R;
  R.push_back(mesh("body",body,{-W,-.02f,-K.D-.03f},{d*3,Y,.03f},d,noarm));R.push_back(capMesh(body,-.02f,Y,-K.D-.03f,.03f,.0015f));
  R.push_back(mesh("spout",sp,{-.035f,K.reach-.2f,-.012f},{.035f,Y+.02f,K.Ho+.22f},.0021f,noarm));
  V3 l{9,9,9},h{-9,-9,-9};for(int k=0;k<2;k++)for(V3 q:{Q.arm[k].W-Q.arm[k].u*(CUFF+.05f),Q.arm[k].H+Q.arm[k].hu*.15f}){l={min(l.x,q.x),min(l.y,q.y),min(l.z,q.z)};h={max(h.x,q.x),max(h.y,q.y),max(h.z,q.z)};}
  V3 pad{.07f,.07f,.07f};R.push_back(mesh("skin",skin,l-pad,h+pad,.0024f,scene));
  l={9,9,9};h={-9,-9,-9};for(int k=0;k<2;k++)for(V3 q:{Q.arm[k].W-Q.arm[k].u*CUFF,Q.arm[k].E,Q.arm[k].E+norm(Q.arm[k].S-Q.arm[k].E)*.13f}){l={min(l.x,q.x),min(l.y,q.y),min(l.z,q.z)};h={max(h.x,q.x),max(h.y,q.y),max(h.z,q.z)};}
  R.push_back(mesh("sleeve",sleeve,l-pad,h+pad,.003f,[&](V3 x){return min(sleeve(x),armSDF(Q,x));}));
  FILE*f=fopen(out.c_str(),"wb");string hd="{\"scale\":40000,\"pitch\":"+to_string(Q.pitch)+",\"parts\":[";for(size_t i=0;i<R.size();i++)hd+=string(i?",":"")+"{\"name\":\""+R[i].name+"\",\"v\":"+to_string(R[i].p.size()/3)+",\"i\":"+to_string(R[i].i.size())+"}";
  hd+="],\"arm\":[";for(int k=0;k<2;k++){const Arm&A=Q.arm[k];char b[300];snprintf(b,300,"%s{\"S\":[%f,%f,%f],\"E\":[%f,%f,%f],\"W\":[%f,%f,%f],\"H\":[%f,%f,%f]}",k?",":"",A.S.x,A.S.y,A.S.z,A.E.x,A.E.y,A.E.z,A.W.x,A.W.y,A.W.z,A.H.x,A.H.y,A.H.z);hd+=b;}hd+="]}";while((hd.size()+4)%4)hd+=" ";
  uint32_t n=hd.size();fwrite(&n,4,1,f);fwrite(hd.data(),1,n,f);
  for(auto&m:R){while(m.p.size()%2)m.p.push_back(0);fwrite(m.p.data(),2,m.p.size(),f);fwrite(m.n.data(),1,m.n.size(),f);fwrite(m.i.data(),4,m.i.size(),f);}
  fclose(f);puts(hd.c_str());}
