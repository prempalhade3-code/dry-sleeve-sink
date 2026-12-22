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
