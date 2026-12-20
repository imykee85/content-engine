from PIL import Image,ImageDraw
from pathlib import Path
import sys,math
folder=Path(sys.argv[1]);name=sys.argv[2];w=int(sys.argv[3]);cols=int(sys.argv[4])
paths=sorted(folder.glob("*.rgba"))
if len(sys.argv)>5:paths=[folder/f"{int(f):04}.rgba" for f in sys.argv[5:]]
h=round(w*16/9)
result=Image.new('RGB',(w*cols,h*math.ceil(len(paths)/cols)))
for i,path in enumerate(paths):
 b=path.read_bytes();W=round(math.sqrt(len(b)*9/64));im=Image.frombytes('RGBA',(W,W*16//9),b).convert('RGB');im=im.resize((w,h),Image.Resampling.LANCZOS)
 ImageDraw.Draw(im).text((6,6),path.stem,stroke_fill='black',stroke_width=1)
 result.paste(im,(i%cols*w,i//cols*h))
result.save('work/'+name+'.jpg',quality=96)
