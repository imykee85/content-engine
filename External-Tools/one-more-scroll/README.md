# Why your brain wants one more scroll

A 29-second vertical loop with an original synthesized stereo soundtrack. Rendering writes two files to `output/`, each with 870 pictures at 30 fps, H.264 High in BT.709 with 48 kHz AAC. Both versions have the same scene timing and soundtrack. `final_social.mp4` adds short captions and tracked labels. `final_clean.mp4` has no text overlays. The rendered films aren't included in this archive.

## Reproduce locally

Run these commands from this directory on macOS with a Metal GPU, Apple Command Line Tools, FFmpeg with libx264, ffprobe, and Avenir Next in /System/Library/Fonts. The film was rendered on an Apple silicon Mac with Python 3.12 and the package versions in requirements.txt.

The BodyParts3D files are too large to include. Download them into `assets/` first. `render.sh` checks every input against `assets/checksums.sha256`:

```bash
curl -L -o assets/bp.zip https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST/isa_BP3D_4.0_obj_99.zip
curl -L -o assets/parts.txt https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST/isa_element_parts.txt
pip install -r requirements.txt
```

Then render:

```bash
bash render.sh preview
bash render.sh finish
```

The first command checks input hashes, compiles, builds the geometry and soundtrack, then writes work/preview.mp4 and work/caption-test.mp4 at 270 × 480. The second uses the existing geometry to make the full render, both deliverables and stills, then checks both files. For a single clean rebuild, `bash render.sh all` runs the full production without the preview. These commands replace outputs in this directory. Set PYTHON to the path of another interpreter if needed. Run in a local Terminal with GPU access. Apart from the BodyParts3D download, no web services or earlier project files are needed.

- `bash render.sh prepare` rebuilds just the inputs and executable. `bash render.sh titles` reuses work/master.mp4, its .tsv camera data and work/sound.wav. `bash render.sh check` regenerates the stills and validates the movies.
- The previous heart renderer supplied the Metal framework, mesh utilities and encoding workflow. The camera, face, hand, phone clips, brain, routes, synapse, edit, captions and sound were built for this film. The scene data combines licensed atlas geometry, a modified licensed scan and procedural meshes. See [credits](docs/assets.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) before sharing.
- The camera choreography, 12 swipes and edit live in src/direction.h. Atlas processing lives in atlas.py, base.py and brain.py. `portrait.py` and micro.py build other meshes. The Metal shaders draw the screen clips, deform the meshes and shade the tissue. `render.mm` projects the label anchors and samples motion and subpixels six times per frame, twelve for the close-up swipes. Surface diffusion, ambient occlusion, depth haze, shadow filtering and lens blur are approximations.
- src/movie.py renders the full sequence once. src/titles.py composites captions in frame space with tracked anatomical anchors and muxes both cuts. src/sound.py uses deterministic music and sound effects with circular timing. The optional src/retouch.py records the one-time replacement of four phone inserts for this delivery. A fresh build includes the corrected geometry and does not need that patch step. Floating point rendering and H.264 encoder state may differ slightly between builds.
- The project can be reconstructed from src/, assets/, render.sh and requirements.txt. Rendering creates a work directory for generated data and scratch files. [Prompt](docs/prompts.md) · [Evidence](docs/science.md) · [Review](docs/qa.md) · [Time](docs/timing.md)
