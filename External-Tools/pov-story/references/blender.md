# povkit API

```python
import sys, importlib; sys.path.insert(0, r"<K>/blender"); import povkit as pk; pk = importlib.reload(pk)
```
World: +Y forward (roads, corridors), +Z up, metres, frames from 1. Colours are hex strings ("#a10f18") or linear RGB tuples.

## Scene
| Call | Does |
|---|---|
| `new_scene(fps=24, frame=(1080,1920))` | Wipes the file. 9:16, AgX colour. |
| `sky(sun_elevation, sun_rotation, strength, clouds, zenith, horizon)` | Blue gradient sky, procedural cumulus, matching sun. |
| `interior_light(strength, color)` | Dim world for interiors. |
| `look(engine="EEVEE"/"CYCLES", samples, motion_blur, exposure, contrast)` | Render look: motion blur, AgX Punchy, bloom. |

## Sets (each returns a dict with lane x-positions etc.)
| Call | Gives |
|---|---|
| `highway(length, lanes, median, trees, lamps, start_y)` | Divided highway: dashes, double yellow, jersey barrier, guard rails, verges, rolling hills, bare/leafy trees, lamp posts. `w["lanes_fwd"]`, `w["lanes_back"]`. |
| `city_street(length, lanes, start_y)` | Street, kerbs, sidewalks, crosswalks every 120 m, building blocks with window grids. |
| `hospital_corridor(length, width, height, desk, beds)` | Tile floor, two-tone walls, handrails, doors, ceiling panels with area lights, reception desk. |
| `hospital_bed(name, loc, rot_z)` | Bed with mattress and pillow. |
| `tree(name, loc, height, bare)` | Single tree. |

## Vehicles and people
| Call | Gives |
|---|---|
| `motorbike(name, color, accent)` | Naked sport bike. Children: `<name>_wf/_wr` wheels, `_seat_pt`, `_rack_pt`, `_dash_pt`, `_bars_pt` empties. |
| `rider(name, bike, suit, trim, helmet, visor, jeans, shoes)` | Helmeted rider in a riding pose, red/white suit and jeans by default. Sits on `bike`. |
| `car(name, color, style)` | `sedan`, `suv`, `police` (POLICE doors + light bar), `van`, `ambulance`, `truck`. Real side profile with wheel arches. |
| `beacons(vehicle, start, end, rate)` | Flashing red/blue light bar. |
| `figure(name, loc, rot_z, top, bottom, skin, hair, pose)` | Stylised placeholder person (`stand`, `sit`, `point`). |
| `character(path, name, loc, rot_z, height, action, loop)` | Import a GLB/FBX/OBJ character (Meshy, Mixamo…), scale it, and play a named animation on loop. |

## Props with readable text (real geometry)
| Call | Gives |
|---|---|
| `text(name, body, size, loc, rot, material, align, fnt, extrude)` | Any text. Fonts: `ExtraBold`, `Bold`, `Mono`. |
| `label(name, lines, w, h, loc, rot, paper, ink)` | Printed sticker; lines = `[("BIG", 1.2), ("small", 0.6)]`. |
| `cooler_box(name, lines, lid, body, size)` | Medical cooler with labels front and back. |
| `phone(name, dest, eta)` | Phone with a navigation screen (streets, blue route, green bar). |
| `speedo(name, value, unit)` | Digital bike dash with a big glowing number. |

Attach props: `prop.parent = bike; prop.location = (0, -0.66, 0.9)` (local to the bike).

## Motion
| Call | Does |
|---|---|
| `drive(obj, lane_x, y0, speed_kmh, frames, weave=[(frame, lane_x)], lean, heading)` | Keyframes a vehicle every frame: lane changes eased over ~1 s, bike lean, wheel spin. `heading=-1` = oncoming. |
| `traffic(world, count, frames, y_range, speed, oncoming, avoid=[hero, ...])` | Fills the lanes with moving cars, keeping a clear bubble around everything in `avoid` (drive those first). |
| Characters | Keyframe `location`/`rotation_euler` yourself, or use the GLB's animation (`character(..., action="run")`). |

## Cameras (each stores its frame range on the camera)
| Call | Use |
|---|---|
| `chase_cam(target, frames, offset, look, lens, orbit, lag, shake, roll, dof, name, bounds)` | Locked to a moving object; orbit = swoop; `bounds=w["cam_bounds_fwd"]` keeps it between the rails. |
| `fixed_cam(loc, look_at, frames, lens, push, follow, dof, name)` | Static or slow push; `follow` keeps aiming at a mover. |
| `insert_cam(obj, frames, dist, angle, lens, drift, dof, name, look_offset)` | Close-up riding along with a small object. |

## Checking and rendering
| Call | Does |
|---|---|
| `check_cams(names=None, margin=0.35)` | Lists `(camera, frame, object)` where a camera is inside or brushing something. Must be `[]` before rendering. |
| `contact(cam, "/tmp/x.png", n=3, percent=35)` | Stills across a shot. Look at them. |
| `shots()` | `{camera: (start, end)}` |
| `render_shot(cam, out_dir, percent, every)` | Blocking render of one shot to JPEGs. |
| `render_shots.py` | Background: `blender -b f.blend -P render_shots.py -- --out shots`. |

Primitives for anything else: `box`, `cylinder`, `sphere`, `torus`, `_extrude(name, [(y,z)...], width, material)` (side profiles), `mat(name, color, rough, metal, coat, emit, emit_strength)`, `M("asphalt"|"concrete"|"grass"|"steel"|"chrome"|"glass_tint"|"headlight"|"taillight"|"tile"|"wall_blue"|...)`.

## Gotchas
- Blender 5 moved many settings (glare, sky types, action fcurves); povkit handles 4.2–5.x. If a call fails, read the error, check the API with `run_python`, and patch around it.
- After `new_scene()` all old objects are gone. Build one set per .blend.
- Long renders: never block `run_python` for minutes; use `render_animation` or `render_shots.py`.
- Text faces -Y by default after the label's rotation; if it reads mirrored, rotate it 180° about Z.
