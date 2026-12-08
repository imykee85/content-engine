# 01 — Prompt structure

## The method: Atlas DOP, then a model-ready prompt
The owner's standing instruction is to use **Atlas DOP** (director of photography, command `/dop`) and the structure from the earlier videos. Full spec: `Research/Atlas-DOP-spec_copy.md` (a copy of `docs/prompt-engines/knowledge/scene-director.md`).

Step 1 — **Master breakdown** (what I show the owner first):
```
SCENE: <title>   DURATION: <s>   ASPECT: 9:16   MODEL TARGET: Seedance 2.5 (480p draft, audio off)
STYLE / GRADE: <colour, contrast, grain, lens look>
REFERENCE MAP: Image 1 — <what it is; characters; costume; set; light; what must stay identical>
SHOT n (t0–t1 s): Camera / Light / Action beats / Character body and face / Environment & air /
                  Physics notes / Sound / Keep identical / Avoid
GLOBAL: <realism rules, continuity, finish: no subtitles, no text, no watermark>
```
Step 2 — **Model-ready prompt** in these blocks, in this order (final form used from the Tesla scene on; see the studio scene files for the most polished examples):
1. First-frame line: "Use image 1 as the EXACT first frame, then convert it at once into photorealistic live-action footage. Create a N-second continuous cinematic camera journey through the scene in three dimensions. Treat the scene as a physically dimensional world."
2. **PHOTOREALISM (HIGHEST PRIORITY)** — real footage on a real cinema camera, not a painting; no brushstrokes, no canvas texture; real skin, fabric, glass, metal; photographic light; keep the composition, colours, layout and light direction of image 1.
3. **STRICT RULE FOR THE WORLD (NEVER BROKEN)** — the world is only what image 1 shows; never invent a person, object or room; list any allowed exception (for example the back of a person during an orbit) and what it may show.
4. **THE WORLD** — Character 1, Character 2… by costume and position, left and right as seen by the viewer; props; set.
5. **NOTHING IN THE SCENE MOVES** — every person and object frozen exactly as in image 1 like a held instant (no blink, breath, speech, gesture, no playing an instrument); only the camera moves.
6. **ONE UNBROKEN CAMERA TAKE** — no whip, cut, dissolve or motion blur; one even pace; each leg hands its speed to the next; the camera never passes through a person or object.
7. **CAMERA (35 mm class lens, steady cinema-camera movement with weight; no handheld shake)** — timed legs in seconds, one line each, exactly the owner's path.
8. **ANATOMY** — five fingers, two arms, no extra limbs, no fused or duplicated faces, two eyes with no warping.
9. **FINAL RULES** — the key rules repeated, plus no subtitles, no on-screen text, no watermark. A SOUND block only when audio is on.

## Older structure (hall, masks, coast, emperor, architect, cellist run 1)
The same ideas written as: opening section; ONE UNBROKEN CAMERA TAKE with at most one whip; IMAGE 1 / IMAGE 2 descriptions; CHARACTER IMMOBILITY; CAMERA LANGUAGE with a timed route; lighting; REALISM; ANATOMY; SOUND; FINAL RULES. The hall draft 2 prompt (about 13,000 characters) came from the owner's "maxfusion prompter" as the model of how detailed a master prompt should be. The two kits the owner supplied (Adam and Pande) gave these principles: frozen figures; connect details through open space; state which side the camera arrives from; vary the distance; ambient sound follows distance; plan a return or hand-off.

## Rules for writing the camera legs
- Copy the owner's path in order and in their words; do not add a leg, drop a leg, or reorder.
- Written left and right are the viewer's unless the owner says "his left / the character's left" (the lecturer scene: "left" meant his left, which is the chair side).
- If the path starts outside the painting (behind the crowd), the painting becomes a reference, not the first frame, and the opening view is invented by the model on purpose (the owner accepts this).
- If the opening should "drift in", frame 1 is the whole painting uncropped and the first leg is a slow dolly-in; never start already on the subject.
- Hand-off at the end is whatever the owner names (eye, liquid, horizon, staircase, out of frame).
