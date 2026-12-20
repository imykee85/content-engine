"""MP4 motion review strips and the publication contact sheet."""
from PIL import Image,ImageDraw
import math,subprocess as sp,sys
def frames(src,dest,w,cols,f,marks=False):
    h=w*16//9
    sheet=Image.new('RGB',(cols*w,math.ceil(len(f)/cols)*h),(8,14,22))
    ids=sorted(set(f))
    select='+'.join('eq(n\\,%s)'%n for n in ids)
    raw=sp.check_output(['ffmpeg','-v','error','-i',src,'-an','-vf',f'select={select},scale={w}:{h}:flags=lanczos','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
    for i,idx in enumerate(f):
        j=ids.index(idx)*w*h*3
        im=Image.frombytes('RGB',(w,h),raw[j:j+w*h*3])
        if marks:ImageDraw.Draw(im).text((6,6),str(idx),stroke_width=1,stroke_fill='black')
        sheet.paste(im,(i%cols*w,i//cols*h))
    sheet.save(dest,quality=95,subsampling=0)
if __name__=='__main__':
    if len(sys.argv)>1:
        frames(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),list(map(int,sys.argv[5:])),True)
    else:
        frames('output/final_clean.mp4','output/contact_sheet.jpg',333,5,[0,25,69,112,157,182,235,288,319,353,376,417,443,459,494,558,580,624,673,702,739,775,796,814,854])
        frames('output/final_clean.mp4','output/preview.jpg',1080,1,[26])
        frames('output/final_social.mp4','output/cover.jpg',1080,1,[23])
