// Surface-nets mesher for the exact geometry the solver sees. Writes parts with position(int16) normal(int8) ao(uint8) index(uint32).
#include "geom.h"
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <cstdint>
using namespace std;
typedef function<float(V3)> Fn;
struct M{string name;vector<int16_t>p;vector<int8_t>n;vector<uint32_t>i;};
