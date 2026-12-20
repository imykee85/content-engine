"""Decode checks, frame count, boundary motion, level and soundtrack alignment."""
import json,subprocess as sp,hashlib
from pathlib import Path
import numpy as np
from scipy.io import wavfile
rate,x=wavfile.read('work/sound.wav')
assert rate==48000 and x.shape==(1392000,2)
out={}
for path in [Path('output/final_clean.mp4'),Path('output/final_social.mp4')]:
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',path]))
    video,audio=probe['streams']
    assert (video['codec_name'],video['width'],video['height'],video['avg_frame_rate'],video['pix_fmt'],video['nb_frames'])==('h264',1080,1920,'30/1','yuv420p','870')
    assert audio['codec_name']=='aac' and audio['sample_rate']=='48000' and audio['channels']==2
    assert all(abs(float(t['duration'])-29.)<.0005 and float(t['start_time'])==0 for t in [video,audio])
    raw=sp.check_output(['ffmpeg','-v','error','-xerror','-i',path,'-an','-vf','scale=180:320:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo','pipe:1'])
    frames=np.frombuffer(raw,np.uint8).reshape(870,320,180).astype('i2')
    diff=np.mean(np.abs(np.diff(np.concatenate((frames,frames[:1])),axis=0)),axis=(1,2))
    assert frames.mean(axis=(1,2)).min()>4 and diff.min()>0
    data=sp.check_output(['ffmpeg','-v','error','-xerror','-i',path,'-vn','-f','f32le','pipe:1'])
    snd=np.frombuffer(data,'<f4').reshape(-1,2)[:len(x)]
    assert snd.shape==x.shape
    d=dict(bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),frames=len(frames),duration_seconds=float(video['duration']),samples_per_channel=len(snd),
           max_sample=float(abs(snd).max()),mix_correlation=float(np.corrcoef(x.ravel(),snd.ravel())[0,1]),audio_wrap_absdiff_max=float(max(abs(snd[0]-snd[-1]))),
           picture_MAD_867_to_3=np.round(diff[[867,868,869,0,1,2]],4).tolist(),biggest_picture_changes_after_frames=np.argsort(-diff)[:18].tolist())
    out[path.name]=d
    print(path,d,flush=True)
Path('work/verification.json').write_text(json.dumps(out,indent=2))
