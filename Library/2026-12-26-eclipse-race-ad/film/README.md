# Frames 1 to 18, moving (rough preview, 27 December 2026)

`eclipse-race-1-18-preview.mp4`: 14.8 s, 356 pictures, 24 a second, 1280 x 720, no sound. Escapement's cameras, lenses and timing.

`eclipse-race-showroom-preview.mp4`: 14.8 s preview of pictures 1 to 18 in which the showroom and car parts assemble in grey before turning into the finished room. Added by the owner.

- `act1.py` pictures 1 to 156 (engine), `act2.py` 157 to 316 (showroom), `act2g.py` 317 to 356 (break-apart, launch, rivals). `fr.py` films them, `finish.py` grades them.
- `cloud.py` renders on Modal: `modal run cloud.py --plan film --w 1280 --samples 128 --out raw`. Cost of this preview: about $1.55 with the test and one correction.
- To rebuild the folder it also needs, from the Escapement kit, `lib/*.py`; from `previs/car`, `car.npz` (made by its scripts), `liv_*.png` and `livs_R.png` (liv_R with a 1.6 px blur); and `Inter-Bold.otf`.
- The two rivals are still flat pictures seen from behind; frames 19 on need them in 3D.

## Sound

`eclipse-race-1-18-sound.mp4` is the preview with sound. `sound/sound.py` makes every effect with code, timed by film picture number (`at(n)`); `lev.py` measures the layers. No music, no recorded samples.

# Frames 19 to 28, moving (27 December 2026)

`eclipse-race-19-28.mp4` (8.3 s, pictures 357 to 556) and `eclipse-race-1-28.mp4` (the whole ad so far, 23.2 s), both with sound, 1280 x 720, 24 a second.

- The scenes are in `../previs/circuit` (`chase.py`) and `../previs/rivals`. `chase/cloud.py` renders them on Modal, `chase/assemble.py` grades them and joins the two halves, `chase/sound2.py` makes the sound with code.
- Modal's own bill for this part: $2.29, with a motion test and one start at the wrong size. The render itself was $0.74.

## 29 to 37 and the desk (28 December)

- `eclipse-race-29-37.mp4` (24 s) and the whole ad so far, `eclipse-race-1-37.mp4` (47 s), 1280 x 720, 128 passes, with sound. Tools in `part3/`.
- Film pictures: 29 557, 30 607, 31 639, 32 675, 33 707, out of the laptop 741, the desk 797, 34 987, 35 1016, 36 1048, 37 1078 to 1131.
- 31 is the approved driver's picture with the real 3D race behind the glass and in the mirror (`comp31.py`). 29 is the approved stadium picture with the three 3D cars on it (`comp29.py`).
- Modal, from the job logs: race $1.10, stadium and finish $1.53, desk $4.01, together about $6.64. Quoted $2.50 to $5: the desk took about 25 seconds a picture and the stadium 40, not 5. Test one picture's time on the card before quoting.
