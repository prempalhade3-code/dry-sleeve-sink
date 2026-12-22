// high-res float mesh of the exact solver geometry. out: int nv,ni; float pos[nv*3], nrm[nv*3]; int idx (quads)
#include "geom.h"
#include <cstdio>
#include <cstring>
using namespace std;typedef function<float(V3)> Fn;
void mesh(string out,Fn f,V3 lo,V3 hi,float d){Grid g;g.o=lo;g.dx=d;g.nx=ceilf((hi.x-lo.x)/d)+1;g.ny=ceilf((hi.y-lo.y)/d)+1;g.nz=ceilf((hi.z-lo.z)/d)+1;int X=g.nx,Y=g.ny,Z=g.nz;g.f.resize((size_t)X*Y*Z);
 vector<thread>T;for(int t=0;t<6;t++)T.emplace_back([&,t]{for(int k=t;k<Z;k+=6)for(int j=0;j<Y;j++)for(int i=0;i<X;i++)g.f[((size_t)k*Y+j)*X+i]=f({lo.x+i*d,lo.y+j*d,lo.z+k*d});});for(auto&t:T)t.join();
 auto at=[&](int i,int j,int k){return g.f[((size_t)k*Y+j)*X+i];};vector<int>id((size_t)X*Y*Z,-1);vector<V3>P;
 for(int k=0;k<Z-1;k++)for(int j=0;j<Y-1;j++)for(int i=0;i<X-1;i++){float v[8];int s=0;for(int c=0;c<8;c++){v[c]=at(i+(c&1),j+(c>>1&1),k+(c>>2));s+=v[c]<0;}if(!s||s==8)continue;V3 q;int n=0;
  for(int a=0;a<8;a++)for(int b=0;b<3;b++){int c=a|(1<<b);if(c==a||(v[a]<0)==(v[c]<0))continue;float t=v[a]/(v[a]-v[c]);V3 A{(float)(a&1),(float)(a>>1&1),(float)(a>>2)},B{(float)(c&1),(float)(c>>1&1),(float)(c>>2)};q=q+A+(B-A)*t;n++;}
  q=q*(1.f/n);id[((size_t)k*Y+j)*X+i]=P.size();P.push_back({lo.x+(i+q.x)*d,lo.y+(j+q.y)*d,lo.z+(k+q.z)*d});}
 vector<V3>N(P.size());auto grad=[&](V3 v){float e=.0007f;return norm(V3{f({v.x+e,v.y,v.z})-f({v.x-e,v.y,v.z}),f({v.x,v.y+e,v.z})-f({v.x,v.y-e,v.z}),f({v.x,v.y,v.z+e})-f({v.x,v.y,v.z-e})});};
 T.clear();for(int t=0;t<6;t++)T.emplace_back([&,t]{for(size_t a=t;a<P.size();a+=6){V3 v=P[a],n=grad(v);for(int r=0;r<4;r++){v=v-n*clampf(f(v),-.4f*d,.4f*d);n=grad(v);}P[a]=v;N[a]=n;}});for(auto&t:T)t.join();
 vector<int>Q;auto I=[&](int i,int j,int k){return id[((size_t)k*Y+j)*X+i];};auto quad=[&](int a,int b,int c,int e,bool fl){if(a<0||b<0||c<0||e<0)return;if(fl)swap(b,e);Q.insert(Q.end(),{a,b,c,e});};
 for(int k=1;k<Z-1;k++)for(int j=1;j<Y-1;j++)for(int i=1;i<X-1;i++){bool s=at(i,j,k)<0;
  if(s!=(at(i+1,j,k)<0))quad(I(i,j-1,k-1),I(i,j,k-1),I(i,j,k),I(i,j-1,k),!s);if(s!=(at(i,j+1,k)<0))quad(I(i-1,j,k-1),I(i,j,k-1),I(i,j,k),I(i-1,j,k),s);if(s!=(at(i,j,k+1)<0))quad(I(i-1,j-1,k),I(i,j-1,k),I(i,j,k),I(i-1,j,k),!s);}
 FILE*o=fopen(out.c_str(),"wb");int h[2]={(int)P.size(),(int)Q.size()};fwrite(h,4,2,o);fwrite(P.data(),12,P.size(),o);fwrite(N.data(),12,N.size(),o);fwrite(Q.data(),4,Q.size(),o);fclose(o);}
int main(int c,char**v){P p;string out;for(int i=1;i<c;i++){string s=v[i];auto e=s.find('=');if(s.substr(0,e)=="out")out=s.substr(e+1);else p[s.substr(0,e)]=atof(s.substr(e+1).c_str());}
 Sink K(p);float d=(p.count("res")?p["res"]:2)*1e-3;float W=K.a+K.m+.01f,Y=2*(K.b+K.m)+.01f;Pose Q=solvePose(K,p.count("stature")?p["stature"]:1.72);
 mesh(out+".body",[&](V3 x){return K.body(x);},{-W,-.01f,-K.D-.02f},{W,Y,.012f},d);
 if(!p.count("nospout"))mesh(out+".spout",[&](V3 x){return K.spout(x);},{-.032f,K.reach-.05f,-.008f},{.032f,Y+.12f,K.Ho+.24f},d*.55f);
 V3 o=K.outlet(),j=K.jet();printf("{\"ok\":%d,\"pitch\":%f,\"gap\":%f,\"lean\":%f,\"a\":%f,\"b\":%f,\"m\":%f,\"D\":%f,\"Hrim\":%f,\"yc\":%f,\"o\":[%f,%f,%f],\"j\":[%f,%f,%f],\"arm\":[",Q.ok,Q.pitch,Q.gap,Q.lean,K.a,K.b,K.m,K.D,K.Hrim,K.yc,o.x,o.y,o.z,j.x,j.y,j.z);
 for(int k=0;k<2;k++){printf("%s{",k?",":"");const Arm&A=Q.arm[k];const char*nm[]={"S","E","W","H","u","hu"};V3 vv[]={A.S,A.E,A.W,A.H,A.u,A.hu};for(int q=0;q<6;q++)printf("%s\"%s\":[%f,%f,%f]",q?",":"",nm[q],vv[q].x,vv[q].y,vv[q].z);printf("}");}puts("]}");}
