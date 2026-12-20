# Inside the Watch: source

The complete source of the film: a 14-second vertical loop in which a mechanical watch comes apart in mid-air, the camera flies between the layers into the working movement, and everything reassembles. It's 420 frames of 1080 × 1920 H.264 at 30 fps, BT.709, with 48 kHz stereo AAC, rendered with code on a Mac. No video generator, paid API, stock audio or external renderer was used.

The film was built in two stages, and this folder holds both:

- **The original project** (`build.sh`, `render.sh`, `stills.sh`, `export.sh`, `src/`): the watch movement, its motion, materials, renderer and sound. On its own it renders a 9.6-second loop of the assembled movement ticking.
- **The 14-second version** (`v2/`): reads the original source and adds the exploded-view choreography, the camera flight, the case, dial and hands, and new sound. It doesn't copy the original source; it patches it at build time, so both parts are needed.

## Requirements

- A Mac with a Metal GPU. The renderer uses Metal, Foundation and the system GLU tessellator. It needs GPU access but no display window. It won't run on Windows or Linux without a port.
- Xcode command-line tools (`xcode-select --install`), for `clang++`
- Node.js, for one preparation step. No npm packages are needed.
- Python 3. Only the standard library is used.
- FFmpeg and ffprobe with libx264 and AAC

Tested on an Apple silicon Mac with Apple clang 21, Node 24, Python 3.12 and FFmpeg 9.1.

## Assets

Everything the build reads is in this folder. Keep the files at these paths:

| Path | What it is | Source and license |
| --- | --- | --- |
| `assets/watch/skeleton-watch.glb` | Palette, balance proportions, strap, crown and hands | “Skeleton Watch” by vinish.dev, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original download: [vinish.dev/free-3d-models](https://vinish.dev/free-3d-models/) |
| `assets/watch/watch-simulator/src/escapement/beat.js` | The beat function that drives the balance and escapement | [OlegG90/watch-simulator](https://github.com/OlegG90/watch-simulator/tree/c89cbb21b00e330d2ac427aac3749b513eb9a464), commit `c89cbb2`, MIT. Unchanged; it's the only file of the simulator the build uses. |
| `assets/watch/watch-simulator/LICENSE` | The simulator's MIT license | |

If you'd rather use your own copies, download the Skeleton Watch GLB from vinish.dev and clone the simulator at that commit into `assets/watch/watch-simulator`. See `CREDITS.md` for attribution and what was changed.

## Rebuild the 14-second film

The ZIP doesn't keep the scripts' executable flag, so run them with `bash`. Run every command from this folder.

```bash
bash v2/build.sh
bash v2/test.sh
bash v2/stills.sh 450 d 1 0 421 35 8
bash v2/render.sh preview
```

1. `v2/build.sh` prepares the motion table and palette from the assets, derives the 14-second scene from `src/` into `v2/build/` and compiles the renderer.
2. `v2/test.sh` samples all 420 frames plus the loop endpoint for part intersections and camera clearance, and writes `v2/clearance.log`.
3. `v2/stills.sh` renders 13 proof stills, one every 35 frames, to `v2/previews/d0.png` … `d12.png`, at 450 × 800 with 8 samples per pixel. Its arguments are width, name prefix, spatial scale (1 or 2), first frame, end frame (exclusive), step and samples per pixel (1, 4 or 8). Choose a width divisible by nine.
4. `v2/render.sh preview` renders a quick 360 × 640 motion preview with sound to `v2/previews/preview.mp4`.

Check the stills and the preview, then render the master and the editable model, and verify them:

```bash
bash v2/render.sh final
python3 -B v2/export.py
python3 -B v2/verify.py
```

- `v2/render.sh final` renders 1080 × 1920 with 8 jittered samples per pixel and writes `final_v2.mp4`.
- `v2/export.py` writes the editable scene, `v2/movement_v2.glb`, replacing the copy included here.
- `v2/verify.py` decodes every frame and the audio, checks the format, the loop boundary and the 24 tick windows, compares the first still with the virtual end frame, and checks the GLB. It needs `d0.png` and `d12.png` from the stills step.

Each script replaces its named outputs when you run it again. Back up a master before changing the shot.

### What to expect

A clean rebuild from this folder on an Apple silicon Mac took about 45 seconds for the build, clearance test, stills and preview, 108 seconds for the final render and 4 seconds for the GLB export. The original render took 82 seconds.

`v2/SHA256SUMS` records the original film and model. On the same Mac the rebuilt `v2/movement_v2.glb` and the soundtrack were identical to the originals, and `v2/clearance.log` matched line for line. The rebuilt picture wasn't byte-identical: the GPU renders differ by small rounding errors, an average PSNR of 46 dB against the original. So `shasum -a 256 -c v2/SHA256SUMS` will report the model as OK and the MP4 as different.

### Other exports

A copy without sound, without re-encoding the picture:

```bash
ffmpeg -i final_v2.mp4 -map 0:v -c:v copy -an -movflags +faststart final_v2_silent.mp4
```

A smaller web version of about 21 MiB, two-pass H.264 at 12.8 Mbit/s with the original sound:

```bash
ffmpeg -y -i final_v2.mp4 -map 0:v -c:v libx264 -preset slower -b:v 12800k -maxrate 20000k -bufsize 26000k -profile:v high -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -g 60 -pass 1 -an -f null /dev/null
ffmpeg -y -i final_v2.mp4 -map 0:v -map 0:a -c:v libx264 -preset slower -b:v 12800k -maxrate 20000k -bufsize 26000k -profile:v high -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -g 60 -pass 2 -c:a copy -movflags +faststart final_v2_web.mp4
```

## The editable model

`v2/movement_v2.glb` holds 30 meshes, 52 animation channels, the camera and the hairspring's shape targets, in metres, with portable metallic-roughness materials. Import it into a glTF 2.0 editor with morph animation support and use its animation with the included camera at 9:16. The animated field of view uses the `KHR_animation_pointer` extension; viewers without it keep the lens angle fixed. Supply your own environment lighting: the Metal renderer's reflections, depth of field, glass and sound aren't part of the GLB. It includes adapted Skeleton Watch parts, so share it with the credit in `CREDITS.md`.

## Choreography

| Seconds | Movement |
| --- | --- |
| 0–1 | The camera moves toward the closed watch while the sapphire lifts from the bezel. |
| 1–4 | The shell and crown withdraw. Three hands, open dial, screws, bridges, wheels and base separate on staggered paths. |
| 4–7 | The camera travels under the open dial, passes a screw and clears the balance rim as the wheels settle onto the plate. |
| 7–11 | A close pass follows the gear teeth to the escape wheel, alternating ruby pallets and breathing hairspring. |
| 11–14 | The camera pulls out. The cock, side bridges, screws, case, dial, hands, bezel and crystal seat in sequence. |

The train pauses at an extreme of the balance's swing from 2.2 to 6.6 seconds, so the disconnected gears hold their angular phase. The wheels engage before the macro pass. The detached hands reset off camera to return the dial to its opening time. The camera, hands and periodic gear patterns meet at the loop boundary, and the identical end frame stays out of the encoded video.

This is a choreographed kinematic cutaway. It doesn't model torque, elastic contact, friction or real elapsed watch time.

## How the movement works

The balance swings ±108° at a deliberately slowed 1.25 cycles per second. The pivoted fork follows the roller pin and banks at ±0.108 radians. The 15-tooth escape wheel advances half a tooth on each release. The hairspring's angular displacement fades to zero at the fixed stud, and its radius compensates for local winding to keep the wire length roughly constant.

| Arbor | Rotation over the 9.6 s loop | Coupling |
| --- | ---: | --- |
| Escape | +4/5 turn | 24 half-tooth releases |
| Fourth | −1/3 turn | 15-leaf escape pinion to 36 teeth |
| Third | +1/6 turn | 15-leaf fourth pinion to 30 teeth |
| Barrel | −1/12 turn | 18-leaf third pinion to 36 teeth |

Every rotation ends on a symmetry of its assembly. External meshes reverse direction. Each pair uses pitch-distance spacing and matching involute profiles.

## Source map

**Original project**

- `src/calibre.h`: the movement, pallet, spring and bridges, in millimetres.
- `src/shape.h`: lathed sections, cutouts, bevels and the mesh builder.
- `src/prepare.mjs`: reads the palette and balance size from the Skeleton Watch model, uses the simulator's beat function and writes the sampled motion table to `build/motion.h` and `build/palette.metal`.
- `src/camera.h`: the closed camera path of the 9.6-second loop.
- `src/studio.metal`: studio reflections, Fresnel and GGX highlights, linear and circular brushing, fine scratches, voxel cone tracing for indirect light, focus falloff and highlight compression. Shaders compile at launch.
- `src/render.mm`: the offscreen Metal passes.
- `src/tick.py`: synthesizes a tick and short case reflections for each release.
- `src/exchange.cpp`, `src/glb.py`: export the scene and its animation as GLB.
- `src/check.cpp`, `src/verify.py`: the geometric check and the output check.

**14-second version**

- `v2/shot.h`: camera positions, focus targets, framing, roll, lift curves, screw turns and gear coupling.
- `v2/groups.h`: the 30 moving or structural assemblies.
- `v2/adapt.py`: derives the draw lists, shader and Metal host from `src/` into `v2/build/`. It separates parts at their construction steps and adjusts bores, small clearances and the roller.
- `v2/watch.h`, `v2/assets.py`, `v2/finish.metal`: the case, dial, hands and the glass pass. `v2/assets.py` extracts the strap, stitching, crown and hands from the Skeleton Watch model.
- `v2/audio.py`: reuses the tick generator and adds mechanical clicks, timed screw releases and filtered air movement.
- `v2/clearance.cpp`: the frame-sampled collision and camera-clearance check. The closest camera clearance is 1.366 mm, near the loose screw at 5.4 seconds. The remaining contacts it reports are intended: the hairspring's two attachments, the strap lugs joining the case and the spindle joined to the dial. It samples frames, so it doesn't guarantee there's no contact between them.
- `v2/export.py`, `v2/verify.py`: the GLB export and the output check, built on the original project's versions.

## The original 9.6-second loop

To render the first film on its own:

```bash
bash build.sh
bash stills.sh 540 proof 1 0 289 72 8
bash render.sh preview
bash render.sh final
bash export.sh
python3 -B src/verify.py
```

These write `previews/`, `final.mp4` and `movement.glb`. Its master uses 8 samples per pixel over a 0.045-frame shutter, to keep the fastest screws legible. A clean rebuild took about 5 minutes on an Apple silicon Mac, reproduced `movement.glb` exactly and matched the picture within GPU rounding.

## Production time and costs

Measured from the Codex session that made the film, with GPT-6.3 Astra:

| Stage | Time |
| --- | ---: |
| Prompt 1: research, development, previews and the 9.6-second loop | 24 min 20 s |
| Prompt 2: the 14-second exploded view, previews, final render and checks | 16 min 17 s |
| Total | 40 min 37 s |

The 14-second final render and H.264 encode took 82 seconds of that. External costs were $0: no paid assets, API calls or cloud computing. Electricity and hardware weren't metered.
