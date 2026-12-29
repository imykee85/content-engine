# Character tools

Installed and tested on 2026-12-29. Run `bash install.sh` to bring them back in a new session (needs Node 22 and Git; Blender Skills also needs Blender 5.2 or newer).

| Tool | What we use it for | Licence |
| --- | --- | --- |
| [Blender Skills](https://github.com/EL4CTEO/blender-skills) | 28 guides and 45 checking tools for Blender: skeletons, skin weights, clothes, framing, rendering | MIT |
| [Handcraft](https://github.com/kevintngo/handcraft) | 64 hand motions (grips, carrying, catching). `blender/Interactions.blend` opens in Blender 5.2. No bottle grip | MIT |
| [Neko Animator](https://github.com/neko-legends/neko-animator) | Poses from a picture, recorded movement fitted to our own character, pinned hands and feet, checks for sliding feet and jumps. Includes a free ninja | MIT |

Good to know:

- Neko Animator has no limits on how far a joint can bend, so check wrists separately.
- In a cloud session that runs as root, start it with `node_modules/electron/dist/electron --no-sandbox --ozone-platform=headless . --call status`. Only open your own files that way.
- Blender Skills' clothing check expects a closed garment. An open cuff or collar gives false alarms.
- Movement imported from elsewhere keeps its own licence.
