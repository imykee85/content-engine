"""Put title text BEHIND foreground objects (the 'TO BE GREAT' title).
Steps: 1) cut the foreground out with rembg (isnet-general-use) -> mask; 2) draw the text; 3) paste the foreground back over it.
Needs: pip install rembg onnxruntime pillow numpy (the model downloads from GitHub on first use).
Usage: python3 text_behind_subject.py CLEAN.jpg OUT.png [y_top_of_text]
Settings used: Inter Bold 106 px, cap height 77 px, text starting at x=78, 'TO BE GREAT'.
Chosen result: y_top = 634 (text behind his head and the candle flame, hides parts of R and E).
Alternative: y_top = 548 (only the bottoms of R and E are covered, easier to read)."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from rembg import remove, new_session
im=Image.open(sys.argv[1]).convert('RGB'); W,H=im.size; y0=int(sys.argv[3]) if len(sys.argv)>3 else 634
m=np.array(remove(im,session=new_session('isnet-general-use'),only_mask=True)).astype(float)/255
m=np.clip((m-0.35)/0.3,0,1); m=np.array(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.7)))/255.0
yy,xx=np.mgrid[0:H,0:W]; m[xx>645]=0; m[(xx>575)&(yy<655)]=0   # leave the distant crowd behind the text
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',106); capoff=f.getbbox('H')[1]
layer=Image.new('L',(W,H),0); d=ImageDraw.Draw(layer); x=78-f.getbbox('T')[0]
for ch in 'TO BE GREAT': d.text((x,y0-capoff),ch,font=f,fill=255); x+=f.getlength(ch)+0.6
tm=np.array(layer)/255.0; a=(tm*(1-m))[...,None]
base=np.array(im).astype(float); Image.fromarray((base*(1-a)+255*a).astype('uint8')).save(sys.argv[2])
