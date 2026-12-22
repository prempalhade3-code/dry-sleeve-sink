import sys
from PIL import Image
o,w,*f=sys.argv[1:];w=int(w);I=[Image.open(p).convert('RGB') for p in f];n=min(len(I),int(1500//w) or 1);h=int(w*I[0].height/I[0].width);W=Image.new('RGB',(n*w,((len(I)+n-1)//n)*h))
for k,i in enumerate(I):W.paste(i.resize((w,h),Image.LANCZOS),(k%n*w,k//n*h))
W.save(o)
