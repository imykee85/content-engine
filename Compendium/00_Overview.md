# 00 — Overview: the "To Be Great" painting series

## What it is
A series of vertical (9:16) videos, each one a single unbroken camera move through a classical painting that stays frozen like a held instant. Only the camera moves. Each clip ends on a hand-off (pushing into an eye, into a reflection, into a liquid, or out of frame) so the clips can be cut together to a voiceover. The owner supplies each painting and, usually, a camera path drawn on it in red.

## The script it follows
The owner chose the original script, taken from a creator talk of about 14 to 15 minutes. The transcript file is no longer on disk. What the session record preserves:
- The clip before the hall ended on the line "Greatness is not achieved."; the next beat is "It is uncovered. You are not building something new. You are excavating something old" (about 1:12 to 1:22), followed by the Michelangelo line about the sculpture already existing inside the marble.
- The sculptor scene is a separate video that was parked ("we have passed there"): it needs a glow frame and an overhead painter picture added to Assets first.
- Another beat from the talk: "You are not trying to be great at everything. You are trying to be great at something."

## Order of the clips made
Numbers match the files in `Scenes/`.
1. **Hall** — painter at the easel whips into the assembly hall, explores, spirals up, ends pushing into the orator's left eye. Two runs recorded (draft 3, draft 4).
2. **Mirror man** — out of an eye pupil to a man kneeling over his reflection on a black mirror floor.
3. **Masks** — from the hand on the mirror floor, dolly into the darkness, then out to reveal the painting of the hooded figures with pale masks; four drafts. Draft 3 used a red-marked copy of the painting as a camera-path-only third picture.
4. **Coast** — the man on the brown rock above the sea; ends by rising into the sky.
5. **Emperor** — the emperor on the balcony (the fame / power part).
6. **Architect** — the architect in his workshop; table, drawings, into his eye.
7 to 11 are further paintings the owner wanted explored the same way:
7. **Cellist** (two runs), 8. **Rider on the rearing horse** (two runs, plus a 4K upscale), 9. **Woman in the laboratory** (ends inside the blue liquid), 10. **Lecturer with the glowing bulb** (two runs, 12 s), 11. **Studio with the two men and the starry painting** (three runs).
12. **Title card** — "TO BE GREAT" placed behind the man's head and candle flame (see `06_Title-Text-Behind.md`).

A path was also given for a painting of a Roman commander and soldiers (low over dusty steps and petals, up the red cloak and armour, along the soldiers), but no generation was recorded for it in this session.

## Standard settings
- Model Seedance 2.5, mode `omni_reference`, aspect 9:16, draft on at 480p.
- Length 16 s as the default; 20 s early on; 12 s for the lecturer; the owner sets it each time.
- Draft costs noted in the session: 16 s at 480p about 48 credits, 720p 112, 1080p 256. For the later runs the cost was not read (that was a mistake; see the rules file).
- Audio on for the early clips; audio off from the lab video on (the owner said "No sound").
- From the rider's second run on, the prompt says to convert the painting at once into photorealistic live-action footage.

## Process every time
1. The owner sends a painting (and a drawn path).
2. I write the shot plan in Atlas DOP form and the model-ready prompt, show it, and wait. Nothing is generated without the owner's explicit "run".
3. Start frame: the clean painting uploaded through `media_upload`, a PUT with `If-None-Match: *`, then `media_confirm`. Marked-up pictures are never used as start frames (the red line would appear in the video); the line is removed first or the owner supplies a clean copy.
4. Generate the draft, wait, download, check ten frames, report honestly what matches the path and what does not.
5. Fix only what the owner names; run again only after an explicit yes.
