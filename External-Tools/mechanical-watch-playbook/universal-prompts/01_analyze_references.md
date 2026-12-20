# 01 · Assets, references and direction

Checks your models, licenses and references, then proposes concepts, a storyboard and a style bible.

Use this first. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
Plan an original 3D animation of a working mechanism, made entirely with code: an exploded view, a camera flight inside and reassembly. Don't build anything yet.

Mechanism: [MECHANISM, for example "a mechanical wristwatch"]
3D assets: [ASSET FOLDER, for example ./assets, or "none"]
Engineering source: [SOURCE, for example a simulator, CAD files or drawings, or "none"]
Style references: [REFERENCE FOLDER, for example ./references, or "none"]
Length and size: [DURATION, for example 10–15 seconds] and [SIZE, for example 1080×1920]

1. ASSETS
Check that every file exists and opens. For each model, list its meshes, hierarchy, materials, scale, units and the pivots of the parts that should move, and note what is too coarse for close-ups. Record each asset's source, author and license. If an asset has no clear license, don't plan to use it, and tell me.

2. MECHANICS
If I gave an engineering source, study how it drives the mechanism: for example the beat of an escapement, the ratios of a gear train or the sequence of a lock. Note which motions can be derived exactly and which will be choreographed.

3. REFERENCES
If I gave references, check which tools can read video (for example ffprobe and ffmpeg). For each clip, record duration, size, frame rate and audio, sample frames across it and make a contact sheet, for analysis only. Note the first-second hook, composition, camera position and movement, lighting and materials, motion speed and how the loop closes. Don't modify the clips, and don't plan to copy any shots, footage, sound or distinctive artwork.

4. THIS MACHINE
Check the operating system, GPU, available renderers and libraries, ffmpeg and free disk space.

5. DIRECTION
Propose two original concepts and recommend one. For it, outline a storyboard with a timeline: a strong first second, the disassembly, a flight between the layers, an extreme macro of the moving parts and the reassembly, with something new every one or two seconds. Add the render architecture for this machine, the risks and the checks you'll use. Write a short style bible in ./analysis/STYLE_BIBLE.md: materials, lighting, palette, camera language, depth of field, sound, pacing and what must stay consistent.

Then stop and wait for my approval before implementing anything.
````
