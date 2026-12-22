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
