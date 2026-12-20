# Quick start

1. **Pick one mechanism and what should happen to it.** A watch movement, a gearbox, a lock, a camera shutter. Decide what comes apart, where the camera goes inside and what the viewer should understand by the end. Decide the length (10–15 seconds works well) and the shape (vertical 9:16 for phones).
2. **Collect models you're allowed to use.** Put them in `assets/` with a note of where each came from and its license. Models with a clear license, such as CC BY or CC0, are safest; credit them as their license asks. If a model has no license, don't use it. The agent can build or refine parts with code where a model is too coarse for close-ups.
3. **Add an engineering source if you have one.** A simulator, CAD files, drawings or a technical article help the agent get ratios and timing right.
4. **Add references, if you want them.** Put 3–5 clips you're allowed to study in `references/`. They're for studying composition, camera, motion and loops, never for reuse.
5. **Open your coding agent in the project folder.** The first step checks your models, references, GPU, operating system and FFmpeg before anything is built.
6. **Approve in order.** The concept, then the working mechanism, then the exploded-view preview, then the full render. Make the mechanism work assembled before taking it apart.
7. **Check the real video.** At the end you get a master, an editable scene, a poster, a contact sheet, the source and the credits. The agent decodes and inspects the actual file, and reports render time separately from total time.

## Rebuild the demo film

On a Mac with a Metal GPU, Xcode command-line tools, Node.js, Python 3 and FFmpeg, follow `examples/inside-the-watch/source/README.md`. Run `bash v2/build.sh` and `bash v2/render.sh preview` first for a quick motion test, then `bash v2/render.sh final`. Everything the build reads is included; no downloads or reference clips are needed.

## On Windows or Linux

The demo's renderer uses Apple's Metal, so it won't run as it is. The prompts still work: your agent builds an original pipeline with a backend your computer has, such as Blender with Python, OpenGL, Vulkan or WebGPU. Check a short preview before the full render. Quality and speed depend on your hardware.
