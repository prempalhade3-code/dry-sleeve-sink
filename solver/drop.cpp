#include "sph.cpp"
int main(int c,char**v){float dx=atof(v[1])*1e-3f;Solver s;if(c>4)s.scal=atof(v[4]);s.init(dx);s.grav={0,0,0};s.alpha=atof(v[2]);float amp=atof(v[3]);float Rr=.008f;
 for(float x=-Rr+dx/2;x<Rr;x+=dx)for(float y=-Rr+dx/2;y<Rr;y+=dx)for(float z=-Rr+dx/2;z<Rr;z+=dx)if(x*x+y*y+z*z<Rr*Rr)s.add({x,y,z},{});
 while(s.t<.05)s.step();                                  // relax to equilibrium
 double r2=0;for(auto&q:s.x)r2+=dot(q,q);double Re=sqrt(r2/s.x.size()*5/3),pm=0;int k=0;for(size_t i=0;i<s.x.size();i++)if(len(s.x[i])<.5*Re){pm+=s.p[i];k++;}
 for(size_t i=0;i<s.x.size();i++){s.v[i]={-s.x[i].x*amp,-s.x[i].y*amp,2*s.x[i].z*amp};}   // mode-2 kick
 double t0=s.t,nx=0;printf("%g %g %g %g 0\n",dx,Re,pm/k,2*.072/Re);
 while(s.t-t0<.32){if(s.t-t0>=nx){double a=0,b=0;for(auto&q:s.x){a+=q.z*q.z;b+=(q.x*q.x+q.y*q.y)/2;}printf("%.4f %.5f\n",s.t-t0,a/b-1);nx+=.004;}s.step();}}
