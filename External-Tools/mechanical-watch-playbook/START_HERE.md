# Start here

**Mechanical Watch — Exploded View** helps you make an original 3D animation of a working mechanism with AI and code: it comes apart in mid-air, the camera flies inside while the parts keep moving, and everything reassembles. Your coding agent studies your 3D models and references, keeps the motion mechanically coherent, renders every frame with code and checks with you at each step. No AI video generator is involved.

## You need

- A coding agent that can run commands on your computer, such as Codex or Claude Code
- A mechanism for your film, such as a watch, a gearbox or a lock
- 3D models you're allowed to use, ideally GLB, with their source and license. The agent can also build parts with code.
- Optionally, an engineering source such as a simulator, CAD files or drawings, and 3–5 short videos in the style you want (videos you have permission to study)

## Set up

1. Make a new, empty project folder. Put your models in an `assets` folder and any style references in a `references` folder inside it.
2. Open your coding agent in the project folder.

## Then pick one of three ways

| Way | How |
| --- | --- |
| **Master prompt** (quickest) | Open `MASTER_PROMPT.md`, copy the prompt, fill in the blanks and send it. It stops at each checkpoint for your approval. |
| **Five-step workflow** (most control) | Use the prompts in `universal-prompts/` in order, 01 to 05. Each one stops and waits for you. |
| **Installable skill** | Install `skills/mechanical-animation-builder/` (see `README.md`), then ask your agent for a mechanical animation. |

All three follow the same steps and stop at the same checkpoints. `QUICK_START.md` has a few more tips. The workflow runs on any computer your agent can render on.

## Also in this folder

| Folder | What it is |
| --- | --- |
| `format-guides/` | Creative and technical notes for exploded-view mechanism films. |
| `examples/inside-the-watch/` | The two production prompts and the complete source and assets of the demo film. Its renderer needs a Mac with a Metal GPU. |
