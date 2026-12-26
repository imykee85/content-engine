# Previs, frames 01-07

Blender scene for the engine section (6.5 s), with Escapement camera moves.

`blender -b --python previs_01_07.py -- out --final --save race.blend`

Without `--final` it builds a grey blockout.

## Drawn stills (frames 01-07)

`drawn/` holds the 1080p stills. Made with `eng.py` (parts, metals, light), `shots.py` (one scene per frame) and `post.py` (grade):

`blender -b -P shots.py -- 01 out/01.png 1920 72` then `python3 post.py out/01.png out/01.jpg`
