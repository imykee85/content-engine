# Mechanical Watch — Exploded View

A free workflow for making original 3D animations of working mechanisms with a coding agent: exploded views, camera flights inside and reassembly, with mechanically coherent motion, rendered entirely by code.

By [@itsmarinasid](https://x.com/itsmarinasid). Version 1.0, December 2026.

## How it works

You give a coding agent a mechanism, the 3D models you're allowed to use and optionally an engineering source and a few style references. It inspects the models and references, proposes concepts and a storyboard, builds the assembled mechanism with real couplings, choreographs the exploded view and the camera flight, reviews the actual frames with you, then renders, verifies and documents the film. Every frame is drawn by code the agent writes, so you get editable source and an editable scene as well as a video.

There are three ways to run it, all with the same steps and approval checkpoints:

1. **Master prompt** (`MASTER_PROMPT.md`): one prompt for the whole workflow.
2. **Five-step workflow** (`universal-prompts/`): one prompt per step.
3. **Installable skill** (`skills/mechanical-animation-builder/`): for Codex and Claude Code.

## Contents

```
START_HERE.md                         one-minute overview
QUICK_START.md                        setup and tips for each step
MASTER_PROMPT.md                      the whole workflow in one prompt
universal-prompts/                    the same workflow as five step-by-step prompts
  01_analyze_references.md
  02_build_mechanism.md
  03_exploded_view.md
  04_review_and_improve.md
  05_render_full_video.md
skills/mechanical-animation-builder/SKILL.md   the same workflow as an agent skill
format-guides/mechanical_exploded_view.md      creative and technical notes
examples/inside-the-watch/
  original_prompts.md                 the two prompts behind the demo film
  poster.jpg, contact_sheet.jpg       stills from the film
  source/                             the film's complete source, assets and editable model
CREDITS.md                            assets, licenses and inspiration
LICENSE                               MIT for the original work, and the third-party licenses
```

## The demo film

**Inside the Watch**: 14 seconds, 1080 × 1920 at 30 fps, H.264 with stereo AAC, looping. Made with GPT-6.3 Astra from two prompts, in 40 min 37 s of measured production time, with $0 in video-generation credits. The first prompt built the working movement as a 9.6-second loop; the second turned it into the exploded view. The picture is rendered with Metal from an Objective-C++ host and a C++ scene, the sound is synthesized in Python, and FFmpeg encodes it. Details are in `examples/inside-the-watch/source/README.md`.

The gear train, escapement and hairspring move with real ratios and timing. The disassembly, the pause of the train while it's apart and the camera path are choreographed: the film is a kinematic cutaway, not a simulation of torque or timekeeping.

## What's tested and what isn't

| | Status |
| --- | --- |
| **Inside the Watch** | Made end to end from the two prompts in `examples/inside-the-watch/original_prompts.md`. |
| **Rebuilding the demo from `source/`** | Tested on an Apple silicon Mac from a clean copy of this folder. The editable model and the soundtrack came out identical to the originals; the picture matched within GPU rounding (average PSNR 46 dB), not byte for byte. Needs a Mac with a Metal GPU; not tested on other Macs. |
| **Universal prompts, master prompt and skill** | Written from that project so they work for other mechanisms and computers. Not run end to end in this form yet. |
| **Other mechanisms, and Windows or Linux** | Not tested yet. The renderer would need to be rebuilt for them. |

## Installing the skill (optional)

The skill is the same workflow, packaged so your agent can follow it when you ask for a mechanical animation. Run these commands from inside this folder.

**Codex** looks for skills in `.agents/skills/` inside your project, and in `~/.agents/skills/` for all projects:

```bash
mkdir -p ~/.agents/skills && if [ -e ~/.agents/skills/mechanical-animation-builder ]; then echo "Already installed: nothing was changed."; else cp -R skills/mechanical-animation-builder ~/.agents/skills/; fi
```

Then type `$mechanical-animation-builder` (or choose it from `/skills`) and describe your animation. Restart Codex if the skill doesn't appear.

**Claude Code** looks for skills in `.claude/skills/` inside your project, and in `~/.claude/skills/` for all projects:

```bash
mkdir -p ~/.claude/skills && if [ -e ~/.claude/skills/mechanical-animation-builder ]; then echo "Already installed: nothing was changed."; else cp -R skills/mechanical-animation-builder ~/.claude/skills/; fi
```

Then type `/mechanical-animation-builder` and describe your animation. Start a new session if it doesn't appear.

These commands never overwrite a skill that's already installed. To update it, remove or rename the old folder first.

To install it for one project only, copy the folder into that project's `.agents/skills/` (Codex) or `.claude/skills/` (Claude Code) instead.

Other agents: use `MASTER_PROMPT.md`, which works anywhere you can paste text.

## What's not included

- No reference videos. The format inspiration is credited in `CREDITS.md`.
- No rendered films. `bash v2/render.sh final` in `examples/inside-the-watch/source` rebuilds the master on a Mac with Metal.
