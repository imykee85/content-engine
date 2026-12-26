# The 3D race car

Drawn in code, no bought or AI-made model. Measured from `car-sheet/` (wheelbase 2.70 m).

1. `python3 shape.py` builds the outer skin (`geo.py` holds the measurements).
2. `python3 parts.py` cuts it into separate panels, windows, lights and vents (`car.npz`).
3. `python3 livery.py` draws the livery, lettering and logo onto it.
4. `ecar.py` puts the car together in Blender: `ecar.build()` returns every part by name.
5. `blender -b -P shots0.py -- out fq,side,front,rq 1440 40` renders it.

Needs numpy, scipy, opencv, Pillow, the Inter font and Blender 5.2.

## The showroom

`room.py` is the 3D version of `../../showroom/01-empty.png`. `blender -b -P shots1.py -- out front,hero,rear 1600 40` parks the
car in it, then `python3 grade.py in.png out.jpg` adds the Escapement finish (teal shadows, icy highlights, bloom, grain).

## Split apart

`guts.py` is what sits under the skin (carbon tub, V8 with twin turbos, frames, suspension) and how far each part floats
(`EX`: group, offset, turn; `explode(H, 0..1)` or one number per group, 0 = car together, 1 = fully apart).
`blender -b -P shots2.py -- out apart,front,low,guts 1600 32`, then `grade.py`. apart / front / low use Escapement's orbit.
