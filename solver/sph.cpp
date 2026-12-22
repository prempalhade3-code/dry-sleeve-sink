// delta-WCSPH free-surface solver with pairwise-force surface tension and SDF walls.
//  - Wendland C2 kernel, linear EOS, symmetric pair list (Verlet skin)
//  - walls: analytic half-space integrals of the kernel (density, pressure) and of the cohesion force (wetting)
//  - contact angle through the Young-Dupre ratio (1+cos th)/2
#include "geom.h"
#include <cstdio>
#include <cstring>
#include <random>
#include <fstream>
using namespace std;
struct Solver{
  float dx,h,R,c0=20,rho0=1000,m,alpha=.05f,delta=.1f,sigma=.072f,scal=.33f,gam=0,cf=.02f,kpen=20,beta=3,dt;V3 grav{0,0,-9.81f};
  float chi[2]={.80f,.90f};             // [0] skin (~53 deg), [1] glazed ceramic (~37 deg)
  vector<V3>x,v,a,x0;vector<float>rho,dr,p;vector<int>id;vector<float>tArm;int next=0;
  vector<pair<int,int>>pl;bool dirty=true;float skin;
  static const int NT=512;float tA[NT+1],tC[NT+1],kA;double t=0;
  const Grid*wall[2]={0,0};
  float W(float r){float q=r/h;if(q>=2)return 0;float s=1-.5f*q;return 21/(16*M_PI*h*h*h)*s*s*s*s*(2*q+1);}
  float C(float r){if(r>=R)return 0;float u=(R-r)*(R-r)*(R-r)*r*r*r,k=32/(M_PI*powf(R,9));return 2*r>R?k*u:k*(2*u-powf(R,6)/64);}
  void init(float d){dx=d;h=1.2f*dx;R=2*h;m=rho0*dx*dx*dx;skin=.24f*R;dt=.32f*h/(c0+2.5f);
    double I=0;int N=4000;for(int i=0;i<N;i++){float r=(i+.5f)*R/N;I+=pow(r,4)*C(r)*R/N;}
    gam=scal*sigma/(M_PI/8*rho0*rho0*I);
    // plane integral of W, and half-space integral of the cohesion force
    for(int i=0;i<=NT;i++){float z=R*i/NT;double A=0,F=0;int M=600;
      for(int j=0;j<M;j++){float r=(j+.5f)*R/M;A+=2*M_PI*r*W(sqrtf(r*r+z*z))*R/M;}
      // force from shell radius s: cap beyond plane: int cos = pi*(s^2-z^2)
      for(int j=0;j<M;j++){float s=z+(j+.5f)*(R-z)/M;F+=C(s)*M_PI*(s*s-z*z)*(R-z)/M;}
      tA[i]=A;tC[i]=F*rho0*gam;}
    kA=NT/R;}
  float tab(const float*T,float d){float u=clampf(d,0,R*.9999f)*kA;int i=u;u-=i;return T[i]+(T[i+1]-T[i])*u;}
  void add(V3 X,V3 V){x.push_back(X);v.push_back(V);a.push_back({});x0.push_back(X);rho.push_back(rho0);dr.push_back(0);p.push_back(0);id.push_back(next++);tArm.push_back(-9);dirty=true;}
  void removeAt(int i){int l=x.size()-1;x[i]=x[l];v[i]=v[l];rho[i]=rho[l];p[i]=p[l];id[i]=id[l];tArm[i]=tArm[l];
    x.pop_back();v.pop_back();a.pop_back();x0.pop_back();rho.pop_back();dr.pop_back();p.pop_back();id.pop_back();tArm.pop_back();dirty=true;}
  vector<int>head,nxt;
  template<class T>void perm(vector<T>&A,vector<int>&o){vector<T>B(A.size());for(size_t i=0;i<o.size();i++)B[i]=A[o[i]];A.swap(B);}
  void rebuild(){int n=x.size();pl.clear();dirty=false;if(!n)return;float S=R+skin;V3 lo=x[0],hi=x[0];for(auto&q:x){lo={min(lo.x,q.x),min(lo.y,q.y),min(lo.z,q.z)};hi={max(hi.x,q.x),max(hi.y,q.y),max(hi.z,q.z)};}
    int nx=(hi.x-lo.x)/S+1,ny=(hi.y-lo.y)/S+1,nz=(hi.z-lo.z)/S+1;
    auto cell=[&](V3 q){return (int((q.z-lo.z)/S)*ny+int((q.y-lo.y)/S))*nx+int((q.x-lo.x)/S);};
    vector<int>key(n),cnt(nx*ny*nz+1,0),o(n);for(int i=0;i<n;i++){key[i]=cell(x[i]);cnt[key[i]+1]++;}
    for(size_t i=1;i<cnt.size();i++)cnt[i]+=cnt[i-1];{auto c=cnt;for(int i=0;i<n;i++)o[c[key[i]]++]=i;}
    perm(x,o);perm(v,o);perm(rho,o);perm(p,o);perm(id,o);perm(tArm,o);x0=x;
    float S2=S*S;
    for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){int A=(k*ny+j)*nx+i;if(cnt[A]==cnt[A+1])continue;
      for(int s=0;s<14;s++){static const int N[14][3]={{0,0,0},{1,0,0},{-1,1,0},{0,1,0},{1,1,0},{-1,-1,1},{0,-1,1},{1,-1,1},{-1,0,1},{0,0,1},{1,0,1},{-1,1,1},{0,1,1},{1,1,1}};
        int I=i+N[s][0],J=j+N[s][1],K=k+N[s][2];if(I<0||J<0||I>=nx||J>=ny||K>=nz)continue;int B=(K*ny+J)*nx+I;
        for(int q=cnt[A];q<cnt[A+1];q++)for(int w=s?cnt[B]:q+1;w<cnt[B+1];w++){V3 e=x[q]-x[w];if(dot(e,e)<S2)pl.push_back({q,w});}}}}
  void step(){int n=x.size();float sk2=skin*skin*.25f;if(!dirty)for(int i=0;i<n;i++){V3 e=x[i]-x0[i];if(dot(e,e)>sk2){dirty=true;break;}}
    if(dirty)rebuild();
    for(int i=0;i<n;i++){a[i]=grav;dr[i]=0;p[i]=c0*c0*max(rho[i]-rho0,0.f);}
    const float R2=R*R,cg=-5*21/(16*M_PI*powf(h,5)),kc=32/(M_PI*powf(R,9)),kr=powf(R,6)/64,vis=alpha*h*c0,dd=2*delta*h*c0,ir2=1/(rho0*rho0);
    for(auto&P:pl){int i=P.first,j=P.second;float ex=x[i].x-x[j].x,ey=x[i].y-x[j].y,ez=x[i].z-x[j].z;float r2=ex*ex+ey*ey+ez*ez;if(r2>=R2||r2<1e-16f)continue;
      float r=sqrtf(r2),q=1-.5f*r/h;float gw=cg*q*q*q;   // gradW = gw * e
      float ux=v[i].x-v[j].x,uy=v[i].y-v[j].y,uz=v[i].z-v[j].z;float ue=ux*ex+uy*ey+uz*ez;
      float dv=m*ue*gw;float dif=dd*(rho[i]-rho[j])*gw*m/rho0;      // e.gradW/(r^2) = gw
      dr[i]+=dv+dif;dr[j]+=dv-dif;
      float s=R-r,u=s*s*s*r2*r;float co=kc*(2*r>R?u:2*u-kr);
      float f=-m*((p[i]+p[j])*ir2)*gw+m*vis*ue/(r2+.01f*h*h)/rho0*gw-gam*m*co/r;
      a[i].x+=f*ex;a[i].y+=f*ey;a[i].z+=f*ez;a[j].x-=f*ex;a[j].y-=f*ey;a[j].z-=f*ez;}
    for(int w=0;w<2;w++)if(wall[w])for(int i=0;i<n;i++){float d=wall[w]->at(x[i],0);if(d>=R)continue;V3 g;d=wall[w]->at(x[i],&g);d+=0;
      float dm=max(d,0.f);float A=tab(tA,dm);float vn=dot(v[i],g);
      dr[i]+=-rho0*vn*A;                                            // wall as fluid at rest
      float f=2*p[i]/rho0*A-chi[w]*tab(tC,dm);
      if(d<.45f*dx)f+=(.45f*dx-d)*kpen/dt-(vn<0?vn:0)*.5f/dt;
      a[i]=a[i]+g*f;
      if(d<1.2f*dx)a[i]=a[i]-g*(vn*min(beta*fabsf(vn)/dx,.3f/dt));   // inelastic impact, quadratic in normal speed
      if(d<1.1f*dx){V3 vt=v[i]-g*vn;float s=len(vt);float k=min(.5f*cf*s/dx+3e-6f/(dx*dx),.2f/dt);a[i]=a[i]-vt*k;if(w==0)tArm[i]=t;}}
    for(int i=0;i<n;i++){V3 A=a[i];float l=len(A);if(l>2e4f)A=A*(2e4f/l);v[i]=v[i]+A*dt;float s=len(v[i]);if(s>6)v[i]=v[i]*(6/s);x[i]=x[i]+v[i]*dt;rho[i]=clampf(rho[i]+dr[i]*dt,rho0,rho0*1.12f);}
    t+=dt;}
};
