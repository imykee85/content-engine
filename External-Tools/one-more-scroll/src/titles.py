"""Typesetting, camera-tracked leaders and AAC delivery."""
import numpy as np,sys,time,subprocess as sp
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from movie import clock,credit
# First and last frame inclusive/exclusive. Title also enters before frame zero.
cues=[
 (-13,88,'Why your brain wants','one more scroll',''),
 (89,136,'New swipe.','New scene.',''),
 (136,245,'Signals from your eyes','reach the visual cortex.',''),
 (245,346,'These regions help you','learn from rewards.',''),
 (346,416,'Dopamine helps update','what you expect.',''),
 (416,481,'Chemical signals cross','a tiny gap.','SYNAPSE   /   ILLUSTRATION'),
 (481,511,'','Skip.',''),
 (511,535,'','Skip. Skip.',''),
 (535,610,'','Maybe the next one…',''),
 (614,684,'Better than','expected.',''),
 (684,770,'Unexpected rewards','can keep you scrolling.',''),
 (770,850,'','Just one more…','')]
W,H=1080,1920
fontpath='/System/Library/Fonts/Avenir Next.ttc'
def ease(x):
    s=min(1,max(0,x));return s*s*(3-2*s)
@lru_cache(64)
def face(size,style=2):
    return ImageFont.truetype(fontpath,size,index=style)
def shade(y,top=False):
    if top:return round(152*(1.-ease((y-190)/310)))
    return round(195*ease((y-1192)/253)*(1-.38*ease((y-1543)/367)))
@lru_cache(16)
def titles(i):
    start,end,top,bottom,note=cues[i]
    img=Image.new('RGBA',(W,H),(3,8,16,0))
    img.putalpha(Image.fromarray(np.array([shade(y,i in (0,11)) for y in range(H)],np.uint8)[:,None]).resize((W,H)))
    tile=Image.new('RGBA',(W,348))
    d=ImageDraw.Draw(tile)
    size=82 if i==0 else 83 if i in (6,7,9,11) else 65
    while max(d.textlength(top,font=face(size,2)),d.textlength(bottom,font=face(size,0)))>877:size-=1
    ink='#FFCA87' if i in (0,3,4,8,9,11) else '#97E4F8' if i==2 else '#FFF9F3'
    if note:d.text((W//2,86),note,font=face(32,2),fill='#FFCA87',anchor='ms')
    if top:d.text((W//2,244-size-9),top,font=face(size if i!=0 else size-13,2),fill='#FFF9F3',anchor='ms')
    d.text((W//2,244 if top else 213),bottom,font=face(size+7 if i==0 else size,0),fill=ink,anchor='ms')
    sh=Image.new('RGBA',tile.size,'black')
    sh.putalpha(tile.getchannel('A').filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(Image.alpha_composite(sh,tile),(0,54 if i in (0,11) else 1274))
    return img
def labels(im,k,coords):
    # World landmarks projected through each frame's actual camera.
    x,y,a,b=coords
    edit=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(edit)
    op=int(255*ease((k-265)/10)*ease((337-k)/9))
    for x1,y1,tx,ty,name,sign in [(x*W,y*H,720,494,'Ventral tegmental area',1),(a*W,b*H,327,1266,'Nucleus accumbens',-1)]:
        size=47
        while d.textlength(name,font=face(size))>551:size-=1
        y2=ty+sign*57
        p=[(tx,y2),(tx,y2+sign*53),(x1,y1-sign*35),(x1,y1)]
        for wid,offset,c in [(8,2,(18,10,5,135)),(3,0,(255,222,179,245))]:
            d.line([(X,Y+offset) for X,Y in p],fill=c,width=wid,joint='curve')
        d.ellipse((x1-9,y1-9,x1+9,y1+9),fill='#FFF8DC',outline='#8D5128',width=2)
        d.text((tx,ty),name,anchor='mm',fill='#FFF9EB',font=face(size),stroke_width=3,stroke_fill=(32,19,15,179))
    edit.putalpha(edit.getchannel('A').point(lambda v:v*op//255))
    im=Image.alpha_composite(im,edit)
    return im
def track(w,preview):
    src='work/preview.mp4' if preview else 'work/master.mp4'
    pos={int(a[0]):a[1:] for a in np.loadtxt(src+'.tsv')}
    def raw(im):
        return (im.resize((w,w*16//9),Image.Resampling.LANCZOS) if w<W else im).tobytes()
    empty=raw(Image.new('RGBA',(W,H)))
    for i,(start,end,top,bottom,note) in enumerate(cues):
        if start>0:
            for j in range(cues[i-1][1],start):yield empty
        im=titles(i)
        still=raw(im)
        for k in range(max(start,0),end):
            a=ease((k-start)/5)*ease((end-k)/5)
            if i in (6,7):a=ease((k-start)/2)
            if 265<=k<337:yield raw(labels(im,k,pos[k]));continue
            if a>.999:yield still;continue
            q=im.copy();q.putalpha(q.getchannel('A').point(lambda p:int(p*a)))
            yield raw(q)
    for k in range(cues[-1][1],870):
        if k<857:yield empty;continue
        im=titles(0).copy()
        a=ease((k-857)/9)
        im.putalpha(im.getchannel('A').point(lambda p:int(p*a)))
        yield raw(im)
def deliver(preview):
    start=time.time()
    src='work/preview.mp4' if preview else 'work/master.mp4'
    dst='work/caption-test.mp4' if preview else 'output/final_social.mp4'
    info=['-movflags','+faststart','-metadata','comment='+credit,'-metadata','title=Why your brain wants one more scroll']
    prefix=['ffmpeg','-nostdin','-y','-loglevel','error','-i',src,'-i','work/sound.wav']
    snd=['-map','1:a','-c:a','aac','-b:a','192k','-ar','48000']
    if not preview:
        sp.run(prefix+['-map','0:v:0','-c:v','copy']+snd+info+['output/final_clean.mp4'],check=True)
        clock('clean mux',start);start=time.time()
    w=270 if preview else W
    cmd=prefix+['-f','rawvideo','-video_size',f'{w}x{w*16//9}','-framerate','30','-pixel_format','rgba','-i','pipe:0','-filter_complex','[2:v]scale=out_color_matrix=bt709:flags=accurate_rnd,format=yuva420p[title];[0:v][title]overlay=shortest=1:format=yuv420[out]','-map','[out]']+snd+['-c:v','libx264','-preset','fast','-threads','6','-crf','15','-maxrate','22M','-bufsize','32M','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-profile:v','high','-level:v','4.2','-g','60']+info+[dst]
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        count=0
        for buf in track(w,preview):
            count+=1
            p.stdin.write(buf)
        p.stdin.close()
        if p.wait() or count!=870:raise RuntimeError(count)
    clock('caption test' if preview else 'social encode',start)
if __name__=='__main__':deliver('preview' in sys.argv)
