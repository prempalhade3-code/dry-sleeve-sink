# engineering graphics: 3D anchors projected with each frame's real camera. usage: overlay.py <srcdir> <dstdir> frames...
import sys,json,os,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FP='/Applications/Blender.app/Contents/Resources/5.3/datafiles/fonts/';S=2;W,H=1920*S,1080*S;_f={}
