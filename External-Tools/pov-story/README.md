# pov-story · @fuckscales

A Claude skill for the viral 3D "POV story" shorts: a first-person narrated story, stylised 3D world, wide-angle chase cams, crisp readable props, one-word pop captions. Claude writes the story, plans the shots, builds everything in Blender, renders, and cuts the short.

## What's inside
- `SKILL.md`: the workflow: story → shot list → sets → cameras → checks → render → voice → edit.
- `blender/povkit.py`: the Blender library Claude drives:
  - sets: highway, city street, hospital
  - vehicles: sport bike, rider, sedan, SUV, police car, van, ambulance, truck
  - readable props: labels, cooler, phone map, speedometer
  - cameras: chase, swoop, insert
  - look: sky, AgX, motion blur
  - character import: Meshy, Mixamo, any GLB/FBX
- `blender/render_shots.py`: background renderer: every shot camera to its own mp4. Resumable.
- `cut.py`: the editor: 9:16 assembly, narration sync, pop captions, free synth SFX (engine, siren, whoosh, hit, heartbeat, riser) and music beds, ducking, loudness.
- `references/`: story beats and seeds, shot grammar with camera recipes, the povkit API.
- `example/`: `build_highway.py` (the 5-shot demo scene) and `edit.json`.

## Install
1. Put this folder at `~/.claude/skills/pov-story/`.
2. Install Blender 4.2+ and the Scales Blender MCP (free, from the same drop page).
3. ffmpeg and Python with `numpy scipy`.
4. Optional: the Higgsfield MCP for narration, rigged characters and AI face close-ups.

## Try the example
```
blender -b -P example/build_highway.py -- --save /tmp/highway.blend
blender -b /tmp/highway.blend -P blender/render_shots.py -- --out example/shots --percent 50
python3 cut.py build example/edit.json
```

## Use
Open Claude Code:
> /pov-story make a 70 second POV story about a delivery rider who finds a lost kid at the airport. Show me the script first.

## Credits
Fonts: Montserrat, Courier Prime (SIL Open Font License). All 3D assets are procedural. Music and SFX are synthesised by cut.py (yours to use).
