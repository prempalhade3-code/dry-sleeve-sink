# engineering graphics: 3D anchors projected with each frame's real camera. usage: overlay.py <srcdir> <dstdir> frames...
import sys,json,os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FP='/Applications/Blender.app/Contents/Resources/5.3/datafiles/fonts/';S=2;W,H=1920*S,1080*S;_f={}
def font(z,w=500,mono=False):
    k=(z,w,mono)
    if k not in _f:
        f=ImageFont.truetype(FP+('DejaVuSansMono.woff2' if mono else 'Inter.woff2'),int(z*S))
        if not mono:
            try:
                ax=f.get_variation_axes();f.set_variation_by_axes([w if b'eight' in a['name'] or 'eight' in str(a['name']) else (min(max(z,a['minimum']),a['maximum'])) for a in ax])
            except Exception:pass
        _f[k]=f
    return _f[k]
WH=(240,247,250);CY=(94,220,255);RD=(255,92,60);AM=(255,178,80);GR=(120,235,190)
def e(a,b,x):t=min(max((x-a)/(b-a),0),1);return t*t*(3-2*t)
def win(a,b,x,i=5,o=5):return e(a,a+i,x)*(1-e(b-o,b,x))
