# External tools

Third-party projects kept here for reference and reuse. Each folder is a copy of the original upload, unchanged except for leaving out `node_modules`.

| Folder | What it is | Licence | Notes |
| --- | --- | --- | --- |
| `cinetic/` | Cinetic v3: motion design skill and Remotion kit (`skills/cinetic/kit`) | MIT (Leonxlnx, 2026) | Kit type check and a test still render passed. Run `npm install` in `skills/cinetic/kit` first. |
| `one-more-scroll/` | "Why your brain wants one more scroll": Metal-based render | MIT for the code (Marina, 2026). Brain models in `assets/` are CC BY-SA 3.0; head scan has its own licence (see `THIRD_PARTY_NOTICES.md`) | Needs macOS with a Metal GPU and Avenir Next fonts. Cannot run on Linux. |
| `pov-story/` | POV story shorts skill for Blender | No licence file in the upload | Needs Blender 4.2 or newer. The EEVEE engine name must be patched for Blender 4.2+ (renamed to `BLENDER_EEVEE_NEXT`). Test-rendered on Blender 4.4.3 with the patch. |

Check each licence before using the work commercially.

## Batch 2

| Folder | What it is | Licence | Notes |
| --- | --- | --- | --- |
| `map-stories/` | Map story explainer kit | MIT | Code only. |
| `ai-history-shorts/` | Painted 2D history Shorts | MIT | Needs ChatCut Desktop and web research. |
| `stickman-advanced/` | Stick-figure story Shorts, advanced kit | MIT | Code only. Largest folder (about 19 MB). |
| `explainer-reel-studio/` | Lecture-style explainer reels | MIT | Code only. |
| `science-shorts-studio/` | Flat-vector science Shorts | MIT | Needs web search. |
| `riddle-studio/` | Animated riddle Shorts | MIT | Code only. Includes public-domain character reference images. |
| `story-video-studio/` | 3D low-poly survival stories | MIT | Code only. |
| `whatif-3d-studio/` | 3D "what if" explainers | MIT | Needs Blender. |
| `military-history-explainers/` | 3D explainers of old machines | MIT | Needs Blender EEVEE. |
| `rule-world-studio/` | Blocky 3D rule-world stories | MIT | Needs Blender EEVEE. |
| `finn-x-blender-mcp/` | Single-file skill for Blender MCP shots (`SKILL.md`) | Not stated | Needs Blender with an MCP add-on and the author's own model files. |
| `cinema-prompt-library/` | 45 Blender cinema prompts (PDF) | Not stated | Companion to `finn-x-blender-mcp`. |
| `mechanical-watch-playbook/` | Exploded-view mechanism films, with the "Inside the Watch" example | MIT for the code; Skeleton Watch model is CC BY 4.0 (credit it when shared); watch-simulator code is MIT | Example renderer targets macOS and Metal. The workflow works with Blender. Credits say it was made with GPT-6.3 Astra. |

## Batch 3

None of these have been installed or test-run here yet.

| Folder | What it is | Licence | Notes |
| --- | --- | --- | --- |
| `video-shotcraft/` | Product promos in Remotion: shot recipes, beat sync, sound design, browser editor | Apache-2.0 | Copy of the `imykee85/video-shotcraft` fork. Keep the licence and notices. |
| `recut/` | Learns an edit style from reference videos, then edits your clips that way | MIT | |
| `marketing-videos/` | Launch films in Remotion, reference measuring, 3D devices, sound design | MIT | Its AI footage step uses Higgsfield. |
| `every-frame-is-code/` | Motion design rules, review checklist and a runtime | MIT | |
| `cinematic-video-skill/` | History and brand films with original music | MIT | |
| `cinecode/` | Films and ads made in code | MIT | Its `SKILL.md` declares an automatic hook on every message; leave it off unless wanted. |
| `escapement/` | A finished 36 s Blender film with its source | MIT | Example only. |

Remotion, used by several of these, needs a paid licence for companies above a small size.

## Batch 4: video deconstruction

| Folder | What it is | Licence | Notes |
| --- | --- | --- | --- |
| `rea-video/` | Breaks a video down shot by shot and plans a remake | Apache-2.0 | Full original package (`pip install .`). |
| `reanimate/` | Clones an animation into code and checks it frame by frame | MIT | Full original with scripts. Needs Bun, Chromium and ffmpeg. |
| `clipmimic/` | Mimics a short video | MIT | Generation uses Replicate (paid key). |
| `video-production-deconstructor/` | How a video was edited and animated | MIT | Guide only: the upload has no tool program. |
| `ffmpeg-video-recreator/` | Keyframes, shot list and remake prompts | MIT | Guide only: the upload has no scripts. |
| `ai-video-prompt/` | Turns a video into generation prompts | Non-commercial licence; the owner has the author's written go-ahead | Needs OpenRouter and DeepSeek keys. |
| `film-craft-finds/` | The best of about 60 repos the owner sent on 2026-12-28: human movement from words, cloth and liquid, recorded sounds, photoreal Blender, acting and cutting rules | Mixed, listed inside | Read its README first: it also says what every other repo was and why it was left. |
| `studio-kit/` | 23 tools for any project: art styles, logo motion, real places into 3D, effects, voices and music, social remakes | Mixed, listed inside | Read its README. Guides only; install a tool when a job needs it. |
| `character-tools/` | Blender Skills, Handcraft and Neko Animator: one script that installs all three, for posing, hands and checking characters | MIT | Installed and tested 2026-12-29. Read its README. |
| `motion-foundry/` | Seven steps for a title or logo film, from the look to the export | Not stated | Our own summary of a guide by @4rblaber, not a copy. Nothing to install. |
