# Map Story Explainer: a free Claude Code skill for paper-map story videos

Say **"make a map story about the Louisiana Purchase"** and Claude makes a 35 to 45 second explainer video of a true
story, told on an old engraved paper map:

- **an engraved map on old paper:** sea drawn with fine horizontal lines and rings along the coast, land with steep
  diagonal lines, a dashed grid, spaced serif labels;
- **one yellow subject at a time:** the country or place the story is about fills in mustard yellow with a fine
  crosshatch, wiping up from the bottom as the narrator names it; the other side sits in grey crosshatch;
- **a torn caption card** in the top left with a yellow "FIG. 01" tag, typing its two short lines as the words are said;
- **ransom-note numbers:** cut-out letters in black, white and yellow that pop in one by one, with a yellow marker swipe;
- **paper stickers:** yellow typewriter tags pinned to places, handwritten marker notes ("OOPS."), grey halftone
  sticker icons (a TV, a crowd, a clock, a gate, coins, a ship...), newspaper clippings, hand-drawn circles and arrows;
- **a camera that flies** from place to place and drifts slowly inward, never sitting still;
- **the facts first:** Claude checks every number in two sources and keeps them in `sources.md` before it writes a word.

No footage, no stock art, no AI images or video. Every frame is drawn in code in a headless browser. The map is
Natural Earth (public domain) and the fonts are open-licence fonts that come with the kit.

**Example:** `map-story-explainer/examples/berlin_wall/` is "The Berlin Wall opened by mistake" (45 s): its script,
sources and the full `story.json`.

## What you need

A Claude subscription (Claude Code comes with Pro and Max) and Python 3.10 or newer. Nothing else is required.

The first time, Claude runs `scripts/setup.py`, which checks for and (if you say yes) installs:
- **numpy, Pillow, websockets, imageio-ffmpeg** (ffmpeg comes with it);
- **faster-whisper** (MIT) to time every spoken word, and **kokoro-onnx** with the **Kokoro-82M voice** (Apache-2.0),
  a free voice that runs on your computer (about 340 MB);
- **a browser to draw the frames in:** Google Chrome or Microsoft Edge (whichever you have).

Optional extras:
- **ElevenLabs** for a studio voice, music and sound effects, if you have your own key (set `ELEVENLABS_API_KEY`).
- **Piper**, another free local voice, if you already use it.
- **Your own voice:** record the lines and give Claude the file.
- **No voice at all:** a silent timing track, so you can add a voice later in any editor.

Sound effects and music are files you bring (or make with ElevenLabs). Without them, the video has the voice only.

## Install

Copy the `map-story-explainer` folder into `~/.claude/skills/` (on Windows: `C:\Users\<you>\.claude\skills\`).

## Make a video

1. Make an empty folder and open Claude Code in it.
2. Say **"make a map story about ..."**, or **"pitch me 3 map stories"**.
3. Claude checks the facts and shows you the script (about 100 words). Say "go", or give notes.
4. Claude records the voice, plans the beats and shows you a still of every beat. Say "go", or give notes.
5. Claude renders the video on your CPU (about 1 to 3 minutes for 45 seconds on a normal computer), mixes the sound
   and checks a contact sheet of the whole video.
6. You get `<story>/out/<name>_16x9.mp4` (1920x1080, 30 fps), and on request a 1080x1920 cut for phones.

## What's in it

- `map-story-explainer/SKILL.md`: the steps Claude follows.
- `map-story-explainer/reference/look.md`: the look, and how to plan beats so it holds.
- `map-story-explainer/reference/story_format.md`: everything `story.json` can say.
- `map-story-explainer/renderer/`: `engine.js` (the map, the camera and every paper element) and `icons.js` (the stickers).
- `map-story-explainer/scripts/`: `setup.py`, `new_story.py`, `voice.py`, `plan.py`, `render.py`, `sound.py`,
  `encode.py`, `check.py`, and `build_world.py` (rebuilds the map file from Natural Earth if you want another scale).
- `map-story-explainer/data/`: `world.js` (every country, coastline and border) and `countries.md` (the country ids).
- `map-story-explainer/fonts/`: Newsreader, Fraunces, IM Fell English SC, Instrument Serif, IBM Plex Mono,
  Caveat Brush, Anton, Oswald and Cinzel, all under the SIL Open Font License (`fonts/OFL.txt`).

## Licence

The code is MIT (`LICENSE`). The fonts are SIL OFL 1.1. The map data is Natural Earth, public domain.
