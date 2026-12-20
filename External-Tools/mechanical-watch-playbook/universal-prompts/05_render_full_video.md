# 05 · Render, verify and document

Renders and verifies the film, exports the editable scene and writes the README and credits.

Use this after prompt 04. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
Render, verify and document the approved film.

1. Render at full resolution with the approved frame schedule: [SIZE, for example 1080×1920] at 30 fps, H.264, yuv420p, with stereo AAC. Add colour metadata and faststart.

2. Decode the whole file with ffmpeg and check frame count, duration, frame timing, audio loudness and peak, sound sync, aspect ratio, the loop boundary and file integrity. View frames across the film and every transition. Fix real problems and re-render.

3. Export an editable scene, for example a GLB with the parts, their animation and the camera, and check that it loads and that its animation matches the film.

4. Make a poster and a contact sheet from the actual export, not from separate renders.

5. If I give you a file size limit, make a separate smaller version and check its actual size: [SIZE LIMIT, or "none"]. Keep the high-quality master.

6. Write a README with the prerequisites, the exact build, preview, render and export commands, platform limits and what each source file does. Write a CREDITS.md with every asset's source, author, license and modifications. Keep only files you're allowed to share: no reference videos, secrets, local absolute paths or build caches.

Deliver the film, any smaller version, the editable scene, the poster and contact sheet, the README and credits, the lists of what is modelled and what is choreographed, and known limitations. Report the measured render time and the total production time separately, and list any paid API or asset costs.
````
