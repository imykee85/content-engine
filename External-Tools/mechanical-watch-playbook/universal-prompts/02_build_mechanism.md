# 02 · Build the working mechanism

Builds the assembled mechanism with real gear ratios and timing as a preview.

Use this after prompt 01. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
Build the approved mechanism, fully assembled and working, as a preview made entirely with code.

1. Choose the backend that gives the best visual quality on this machine, for example a GPU renderer (Metal, OpenGL, Vulkan or WebGPU) or Blender with Python. Explain why and what it won't do well. Don't choose a lower-quality path only because it's faster. Ask before installing anything large or system-wide.

2. Put the source in ./src. Keep geometry, motion, camera, materials and lighting, rendering, audio and encoding separate. Give every frame an explicit time, so every render can be repeated exactly.

3. Reuse the supplied assets where they hold up, and add or rebuild geometry procedurally where close-ups need more detail. Don't modify the original asset files.

4. Drive every moving part from one clock and real couplings: tooth counts, ratios, pitch spacing, matching tooth profiles, escapements, cams or linkages. Meshing gears turn in opposite directions. Never spin a disconnected decorative part. If the film should loop, make every rotation end on a symmetry of its part.

5. Use physically based materials: polished and brushed metal, fine scratches, coloured metals and jewels where they belong, studio reflections and controlled depth of field. Avoid plastic-looking surfaces and overly dark scenes.

6. Don't use AI video generation, paid video-generation APIs, stock footage or anything copied from the references.

7. Render a low-resolution motion preview and full-resolution stills of key moments, including the first frame and the loop point. View them yourself before reporting.

Deliver the output paths, the exact run commands, a table of the couplings and ratios, the lists of what is modelled and what is choreographed, measured render times and an honest list of unresolved issues. Then stop for my review.
````
