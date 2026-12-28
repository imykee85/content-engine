# Film craft finds (2026-12-28)

The owner sent four lists of repos. The first pass only skimmed them. They were then read properly (their guides and licences) and this file corrected. Nothing was installed or run. Here is what was worth keeping, and why the rest was left.

## Kept here

| Folder | What it is | Use it for | Licence | Source and version |
| --- | --- | --- | --- | --- |
| `kimodo/` | NVIDIA's model that writes real human movement from words, trained on 700 hours of recorded people | A person acting in our 3D scenes: walking, stopping, celebrating. Up to 10 s a take, 30 pictures a second. Can be held to our own key poses. Runs on an NVIDIA card (Modal) | Code Apache-2.0, model: NVIDIA Open Model License, commercial use allowed | nv-tlabs/kimodo, Kimodo-SOMA-RP-v1.2 |
| `physika/` | Cloth, soft bodies and liquid for Blender | The race suit moving, champagne as real liquid with foam and spray. Cloth needs an NVIDIA card | Engine MIT or Apache-2.0, Blender add-on GPL-3.0 | voyager-so/physika 35bc9d1 |
| `earshot/` | Makes sounds rebuilt from public-domain recordings, and listens to a mix | Cork pop, champagne poured, crowd cheer, applause, footsteps, cloth | MIT | Leonxlnx/earshot 613c867 |
| `sounds/` | Confetti, popper, applause, burst | The celebration | CC0 | wyzowl/sfx-kit 92780e7 (320 sounds there) |
| `cinematic-city/` | How a photoreal Blender city was made in code: camera matching, sun, materials, people whose feet do not slide, checks, every mistake | Our stadium, crowd and final render checks | MIT | Prithvi-Web/cinematic-city-blender e507bb4 |
| `blender-checks.md` | Checks for movement, materials, scale and light in Blender | Every Blender shot | our own notes | |
| `living-motion/` | Rules that make a figure feel alive: breathing, weight, follow-through, arms that never mirror | How the driver acts | MIT | rossark0/rossark-motion-skill a64ec17 |
| `cut-rules/` | Cuts keep the same direction and speed on both sides; hold still before a climax | Joining shots | Apache-2.0 | heygen-com/hyperframes 24d6e14 |

Kimodo's own limits: say one or two actions a take, start with "A person ...". Opening champagne is not something it was trained on, so that part is posed by hand. Feet can slide: check them.

## Good, not needed now

| Repo | What it does | Licence |
| --- | --- | --- |
| TiElixir/blender-anything | Rebuilds a real place in Blender from a phone video, true size, same light | MIT |
| Nyxera0x/blueprint | A sketch or plan becomes a house that builds itself | MIT |
| michaelrubloff/splat-walkthrough | Films a walk through a 3D scan | Apache-2.0 |
| voyager-so/vork | Its own 3D engine, faster than Blender's quick mode. We would have to rebuild our scenes | MIT or Apache-2.0 |
| NVlabs/nanolize | Films from code in fewer steps | Apache-2.0 |
| artemnovitckii/claude-animation-skills | 15 looks: PS2, Sims, Roblox, paper collage, Minecraft | MIT |
| alexgreensh/anidoodle | 32 hand-drawn styles | Apache-2.0 |
| xikhar/pixelcore | Pixel art with real light | MIT |
| gokayfem/shader-skills | 275 light, water, smoke and sky functions | MIT |
| JDhruv14/line-art-animation | Ink figures that walk | MIT |
| nolangz/pixel2motion | Animates a flat logo | MIT |
| atharvamhaske/viral-hook-launch | A website becomes a 7 second film | MIT |
| wheresryan22/anatomy | An idea drawn as a working machine | MIT |
| HarukiExplorer/TsubuNova | Spark and smoke effects for games | MIT |
| Forward-Future/scarlet | Edits filmed footage from words | MIT |
| nexu-io/openmotion | Remakes a reference video with HTML | Apache-2.0 |
| neuregex/freefield | 100+ image and video apps on open models | MIT |
| mirli-ai/soundbox (Mirli) | Voices, songs and effects on your own computer. Each model has its own licence | MIT |
| DozenTwelve/Papermorph | Books into paper-puppet films | MIT |
| azakhary/humanoit | Character maker in the browser. Its bodies come under other companies' terms | MIT code only |
| toyxyz/toyxyz_RGBMocap | A phone video of a person becomes 3D movement. Most of its models are non-commercial | MIT code only |
| toyxyz/toyxyz-motion-ai-tool | Kimodo inside Blender, on Windows | GPL-3.0 |
| yanqinJiang/Animate3D | 2024 research, overtaken by Kimodo for people | Apache-2.0 |

## Already ours

cinecode, cinetic, Three.js, FFmpeg, Remotion, GSAP, and Blender itself (we drive it directly, so mcp-for-blender is not installed; its guides gave `blender-checks.md`). We only had a copy of subtle's description, so it is now in `../studio-kit/subtle/`.

## Left out

- Games and game engines, no use for films: street-racing-unity, ALS-Community, DelayNoMore, opensurge, SNKRX, project-skylines, BYTEPATH, dust, scatter, VisualEffectGraph-Samples, KvantSpray, MetavidoVFX, Newtonian-Particle-Simulator, PixiEditor.
- shader-effects/shaders: the address does not open.

Moved to `../studio-kit/`: subtle, teardown, motionsites, guizang-game-skill, arnis, godot-pixel-beach-water, popost (never inside Eclipse). The 15 motion design addresses are now opened and written up in `../studio-kit/design-references.md`.
