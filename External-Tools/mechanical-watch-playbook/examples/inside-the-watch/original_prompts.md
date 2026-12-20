# Inside the Watch: the two production prompts

**A historical example, not a template.** These are the two prompts that produced the film, sent one after the other to GPT-6.3 Astra in Codex. The first built a 9.6-second loop of the working movement. The second turned that project into the 14-second exploded view. They were written for this one video. For your own film, use `MASTER_PROMPT.md` or `universal-prompts/` instead.

The project folder held three reference videos, which aren't included, and the watch assets named in the first prompt. The skeleton watch model and the simulator file the film uses are in `source/assets/`. The exploded watch model was inspected but not used, and isn't included.

## Prompt 1: the working movement

````text
Create an original, visually satisfying 3D animation showing the inner workings of a mechanical wristwatch.

PROJECT DIRECTORY

Work in the current project folder. All new project files, renders, scripts, and outputs must be stored inside this directory.

AVAILABLE REFERENCE VIDEOS

1. Technical reference — mechanical watch escapement:
 references/01-watch-escapement.mp4

2. Short-form gear mechanism animation:
 references/02-gears.mp4

3. Short-form mechanism animation:
 references/03-mechanism.mp4

Reference channel:
https://www.youtube.com/@Simple.Motions/shorts

AVAILABLE 3D ASSETS

Skeleton mechanical watch:
 assets/watch/skeleton-watch.glb

Exploded watch model:
 assets/watch/exploded-watch.glb

Mechanical watch simulation source code:
 assets/watch/watch-simulator/

STEP 1 — RESEARCH AND ANALYSIS

Before creating anything, verify that all downloaded files exist and are valid.

Analyze the reference videos frame by frame using FFmpeg or other available local tools.

Study their:
- Visual composition
- Camera position
- Mechanical motion
- Lighting and materials
- Animation speed
- First-frame visual hook
- Loop construction
- Overall visual satisfaction

Understand why the short animations are engaging.

Inspect the available GLB models, their geometry, individual components, object hierarchy, materials, and local rotation pivots.

Study the watch simulator source code to understand the movement of the gears, escapement, and balance wheel.

Use the references to understand the format, not to reproduce someone else's video or creative assets.

STEP 2 — CREATIVE DIRECTION

Create a single, beautiful mechanical watch animation.

The goal is to combine the hypnotic mechanical motion of short engineering animations with the visual quality of a premium luxury watch commercial.

The mechanism should be the main subject, not the watch strap or exterior design.

Show:
- Interlocking brass and gold gears
- Polished steel components
- Ruby jewel bearings
- Oscillating balance wheel
- Expanding and contracting hairspring
- Working escapement
- Synchronized mechanical motion

Use physically coherent gear movement. Do not randomly rotate disconnected decorative gears.

Make the animation immediately interesting from the first frame.

STEP 3 — VIDEO STRUCTURE

Total duration: approximately 8–10 seconds.

0–1 seconds:
Immediately show a beautiful close-up of the watch with visible moving mechanical components.

1–3 seconds:
Reveal the internal mechanism through a smooth cutaway or controlled camera movement.

3–8 seconds:
Focus on the mesmerizing interaction between the gears, balance wheel, and escapement.

Final seconds:
Return seamlessly to the opening composition, creating a natural loop.

Avoid slow introductions, unnecessary transitions, excessive camera movement, or static shots.

STEP 4 — VISUAL QUALITY

The animation must look premium, physically realistic, and professionally rendered.

Use:
- Photorealistic PBR metallic materials
- Brushed and polished metal surfaces
- Subtle micro-scratches
- Gold and brass components
- Deep dark background
- Cinematic studio lighting
- Beautiful metallic reflections
- Carefully controlled macro depth of field
- High-detail geometry
- Smooth, satisfying movement

Keep the important mechanical components sharp and clearly visible.

Avoid:
- Cheap-looking plastic materials
- Cartoon-like geometry
- Random floating gears
- Mechanically incorrect movement
- Intersecting components
- Excessive motion blur
- Overly dark scenes
- Brand logos
- Watermarks

STEP 5 — TECHNICAL REQUIREMENTS

- Vertical 9:16 format
- 1080 × 1920 resolution
- 30 FPS
- MP4, H.264
- Seamless loop
- No voiceover
- No generative video services
- No paid video generation APIs

The entire animation must be created programmatically using code, local rendering tools, and the available free 3D assets.

Use the most suitable rendering approach available in the local environment.

If the downloaded models are visually insufficient, improve their geometry, materials, and mechanical components procedurally rather than accepting poor visual quality.

Optionally create subtle mechanical ticking and clicking sounds programmatically.

STEP 6 — QUALITY CONTROL

Do not immediately render the final video.

First create a lightweight preview render.

Inspect multiple frames and check:
- Visual quality
- Mechanical correctness
- Camera framing
- Lighting
- Gear synchronization
- Visibility of individual components
- Loop continuity

Fix any issues and repeat the preview process until the animation looks professional.

Only then render the final high-quality video.

STEP 7 — DELIVERABLES

Save the following inside the project directory:

- final.mp4
- All source code
- Rendering scripts
- Editable scene files, if applicable
- README.md with reproduction instructions
- CREDITS.md containing asset sources, licenses,
  attribution, and modification information

Keep the workflow reusable for future mechanical animations.

Track the actual development and rendering time, and report any external costs accurately.

Do not stop after writing a plan or generating code.

Execute the workflow, inspect the actual rendered output, improve it, and deliver the finished video.
````

## Prompt 2: the exploded view

Sent in the same session once the first film was finished.

````text
The current watch animation looks visually polished, but it feels like a static product showcase. For almost 10 seconds, we are looking at essentially the same mechanism ticking.

I want to turn it into a visually addictive, cinematic journey inside a mechanical watch.

Keep the existing project, models, assets, materials, and rendering pipeline. Do not start from scratch.

Create a new 14-second animation with the following sequence:

**0–1s — Immediate visual hook**

Show a complete, functioning mechanical watch from a cinematic three-quarter angle. Immediately push the camera toward it as the crystal begins to lift away.

**1–4s — Dramatic exploded view**

Disassemble the watch in mid-air. Separate the crystal, case, hands, dial, bridges, screws, gears, and internal mechanical components into distinct layers.

Make the disassembly beautifully choreographed, with precise, staggered movements. The viewer should clearly see the incredible complexity hidden inside a seemingly simple watch.

**4–7s — Dive inside**

Fly the camera between the separated layers and into the actual mechanism.

Transition from a human-scale object to a microscopic world of polished metal, golden gears, ruby bearings, and moving mechanical components.

The camera must move through genuine 3D space, not simply zoom into a top-down view.

**7–11s — Extreme mechanical macro**

Reveal the gear train, interacting gear teeth, escapement, oscillating balance wheel, and hairspring through dynamic macro perspectives.

Make the transmission of motion visually understandable and satisfying. Keep connected components moving in a mechanically plausible way.

**11–14s — Satisfying reassembly**

Pull the camera back as every component returns precisely to its original position. The complete watch resumes operation. Create a seamless loop if possible.

Visual direction:

- Premium cinematic 3D mechanical animation.
- Strong depth, perspective, and foreground parallax.
- Preserve the existing gold, steel, blue, and ruby materials.
- Beautiful metallic reflections and controlled studio lighting.
- Introduce something visually new every 1–2 seconds.
- Precise mechanical clicks and ticking synchronized with the animation.
- No unnecessary text, logos, or narration.
- No slow, static product shots.
- No geometry clipping or camera movement through solid objects.

Reuse the existing downloaded assets wherever possible. Add or separate geometry only where necessary.

Use code and local rendering only. Do not use paid video generation APIs.

Render a lightweight preview first to verify the camera choreography, disassembly, internal fly-through, and reassembly. Then render the final 1080 × 1920, 30 FPS video as final_v2.mp4. Preserve the existing final.mp4.
````
