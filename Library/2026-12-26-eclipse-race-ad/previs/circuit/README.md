# The whole circuit and the chase (frames 19 to 28)

- `plan.py` traces the track from `stadium/07-morning-from-above.png` (see `trace.jpg`) and lays it flat in metres; `loop.npy` is the result.
- `circuit.py` builds it in Blender from the parts of `../track/stadium.py`: stands, crowd, fences, masts, kerbs, gravel traps, painted run-off, pit building, black gantry. Nothing is there that is not in the stadium pictures. The sun stands where the picture's long shadow puts it, so the left straight and the hairpin lie in the stand's shade.
- `../rivals`: `rbody.py green|orange` shapes each rival from its car sheet and puts the sheet's paint and lettering on it; `rival.py` assembles it for Blender.
- `chase.py` holds the eight shots with Escapement's act 3 cameras, lenses and speeds: `blender -b -P chase.py -- 3A out 366 1280 32 CPU` (shot, folder, film pictures, width, samples, device).
- To run, put next to them: `stadium.py`, `fr.py`, `finish.py`, `ecar.py`, the livery pictures and `car.npz` (made in `../car`), and the rivals' `.npz` and `_col/_em.png` (made by `rbody.py`).

| Frame | Shot | Part of the track |
|---|---|---|
| 19 | 3A | Pit straight; green has just been passed |
| 19a | 3B | Further down the pit straight; green in the mirror |
| 20, 21 | 3F | Bottom hairpin; orange slides through, then you |
| 22 | 3C | The upper S-bends, from above |
| 23 | 3G | The long left straight, in the stand's shade |
| 24 | 3D | The right-hand sweep before the pits |
| 25 | 3H | The lower S-bends |
| 26 to 28 | 3E | Pit straight, past the gantry and the pit building |

There is no tunnel in our stadium, so 25 uses the S-bends.
