import sys,json,soundfile as sf,numpy as np
from huggingface_hub import hf_hub_download as d
from kokoro_onnx import Kokoro
k=Kokoro(d('fastrtc/kokoro-onnx','kokoro-v1.0.onnx'),d('fastrtc/kokoro-onnx','voices-v1.0.bin'))
L=json.load(open('film/script.json'));V=sys.argv[1] if len(sys.argv)>1 else 'bm_george'
import os;os.makedirs('film/vo',exist_ok=True);tot=0
for i,l in enumerate(L):
    a,sr=k.create(l['t'],voice=V,speed=l.get('s',1.0),lang='en-gb')
    e=np.where(np.abs(a)>.012)[0];a=a[max(e[0]-300,0):e[-1]+1200];sf.write(f'film/vo/{i:02d}.wav',a,sr);tot+=len(a)/sr;print(f"{i:2d} {len(a)/sr:5.2f}s @ {l['at']:5.2f} -> {l['at']+len(a)/sr:5.2f}  {l['t']}")
print('total',tot)
