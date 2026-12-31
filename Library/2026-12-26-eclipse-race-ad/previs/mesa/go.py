"""blender -b -P go.py -- <A|B|C|W> <outdir> <frames 1,20,30> <width> <samples> <CPU|GPU> [laptop picture] [phone picture] [blur 0/1]"""
import bpy,sys,os,time;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from mathutils import Vector as V
import mesa,cams
a=sys.argv[sys.argv.index('--')+1:];s,out,fr,W,SA,dev=a[:6];lp=a[6] if len(a)>6 else H+'/../chase/bd/33.jpg';pp=a[7] if len(a)>7 else H+'/../chase/bd/34.jpg';mb=int(a[8]) if len(a)>8 else 1;W=int(W)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;t0=time.time();
import glob
# a folder instead of a picture = the film plays on that screen
seq=lambda p:sorted(glob.glob(p+'/*.jpg')) if os.path.isdir(p) else [os.path.abspath(p)]
LS,PS=seq(lp),seq(pp);col=mesa.build(sc,LS[0],PS[-1],path=cams.path());print('BUILT',round(time.time()-t0,1))
def play(o,files,k):
    im=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE');q=files[max(0,min(len(files)-1,k))]
    if im.filepath!=q:im.filepath=q;im.reload()

c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);sc.camera=o;c.dof.use_dof=True;c.clip_start=.0005;c.clip_end=20;c.sensor_fit='HORIZONTAL';o.rotation_mode='QUATERNION';r=sc.render
FR=[int(x) for x in fr.split(',')] if '-' not in fr else list(range(int(fr.split('-')[0]),int(fr.split('-')[1])+1))
if s=='W':
    p=V((.02,-1.02,.66));q=V((.045,.07,.045));o.location=p;o.rotation_quaternion=cams.look(p,q).to_quaternion();c.lens=27;c.dof.aperture_fstop=8;c.dof.focus_distance=(q-p).length
else:
    fn,n=cams.SH[s];pv=None
    for f in sorted({k for x in FR for k in(x-1,x,x+1)}):
        p,m,L,S,fd,N=fn(max(1,f));q=m.to_quaternion()
        if pv and q.dot(pv)<0:q.negate()
        pv=q;o.location=p;o.rotation_quaternion=q;c.lens=L;c.sensor_width=S;c.dof.focus_distance=fd;c.dof.aperture_fstop=N
        for d,k in((o,'location'),(o,'rotation_quaternion'),(c,'lens'),(c,'sensor_width'),(c.dof,'focus_distance'),(c.dof,'aperture_fstop')):d.keyframe_insert(k,frame=f)
    r.use_motion_blur=bool(mb);r.motion_blur_shutter=.28
# the glass only starts to shine once it is an object on the desk, and stops before we go through it
def clean(k):                                                               # the trackpad: spotless while we are close above it
    for q in bpy.data.materials['padm'].node_tree.nodes:
        if q.type=='MAP_RANGE':q.inputs['To Min'].default_value=.29+(.18-.29)*k;q.inputs['To Max'].default_value=.29+(.40-.29)*k
def shine(o,f):
    q=o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'];q.default_value=f
r.engine='CYCLES';sc.cycles.samples=int(SA);sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=8;sc.cycles.caustics_reflective=sc.cycles.caustics_refractive=False;sc.cycles.sample_clamp_indirect=4;r.resolution_x=W;r.resolution_y=W*9//16;v=sc.view_settings;v.view_transform='AgX';v.look='AgX - Medium High Contrast';v.exposure=.35;r.image_settings.file_format='PNG';r.use_persistent_data=True
if dev=='GPU':
    p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();sc.cycles.device='GPU';sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.denoising_use_gpu=True;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012
    for d in p.devices:d.use=d.type!='CPU'
os.makedirs(out,exist_ok=True)
for f in FR:t=time.time();sc.frame_set(f);clean(cams.ss((f-42)/14) if s=='A' else 1);shine(col['screen'],.5*cams.ss((f-10)/26) if s=='A' else .5);shine(col['phone'],.5*(1-cams.ss((f-124)/26)) if s=='B' else .5);play(col['screen'],LS,f-1 if s=='A' else 55+f);play(col['phone'],PS,len(PS)-1-(cams.NB-f));col['setpic'](.1586+(.128-.1586)*(cams.ss((f-166)/20) if s=='B' else 0));r.filepath=os.path.join(out,f'{s}{f:03d}.png');bpy.ops.render.render(write_still=True);print('DID',f,round(time.time()-t,1),flush=True)
