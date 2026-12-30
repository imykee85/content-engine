# Motion Foundry: seven steps for a title or logo film

Notes from a seven-page guide the owner sent on 2026-12-30: "Motion Foundry, Claude Code / Field Guide" by @4rblaber. The pages carry the Anthropic logo but call themselves an "Independent guide". No licence is stated, so this is a summary in our own words, not a copy of the prompts.

**Use it for:** a short film of a word or logo (the guide's example is 12 seconds, 288 frames at 24 a second). It is instructions only, there is nothing to install. The pictures in it are illustrations, not finished films.

**The idea most worth using:** step 1. Show three different looks as still pictures and let the owner pick one before anything is animated.

| Step | Do | Check before moving on |
| --- | --- | --- |
| 1. Art direction | Say the promise in one line. Make three looks that differ in layout, contrast and movement, not only colour. Lock one: colours, fonts, spacing, light and one main shape. Make stills of the start, the change and the end. | Readable at 120 px wide; the main shape is known by its outline; it survives a tall crop |
| 2. Moving type | Lay out the finished title first, then animate towards it: hidden, reveal, settle, hold. Move words or groups before single letters. Hold about 1.5 seconds so it can be read. | No cut-off or overlapping letters, no jumps, exact wording |
| 3. Patterns from rules | Start with one shape and repeat it with named settings: count, seed, size, offset, frames. Time comes from the frame number, so the same frame always looks the same. | Draw one frame twice and compare; look at the busiest frame for parts running into each other or flickering |
| 4. Camera | Plan three positions: start, middle, settled end. Keep where the camera is apart from what it looks at. One main move at a time: push, orbit, track or reveal. | Nothing clips, the direction never flips by accident, it settles before the cut, no jerks at normal speed |
| 5. Light and materials | One main light first; add fill and edge light only when needed. Starting roughness: matte 0.70, satin 0.35, polished 0.15, then tune by eye. | Test the brightest and the darkest frame; no shimmer; the text still stands out |
| 6. Finishing effects | Keep the clean picture untouched and add colour, glow and haze as separate layers that can be switched off. Put the title on top, after the effects. | Compare the same frame with and without; no blown highlights, no blurred title |
| 7. Export | First export a short piece with the fastest movement and the smallest text. Then the full film, then the other shapes (wide, tall, square), re-framed and never stretched. | Real size, frame count, length, sound and colour of every file; watch each one through |

**Rule that runs through all seven:** say what was really looked at, mark anything that could not be checked, and get a yes on the look before the expensive render.

**What we already have for the same jobs:** `cinetic/`, `studio-kit/` (logo motion and art styles) and the Blender tools.
