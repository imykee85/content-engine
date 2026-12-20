# Science Shorts Studio: a free Claude Code skill for animated science Shorts in the big-channel style

Say "make a science short about how heavy a cloud is" and Claude makes a 45-80 second vertical animated explainer in the format the biggest animated science channels use:
- **the facts first:** it searches the web, keeps a sources file with read dates, and leaves out anything it can't verify;
- **the format:** the claim said over a title card from the first frame, a chain of facts where every sentence is a picture, big numbers turned into everyday objects ("100 elephants"), a twist and a short punchline;
- **flat-vector scenes drawn in code:** bright gradient backgrounds, soft shaded shapes with a shadow side and a light rim, objects with faces, chunky labels that pop in on their word, magnifier insets, balances and counters, a new scene every 2-3 seconds and something moving in every frame;
- **a voice-over from a free voice that runs on your computer** (or your own recording), with small burned-in captions timed to every word;
- **music and sound made in code:** a warm synth bed, pops, whooshes, bloops, rain.

There's no footage, no stock art, no AI images or video and no downloaded music. Every picture is drawn by Claude in SVG and every sound is synthesized.

You get a 1080x1920 master for Shorts, Reels and TikTok, a 1008x1152 cut for X under 10 MB (drawn natively at 7:8, so it fills the tile), the covers, the sources and a check report.

**Example:** the 56 s Short on the page you downloaded this from (left out of this zip to keep it small), "This Cloud Weighs 100 Elephants!": the skill's worked example, made end to end by the skill with the free voice.

## What you need

A Claude subscription (Claude Code comes with Pro and Max). Nothing else: no other accounts, no API keys, no paid tools and no graphics card.

Claude Code installs these free tools once per computer:
- A Python environment in `~/.cache/science-shorts` with numpy, Pillow, imageio-ffmpeg (ffmpeg), kokoro-onnx, faster-whisper and websockets.
- The Kokoro-82M voice (Apache-2.0), the faster-whisper base.en timing model (MIT) and the Nunito caption font (SIL OFL), about 500 MB together.
- A browser to draw the frames in: it uses Google Chrome or Microsoft Edge if you have one, or else installs Playwright's free Chromium.

Python 3.10 or newer must be on the computer (python.org).

## Install

Copy the `science-shorts-studio` folder into `~/.claude/skills/` (on Windows: `C:\Users\<you>\.claude\skills\`). That's all; Claude runs the setup the first time you use it.

## Make a Short

1. Make an empty folder and open Claude Code in it.
2. Say **"make a science short about ..."** with the fact or topic, or "you pick".
3. Claude finds the facts and shows you the script line by line with the sources. Say "go", or give notes.
4. Claude records the voice, plans a scene every few seconds with a label on each key word, and draws three scenes, a style board, for you to approve.
5. Claude draws every scene and renders both cuts on your CPU (about 8 minutes for a 56 s Short on a normal 6-core computer). It mixes the sound and burns in the captions. Then it checks every frame:
   - a contact sheet every 0.5 s that it judges tile by tile;
   - flicker, frozen stretches, and a new picture for every caption;
   - loudness and the X file size.
6. **You get** `out/<name>_9x16.mp4`, `out/<name>_x_7x8.mp4`, two covers, `sources.md` and `qa/report.md`.

A new Short takes about 3-4 hours end to end. The sources and script take about 40 minutes, the drawing and fixing take most of the rest, and the machine time (voice, render, encode, checks) is about 12 minutes.

## What's in this download

- `science-shorts-studio/SKILL.md`: the steps and the rules Claude follows.
- `science-shorts-studio/reference/style.md`: the format, measured frame by frame on four reference Shorts (3.6M-5.2M views): length, pace, scenes a minute, title cards, labels, captions, sound.
- `science-shorts-studio/reference/scenes.md`: how to draw scenes with the library, and the patterns that make them read like the format.
- `science-shorts-studio/renderer/`: `flat.js` (the drawing library and the transitions) and `render.py` (headless Chrome, frame by frame).
- `science-shorts-studio/scripts/`: the pipeline scripts.
  - `setup.py`: the free tools.
  - `new_short.py`: a new folder with a starter style board.
  - `check_script.py`: checks the script against the format.
  - `narrate.py`: the voice, the word times and the caption chunks.
  - `import_voice.py`: your own recording instead.
  - `plan.py`: the scene plan timed to the words, and the sound cues.
  - `sound.py`: music and effects, synthesized.
  - `encode.py`: captions and both cuts.
  - `check.py`: the checks and the contact sheets.
- `science-shorts-studio/examples/cloud_weight/`: the worked example. It has the sources, the script, the shot plan and `scenes/scenes.js` with all 20 scenes.

## What it can't do (yet)

- **Flat 2D only.** No 3D, no photoreal, no lip sync (mouths are set per scene).
- **Simple characters.** People are generic flat figures that face you; side views and complex actions take extra drawing.
- **No maps built in.** A world map needs its shapes drawn or a public-domain outline added to the Short's folder.
- **Listen yourself.** The music and effects are synthesized, so listen once before you post.
- **The voice:** Kokoro speaks English and stays calm; it can't act or shout.
- **Only sourced facts.** A topic without solid sources won't make it past step 1.

## Rules it keeps

- Every fact in the voice, captions and pictures is checked first; anything unverified stays out and is listed as left out.
- No footage, photos, stock art, AI images or downloaded sounds or music: everything is drawn or synthesized.
- No other channel's characters, mascots, logos or music, and no real person's likeness or voice. It copies the format, not the art.
