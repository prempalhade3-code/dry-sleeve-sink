#include "sph.cpp"
// 1 Rayleigh droplet  2 hydrostatic column  3 free-fall jet  4 oblique jet momentum split
int main(int c,char**v){string t=v[1];float dx=atof(v[2])*1e-3f;Solver s;
 if(t=="drop"){s.init(dx);s.grav={0,0,0};float Rr=.008f,e=1.12f;for(float x=-.012;x<.012;x+=dx)for(float y=-.012;y<.012;y+=dx)for(float z=-.012;z<.012;z+=dx){float X=x*sqrtf(e),Y=y*sqrtf(e),Z=z/e;if(X*X+Y*Y+Z*Z<Rr*Rr)s.add({x,y,z},{});}
  double V=s.x.size()*dx*dx*dx;double Re=cbrt(V*3/4/M_PI);double T0=2*M_PI*sqrt(1000*Re*Re*Re/(8*.072));
  vector<double>zc;double pr=0;double pt=0;while(s.t<3*T0&&zc.size()<4){double a=0,b=0;for(auto&q:s.x){a+=q.z*q.z;b+=(q.x*q.x+q.y*q.y)/2;}double A=a/b-1;if(s.t>0&&pr*A<0)zc.push_back(pt+(s.t-pt)*pr/(pr-A));pr=A;pt=s.t;s.step();}
  double T=zc.size()>=3?zc[2]-zc[0]:-1;printf("{\"test\":\"drop\",\"dx\":%g,\"n\":%zu,\"R\":%g,\"T_theory\":%g,\"T_sph\":%g}\n",dx,s.x.size(),Re,T0,T);}
 if(t=="tank"){s.init(dx);Grid g;float L=.03f,H=.06f;g.build({-.04,-.04,-.01},{.04,.04,.1},.002,[&](V3 p){return min(min(L-fabsf(p.x),L-fabsf(p.y)),p.z);});s.wall[1]=&g;s.chi[1]=.5;
  for(float x=-L+dx/2;x<L;x+=dx)for(float y=-L+dx/2;y<L;y+=dx)for(float z=dx/2;z<H;z+=dx)s.add({x,y,z},{});
  vector<double>P(12),N(12);while(s.t<.8){s.step();if(s.t>.4)for(size_t i=0;i<s.x.size();i++){int k=s.x[i].z/.005;if(k>=0&&k<12){P[k]+=s.p[i];N[k]++;}}}
  printf("{\"test\":\"tank\",\"dx\":%g,\"z\":[",dx);for(int k=0;k<11;k++)printf("%g%s",(k+.5)*.005,k<10?",":"");printf("],\"p\":[");for(int k=0;k<11;k++)printf("%g%s",P[k]/max(N[k],1.),k<10?",":"");printf("]}\n");}
 if(t=="split"){float th=atof(v[3])*M_PI/180;s.init(dx);s.grav={0,0,0};float d=.012,U=1.6;V3 j{0,cosf(th),-sinf(th)};  // th: angle jet makes with plate
  Grid g;g.build({-.12,-.12,-.01},{.12,.12,.06},.004,[&](V3 p){return p.z;});s.wall[1]=&g;s.chi[1]=.5;s.cf=0;
  V3 e1{1,0,0},e2=cross(j,e1);V3 o=j*(-.035f/sinf(th));float em=0;double my=0,mt=0,f=0,b=0;
  while(s.t<.35){em-=U*s.dt;if(em<=0){for(float a=-d;a<d;a+=dx)for(float q=-d;q<d;q+=dx)if(a*a+q*q<d*d/4)s.add(o+e1*a+e2*q+j*(-em),j*U);em+=dx;}
   s.step();for(int i=s.x.size()-1;i>=0;i--){V3 q=s.x[i];if(q.x*q.x+q.y*q.y>.05f*.05f&&q.z<.02f){if(s.t>.12){(s.v[i].y>0?f:b)+=1;my+=s.v[i].y;mt+=len(s.v[i]);}s.removeAt(i);}}}
  // Back-flow fraction across the stagnation line; theory (inviscid sheet jet) (1-cos th)/2. Net momentum flux ratio theory: cos th
  printf("{\"test\":\"split\",\"dx\":%g,\"theta\":%g,\"back\":%g,\"mom\":%g,\"cos\":%g}\n",dx,th*57.2958,b/(f+b),my/((f+b)*U),cos(th));}
 // jet falling H onto a plate: fraction thrown off the surface (Lienhard-Liu-Gabour: <5% below omega~2100)
 if(t=="splat"){if(c>4){s.alpha=atof(v[3]);s.beta=atof(v[4]);}s.init(dx);float d=.012,U=.884,H=.25;Grid g;g.build({-.14,-.14,-.01},{.14,.14,.05},.004,[&](V3 p){return p.z;});s.wall[1]=&g;
  float em=0;double tot=0,up=0,e=0;mt19937 r(1);normal_distribution<float>N(0,1);while(s.t<.9){em-=U*s.dt;if(em<=0){for(float a=-d;a<d;a+=dx)for(float q=-d;q<d;q+=dx)if(a*a+q*q<d*d/4){s.add({a,q,H-em},V3{0,0,-U}+V3{N(r),N(r),N(r)}*(.015f*U));}em+=dx;}
   s.step();for(int i=s.x.size()-1;i>=0;i--){V3 q=s.x[i];float rr=sqrtf(q.x*q.x+q.y*q.y);bool u=q.z>.015f&&rr>.03f;if(rr>.12f||u){if(s.t>.4){tot++;up+=u;}s.removeAt(i);}}}
  double Uj=sqrt(U*U+2*9.81*H),dj=d*sqrt(U/Uj),We=1000*Uj*Uj*dj/.072;printf("{\"test\":\"splat\",\"dx\":%g,\"alpha\":%g,\"beta\":%g,\"We\":%.0f,\"omega\":%.0f,\"thrown\":%.4f}\n",dx,s.alpha,s.beta,We,We*exp(.971/sqrt(We)*H/dj),up/tot);}
}
