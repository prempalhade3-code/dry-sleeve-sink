// One hand-wash simulation. key=value args: any Sink parameter, plus dx(mm) stature shift(m) T seed frames=path field=path
#include "sph.cpp"
#include <chrono>
int main(int argc,char**argv){P c;string frames,field,armfile;for(int i=1;i<argc;i++){string s=argv[i];auto e=s.find('=');string k=s.substr(0,e),w=s.substr(e+1);if(k=="frames")frames=w;else if(k=="field")field=w;else if(k=="arm")armfile=w;else c[k]=atof(w.c_str());}
 auto g=[&](const char*k,double v){return (float)(c.count(k)?c[k]:v);};
 Sink K(c);float dx=g("dx",3.5)*1e-3f,T=g("T",1.6),t0=.5f,gd=g("grid",4)*1e-3f;int seed=g("seed",1);float fps=g("fps",90),f0=g("f0",.7);
 Pose P=solvePose(K,g("stature",1.67),g("shift",0));
 if(!P.ok&&!c.count("force")){printf("{\"ok\":false,\"pitch\":%.2f}\n",P.pitch);return 0;}
 if(c.count("poseonly")){printf("{\"ok\":true,\"pitch\":%.2f,\"gap\":%.3f,\"lean\":%.2f}\n",P.pitch,P.gap,P.lean);return 0;}
 float topz=max(K.Ho,P.arm[0].H.z)+.16f;V3 lo{-(K.a+K.m+.03f),-.16f,-K.D-.02f},hi{-lo.x,2*(K.b+K.m)+.04f,topz};
 for(int k=0;k<2;k++)hi.z=max(hi.z,(P.arm[k].W+(P.arm[k].E-P.arm[k].W)*.6f).z+.06f);
 Grid ga,gb;{thread th([&]{ga.build(lo,hi,gd,[&](V3 v){return armSDF(P,v);});});V3 bh=hi;bh.z=.045f;float ct=g("counter",0);gb.build(lo,bh,gd,[&](V3 v){float b=K.body(v);if(ct>0){float o=max(fabsf(v.x)-(K.a+K.m),fabsf(v.y-K.yc)-(K.b+K.m));float slab=max(fabsf(v.z+.03f)-.012f,-o-.002f);b=min(b,slab);}return b;});th.join();}
 if(armfile.size()){Grid e;FILE*q=fopen(armfile.c_str(),"rb");int n[3];float b[4];if(!q||fread(n,4,3,q)!=3||fread(b,4,4,q)!=4){puts("bad arm file");return 1;}e.nx=n[0];e.ny=n[1];e.nz=n[2];e.o={b[0],b[1],b[2]};e.dx=b[3];e.f.resize((size_t)n[0]*n[1]*n[2]);if(fread(e.f.data(),4,e.f.size(),q)!=e.f.size())return 1;fclose(q);
   V3 eh{e.o.x+(e.nx-1.01f)*e.dx,e.o.y+(e.ny-1.01f)*e.dx,e.o.z+(e.nz-1.01f)*e.dx};size_t m=0;for(int k=0;k<ga.nz;k++)for(int j=0;j<ga.ny;j++)for(int i=0;i<ga.nx;i++,m++){V3 v{ga.o.x+i*ga.dx,ga.o.y+j*ga.dx,ga.o.z+k*ga.dx};bool in=v.x>e.o.x&&v.y>e.o.y&&v.z>e.o.z&&v.x<eh.x&&v.y<eh.y&&v.z<eh.z;ga.f[m]=in?e.at(v,0):.05f;}}
 Solver s;s.init(dx);s.wall[0]=&ga;s.wall[1]=&gb;if(c.count("noarm"))s.wall[0]=0;if(c.count("nobasin"))s.wall[1]=0;if(c.count("hand1"))ga.build(lo,hi,gd,[&](V3 v){return handSDF(P.arm[0],v);});if(c.count("ball"))ga.build(lo,hi,gd,[&](V3 v){return len(v-P.arm[0].H)-.035f;});if(c.count("cs"))s.chi[0]=s.chi[1]=c["cs"];mt19937 rng(seed);normal_distribution<float>N(0,1);
 V3 o=K.outlet(),j=K.jet(),e1{1,0,0},e2=cross(j,e1);vector<pair<float,float>>pat;float ox=.25f*dx*(seed%2),r0=K.d/2;
 {float best=1e9;for(float rr=r0*.8f;rr<r0*1.25f;rr+=r0*.01f){vector<pair<float,float>>q;for(int a=-20;a<=20;a++)for(int b=-20;b<=20;b++){float X=(a+(b&1)*.5f)*dx*1.0746f+ox,Y=b*dx*.9306f;if(X*X+Y*Y<rr*rr)q.push_back({X,Y});}
   float er=std::abs(q.size()*dx*dx-M_PI*r0*r0);if(q.size()&&er<best){best=er;pat=q;}}}
 float U=K.Q/(M_PI*r0*r0),gapL=pat.size()*dx*dx*dx/(M_PI*r0*r0),em=0;     // exact flow rate and velocity
 float dy=K.yc+K.yd*K.b,ddx=g("drainx",0);map<int,int>dummy;vector<unsigned char>fate,hit;double nh=0,na=0;double cnt[6]={0},all[6]={0};
 int fn=0;FILE*ff=frames.size()?fopen(frames.c_str(),"wb"):0;
 int fy=ceil((hi.y-lo.y)/.003),fz=ceil((hi.z-lo.z)/.003);vector<float>FW,FV,FU,FP;if(field.size()){FW.assign(fy*fz,0);FV=FU=FP=FW;}
for(auto k:{"alphav","cf","kpen","scal"})if(c.count(k)){if(!strcmp(k,"alphav"))s.alpha=c[k];if(!strcmp(k,"cf"))s.cf=c[k];if(!strcmp(k,"kpen"))s.kpen=c[k];if(!strcmp(k,"scal")){s.scal=c[k];}}
 double E1=0;long E2=0;
 auto tic=chrono::steady_clock::now();int st=0;size_t mx=0;double wet=0;
 while(s.t<T){em+=U*s.dt;while(em>=gapL){em-=gapL;for(auto&q:pat)s.add(o+e1*q.first+e2*q.second+j*em,j*U+V3{N(rng),N(rng),N(rng)}*(.015f*U));}
  s.step();st++;
  if(c.count("dbg")){static vector<char>seen;seen.resize(s.next,0);for(size_t i=0;i<s.x.size();i++){float e=.5f*dot(s.v[i],s.v[i])+9.81f*(s.x[i].z-K.Ho);if(e>.8f&&!seen[s.id[i]]){seen[s.id[i]]=1;V3 G;float d=gb.at(s.x[i],&G);
    fprintf(stderr,"%.3f %.4f %.4f %.4f da=%.2f db=%.2f v=%.2f %.2f %.2f rho=%.3f n=%.2f %.2f %.2f\n",s.t,s.x[i].x,s.x[i].y,s.x[i].z,ga.at(s.x[i],0)/dx,d/dx,s.v[i].x,s.v[i].y,s.v[i].z,s.rho[i]/1000,G.x,G.y,G.z);}}}
fate.resize(s.next,0);hit.resize(s.next,0);mx=max(mx,s.x.size());
  if(st%4==0)for(int i=(int)s.x.size()-1;i>=0;i--){V3 q=s.x[i];int f=0;if(s.t-s.tArm[i]<6*s.dt&&!hit[s.id[i]]&&min(armCoord(P.arm[0],q),armCoord(P.arm[1],q))<.005f)hit[s.id[i]]=1;
    if(q.z<-K.D+.016f&&hypotf(q.x-ddx,q.y-dy)<.024f)f=1;
    else if(q.z<-K.D-.015f)f=1;
    else{float dA=1;if(q.z>K.ztop(q.x,q.y)-.02f||q.y<.1f)for(int k=0;k<2;k++){const Arm&A=P.arm[k];float s0=armCoord(A,q);if(s0>CUFF&&s0<.32f){V3 ax=A.W-A.u*s0,r=q-ax;float hh=clampf(s0/len(A.E-A.W),0,1),bl=sstep(0,.55f,hh);
          dA=min(dA,len(r)-(.024f+.018f*bl));}}
      if(dA<SLEEVE+.5f*dx)f=(s.t-s.tArm[i]<.15f)?2:3;
      else if(q.y<-.012f)f=4;
      else if(fabsf(q.x)>K.a+K.m+.02f||q.y>2*(K.b+K.m)+.02f)f=5;
      else if(q.z<K.ztop(q.x,q.y)+1.3f*dx&&q.z>-.05f&&K.F({q.x,q.y,0})>0&&K.cavity({q.x,q.y,min(q.z,0.f)})>.007f)f=q.y<K.yc-K.b?4:5;}
    if(f>=4){int I=s.id[i];if(!fate[I]){fate[I]=f;all[f]++;}if(q.y>lo.y+.02f&&fabsf(q.x)<hi.x-.004f&&q.y<hi.y-.004f&&q.z>-.045f)continue;s.removeAt(i);continue;}
    if(f){if(fate[s.id[i]]){s.removeAt(i);continue;}if(f>1){E1+=.5*dot(s.v[i],s.v[i])+9.81*(s.x[i].z-K.Ho);E2++;}fate[s.id[i]]=f;all[f]++;if(s.t>t0){cnt[f]++;na++;nh+=hit[s.id[i]];}s.removeAt(i);}}
  if(ff&&s.t>=f0+fn/fps){fn++;int n=s.x.size();fwrite(&n,4,1,ff);for(int i=0;i<n;i++){float b[7]={s.x[i].x,s.x[i].y,s.x[i].z,s.v[i].x,s.v[i].y,s.v[i].z,s.p[i]};fwrite(b,4,7,ff);fwrite(&s.id[i],4,1,ff);}}
  if(FW.size()&&s.t>t0&&st%8==0)for(size_t i=0;i<s.x.size();i++)if(fabsf(s.x[i].x)<.006f){int J=(s.x[i].y-lo.y)/.003,Z=(s.x[i].z-lo.z)/.003;if(J<0||Z<0||J>=fy||Z>=fz)continue;int k=Z*fy+J;FW[k]++;FV[k]+=s.v[i].y;FU[k]+=s.v[i].z;FP[k]+=s.p[i];}
 }
 if(ff){int z=-1;fwrite(&z,4,1,ff);int n=fate.size();fwrite(&n,4,1,ff);fwrite(fate.data(),1,n,ff);fclose(ff);}
 if(FW.size()){FILE*q=fopen(field.c_str(),"wb");int d[2]={fy,fz};fwrite(d,4,2,q);float e[2]={lo.y,lo.z};fwrite(e,4,2,q);for(auto*V:{&FW,&FV,&FU,&FP})fwrite(V->data(),4,fy*fz,q);fclose(q);}
 double w=dx*dx*dx*1e6/(T-t0)*20;   // mL per 20 s wash
 printf("{\"ok\":true,\"pitch\":%.2f,\"gap\":%.3f,\"lean\":%.2f,\"runback\":%.3f,\"splashsleeve\":%.3f,\"front\":%.3f,\"deck\":%.3f,\"drain\":%.1f,\"hit\":%.3f,\"Eej\":%.3f,\"npeak\":%zu,\"U\":%.3f,\"sec\":%.1f}\n",
  P.pitch,P.gap,P.lean,cnt[2]*w,cnt[3]*w,cnt[4]*w,cnt[5]*w,cnt[1]*w,na?nh/na:0.,E2?E1/E2:0,mx,U,chrono::duration<double>(chrono::steady_clock::now()-tic).count());
}
