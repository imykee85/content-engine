# Riddle Studio: a free Claude Code skill for animated riddle Shorts

Say **"make a riddle video"** and Claude invents a riddle nobody has seen, proves it has exactly one answer, and animates it as a 45-60 second vertical Short in the style of the big animated riddle lessons, played by famous characters everyone knows:
- **a brand-new riddle,** written by Claude, or your own;
- **a famous cast:** the Hatter, the Cheshire Cat and the Queen of Hearts guard the doors of Wonderland's hall of doors by default, drawn from John Tenniel's 1865 illustrations. Other public-domain casts (Oz, Greek gods, Sherlock Holmes, Dracula, King Arthur...) are in `reference/casts.md`;
- **proof first:** Claude writes the riddle as a small Python model and a checker tries every possible world. If there isn't exactly one answer, the riddle gets fixed before anything is drawn;
- **bright storybook scenes:** a sunny hall of doors with striped rose wallpaper, painted doors that swing open onto the garden, and a clear pool of tears that mirrors the room, in the colours of the old coloured editions (a dark night look is there too if you ask for it);
- **hand-lettered clues** that pop on the word they're spoken, a countdown clock in the corner, "pause now and solve it yourself" with an ANSWER IN 3-2-1 beat, then the solution step by step with ticks, crosses and stamps;
- **a voice-over** with a free local voice (or your own recording), a synthesized music bed, sound effects and small burned-in captions for muted autoplay.

No footage, no stock art, no AI images or video, no downloaded music. Every frame is drawn in code and every sound is synthesized.

You get a 1080x1920 master for Shorts, Reels and TikTok, a 1008x1152 cut for X under 10 MB, two covers, the riddle's proof and a check report.

**Examples:** `examples/wonderland_cover_9x16.jpg` is from "Can you solve the Wonderland riddle?" (56 s, 18 shots), and `examples/sinking_temple_cover_9x16.jpg` is the same riddle in the temple world. Their riddle models and proofs, scripts, shot plans and scenes are in `riddle-studio/examples/`. `examples/moon_gem_cover_9x16.jpg` is from "the stolen moon gem riddle" (40.2 s, the free Kokoro voice), the skill's test run, in `riddle-studio/examples/moon_gem/`.

## What you need

A Claude subscription (Claude Code comes with Pro and Max). Nothing else: no other accounts, no API keys, no paid tools and no graphics card.

The first time you use it, Claude Code installs these free tools:
- **a Python environment** in `~/.cache/riddle-studio` with numpy, Pillow, imageio-ffmpeg (ffmpeg), kokoro-onnx, faster-whisper and websockets;
- **the Kokoro-82M voice** (Apache-2.0) and the faster-whisper base.en timing model (MIT);
- **a browser to draw the frames in:** Google Chrome or Microsoft Edge if you have one, or else Playwright's free Chromium.

That's about 500 MB in all, and it needs the internet once. After setup everything runs offline on your computer. Python 3.10 or newer must be on the computer (python.org).

## Install

Copy the `riddle-studio` folder into `~/.claude/skills/` (on Windows: `C:\Users\<you>\.claude\skills\`). That's all.

## Make a video

1. Make an empty folder and open Claude Code in it.
2. Say **"make a riddle video"**, with a cast (Wonderland is ready), how hard you want it, or "you pick".

**Public-domain characters only:** Claude casts characters from public-domain books, drawn as the original book shows them, never a film version or a modern owned character.
3. Claude writes three candidate riddles, picks the best, writes it as code and runs the proof. It shows you the riddle, the answer and the trap (the wrong answer people will give). Say "go", or give notes.
4. Claude writes the script in the format's shape, records the voice with the free local model (or you record the lines yourself) and draws three key frames for you to approve.
5. Claude draws every scene and renders on your CPU: about 10 minutes for a 55-second video on a normal 6-core computer. It mixes the sound and checks the result:
   - a contact sheet, judged tile by tile;
   - clues timed to their words;
   - the pause beat and the countdown;
   - loudness;
   - the X file size.
6. You get `out/<name>_9x16.mp4`, `out/<name>_x_7x8.mp4`, two covers, `riddle/proof.md` and `qa/report.md`.

A new riddle Short takes about 3-4 hours end to end, almost all of it Claude's work.

When you post it, ask the question ("can you solve it before the timer hits 0?") and keep the answer out of the caption: the replies fill up with guesses.

## What's in it

- `riddle-studio/SKILL.md`: the steps and rules Claude follows.
- `riddle-studio/reference/style.md`: the format: the shape of a riddle Short, the look, the sound, and what makes a good new riddle.
- `riddle-studio/reference/casts.md`: the worlds, the public-domain rule, and safe casts to build.
- `riddle-studio/reference/scenes.md`: every drawing call, with the shot patterns.
- `riddle-studio/renderer/`:
  - `paint.js`: the canvas library: light pools, stone, doors, water reflections, guardians, the lantern figure, hand lettering, marks, the clock, transitions;
  - `render.py`: headless Chrome, frame by frame, CPU only.
- `riddle-studio/scripts/`:
  - `setup.py`, `new_short.py`;
  - `prove.py`: tries every possible world and checks there's exactly one answer;
  - `check_script.py`: the script against the format;
  - `narrate.py`: the voice; `import_voice.py`: your own voice instead;
  - `plan.py`: the shot plan, timed to the words;
  - `sound.py`: music, ambience and effects;
  - `encode.py`: both cuts; `check.py`: the checks and the contact sheets.
- `riddle-studio/fonts/`: Amatic SC, IM Fell English SC and Nunito (SIL OFL).
- `riddle-studio/examples/`: three worked examples (Wonderland, the sinking temple, the stolen moon gem).

## License

The code is MIT (see `LICENSE`). The fonts are SIL OFL 1.1 (`riddle-studio/fonts/OFL.txt`, `OFL-Nunito.txt`, `OFL-IMFell.txt`). Alice's Adventures in Wonderland (1865) and Tenniel's illustrations are public domain. Kokoro-82M is Apache-2.0 and faster-whisper is MIT; both are downloaded by `setup.py`, not shipped here.
