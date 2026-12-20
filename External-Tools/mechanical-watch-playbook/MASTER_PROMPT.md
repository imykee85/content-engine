# Master prompt

Runs the whole workflow and stops for your approval at each checkpoint.

Open your coding agent in your project folder. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
I want to make an original 3D animation of a working mechanism, entirely with code: it comes apart in an exploded view, the camera flies inside while the parts keep moving, and everything reassembles. Work through the phases below in order. At every STOP, show me the result and wait for my approval before you continue. Never skip a STOP, even if you're confident.

INPUTS
- Mechanism: [MECHANISM, for example "a mechanical wristwatch", "a car gearbox", "a pin tumbler lock" or "a film camera shutter"]
- 3D assets: [ASSET FOLDER, for example ./assets, or "none"]. Models I'm allowed to use, ideally GLB or glTF, with their source and license.
- Optional engineering source: [SOURCE, for example a simulator, CAD files, drawings or a technical article, or "none"]
- Optional style references: [REFERENCE FOLDER, for example ./references, or "none"]
- Optional: length [DURATION, for example 10–15 seconds] and size [SIZE, for example 1080×1920]. If I left these blank, propose values that suit the mechanism.

RULES FOR THE WHOLE PROJECT
- Only describe what you have actually inspected. If you can't decode a clip, open a model or view frames, say so plainly and tell me what to install or provide instead. Judge results by looking at rendered frames, not by reading the code.
- References are for studying composition, camera, motion, pacing and loops. My film must be original: don't reuse their footage, frames, sound, titles or recognisable signature shots. Don't modify my reference files or my original assets.
- Use only assets whose license allows this use. Record each asset's source, author, license and what you changed. If an asset has no clear license, don't use its geometry or materials, and tell me.
- Every frame must be rendered by code you write: procedural modelling, the supplied assets, simulation, rendering and compositing. Don't use AI video generation services, paid video-generation APIs or stock footage. Any sound must also be made with code, or be clearly licensed for reuse.
- Mechanically coherent motion. Drive every moving part from one clock and real couplings: tooth counts, gear ratios, pitch spacing, escapements, cams and linkages. Meshing gears turn in opposite directions. Never spin a disconnected decorative part. Keep a list of what is modelled and what is choreographed for the camera.
- No clipping. Parts must not pass through each other, and the camera must not pass through solid objects. Check this by sampling every frame, not by eye alone.
- Make renders repeatable: an explicit time for every frame and fixed seeds. Keep analysis in ./analysis, source in ./src and renders in ./renders. Never overwrite an approved version: make new files.
- Ask before installing anything large or system-wide.
- Don't give numeric quality scores and don't claim the result matches the references. Describe concrete differences instead.
- Report times you measured, with render time separate from total time. Mark anything you didn't measure as unknown. Report any external costs.

PHASE 1. REFERENCES, ASSETS AND DIRECTION
1. Check that every supplied file exists and opens. For each model, list its meshes, hierarchy, materials, scale, units and the pivots of the parts that should move. Note what is missing or too coarse for close-ups.
2. If I gave an engineering source, study how it drives the mechanism, for example the beat of an escapement or the ratios of a gear train.
3. If I gave references, check which tools can read video (for example ffprobe and ffmpeg). For each clip record duration, size, frame rate and audio, sample frames across it and make a contact sheet. Note the first-second hook, composition, camera position and movement, lighting and materials, motion speed and how the loop closes.
4. Check the machine: operating system, GPU, rendering tools and libraries, ffmpeg and free disk space.
5. Propose two original concepts and recommend one: a storyboard with a timeline (for example a hook at 0–1 s, disassembly, a fly-through inside, an extreme macro of the moving parts and reassembly), the render approach for this machine, the main risks and the checks you'll use. Write a short style bible in ./analysis/STYLE_BIBLE.md: materials, lighting, palette, camera language, depth of field, sound, pacing and what must stay consistent.
STOP 1: summarize the concepts, the storyboard and the style bible in about 15 lines, list each asset with its license, and ask me to choose or correct.

PHASE 2. BUILD THE WORKING MECHANISM
1. Choose the backend that gives the best visual quality on this machine, for example a GPU renderer (Metal, OpenGL, Vulkan or WebGPU) or Blender with Python, and explain why and what it won't do well. Don't choose a lower-quality path only because it's faster.
2. Put the source in ./src, with geometry, motion, camera, materials and lighting, rendering, audio and encoding kept separate so each is easy to change.
3. Build the assembled mechanism first. Reuse the supplied assets where they hold up, and add or rebuild geometry procedurally where close-ups need more detail. Derive all motion from one clock and the real couplings. If it should loop, make every rotation end on a symmetry of its part.
4. Use physically based materials: polished and brushed metal, fine scratches, coloured metals and jewels where they belong, studio reflections and controlled depth of field.
5. Render a low-resolution motion preview and full-resolution stills of key moments, including the first frame and the loop point.
STOP 2: deliver the preview, the stills, a README with the exact commands, a table of the couplings and ratios, the modelled and choreographed lists, unresolved issues and measured render times.

PHASE 3. CHOREOGRAPH THE EXPLODED VIEW
1. Split the mechanism into the groups that should move apart: for example crystal, case, hands, dial, screws, bridges, wheels and base. Separate parts where they were built, not by cutting through them, and add the bores, stems and clearances that become visible once they're apart.
2. Choreograph the disassembly along each part's own axis, staggered so every layer can be read. Unscrew screws with real turns. While gears are disconnected, hold the train at a sensible phase; re-engage it before the close-ups.
3. Move the camera through genuine 3D space: between the separated layers and into the mechanism, with foreground parallax and changing focus targets, never just a zoom on a flat view.
4. Reassemble in sequence and return to the opening composition. If it should loop, match the camera, positions and periodic patterns at the boundary, and leave the duplicate end frame out of the video.
5. Sample every frame, plus the loop endpoint, for part-to-part intersections and camera clearance. Fix real collisions and list the closest remaining clearance.
6. Add sound made with code, synchronised to the motion: for example ticks on each escapement release, clicks for screws and soft air movement during the fly-through.
STOP 3: deliver a new preview, stills of every phase, the clearance report and the timeline, and wait for my notes.

PHASE 4. REVIEW AND IMPROVE (repeat until I approve)
1. Extract a contact sheet and full-resolution frames at regular intervals and at every transition. Step through consecutive frames around each camera move and the loop point. Listen to the sound and measure its loudness and peak.
2. Check the hook, legibility of the parts, mechanical correctness, gear synchronisation, clipping, camera speed, focus, exposure, reflections, flicker, motion blur and loop continuity. Look for anything plastic, cartoonish, static or obviously artificial. Flag each issue with a timecode and its cause.
3. Fix the two or three issues that change the result most, and render before-and-after versions at the same times. Keep previous versions.
4. Verify the same way and report each issue as fixed, improved or unchanged.
STOP 4: deliver the new render, the before-and-after frames and the issue list. Repeat this phase with my notes until I approve the preview.

PHASE 5. RENDER, VERIFY AND DOCUMENT (only after I approve the preview)
1. Render the approved film at full resolution with the same frame schedule: 1080×1920 at 30 fps unless I chose otherwise, H.264, yuv420p, with stereo AAC, colour metadata and faststart.
2. Decode the whole file and check frame count, duration, frame timing, audio loudness and peak, sound sync, aspect ratio and the loop boundary. View frames across the film and every transition. Fix real problems and re-render.
3. Export an editable scene, for example a GLB with the parts, their animation and the camera, and check that it loads.
4. If I give you a file size limit, make a separate smaller version, check its actual size and keep the master.
5. Write a README with the prerequisites, exact build, preview, render and export commands, platform limits and what each source file does, and a CREDITS.md with every asset's source, author, license and modifications. Keep only files you're allowed to share: no reference videos, secrets, local absolute paths or build caches.
STOP 5: deliver the film, any smaller version, the editable scene, a poster and contact sheet from the actual export, the README and credits, known limitations, and render time and total time measured separately.
````
