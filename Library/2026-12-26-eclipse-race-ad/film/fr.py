"""One way to film every shot: pose(t) sets the whole scene for any moment, and each picture is keyed at t-1/4, t, t+1/4 so the blur is real."""
import bpy, math
from mathutils import Vector, Quaternion
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
def ease(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def eio(u, p): u = min(1., max(0., u)); return .5 * (2 * u) ** p if u < .5 else 1 - .5 * (2 - 2 * u) ** p
def lerp(a, b, t): return a + (b - a) * t
def device(kind):
    c = bpy.context.scene.cycles
    if kind == 'CPU': c.device = 'CPU'; return
    pr = bpy.context.preferences.addons['cycles'].preferences
    for k in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = k; pr.get_devices()
            if any(d.type == k for d in pr.devices): break
        except TypeError: pass
    for d in pr.devices: d.use = d.type == pr.compute_device_type
    c.device = 'GPU'; print('DEVICE', pr.compute_device_type, [d.name for d in pr.devices if d.use])
def shoot(pose, movers, cam, frames, first, out, w, samples, dev, start=0, steps=(), shutter=None, once=None):
    """frames: film frames to make; first: the film frame this shot starts on; start: this shot's own number for that frame"""
    import time
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; device(dev); c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    if hasattr(c, 'denoising_use_gpu'): c.denoising_use_gpu = dev != 'CPU'
    r.use_motion_blur = True; r.motion_blur_shutter = .5; r.motion_blur_position = 'CENTER'; r.resolution_x, r.resolution_y, r.resolution_percentage = w, w * 9 // 16, 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '16'; r.use_persistent_data = False
    mv = list(dict.fromkeys(list(movers) + [cam]))
    for o in steps: o.cycles.use_motion_blur = True; o.cycles.motion_steps = 3
    for F in frames:
        t0 = time.time(); t = F - first + start
        for o in mv: o.animation_data_clear()
        sc.frame_set(t)
        h = (shutter(t) if shutter else .5) / 2; r.motion_blur_shutter = h * 2
        if once: once(t)
        for d in (-h, h, 0.):
            pose(t + d)
            for o in mv:
                for p in ('location', 'rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler', 'scale'): o.keyframe_insert(p, frame=t + d)
        sc.camera = cam; sc.frame_set(t); r.filepath = f'{out}/{F:04d}.png'; bpy.ops.render.render(write_still=True); print(f'FRAME {F} {time.time() - t0:.1f}s', flush=True)
def look(cam, p, tgt, roll=0.):
    f = (Vector(tgt) - Vector(p)); q = f.to_track_quat('-Z', 'Y')
    if roll: q = Quaternion(f.normalized(), roll) @ q
    cam.rotation_mode = 'QUATERNION'; cam.location = p
    if cam.rotation_quaternion.dot(q) < 0: q = -q
    cam.rotation_quaternion = q
def frames_of(s):
    o = []
    for p in s.split(','):
        a, _, b = p.partition('-'); o += range(int(a), int(b or a) + 1)
    return o
