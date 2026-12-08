# Remake plan: "the set, the shot, the viewer"

This is a plan only. Nothing has been generated or spent. I'm assuming **Seedance 2.5** (via Higgsfield, so Eclipse credits stay untouched), 16:9, with a 480p draft first and 1080p only after you approve. I built it on the Seedance delivery and production notes, and didn't re-read the full director, guide or optimizer notes for this.

## What changes, and what you must change
You can keep the structure: a chaotic making-of, then the finished shot, then someone casually watching it. Everything protected has to change:
- **Brand:** "Ghostmotion", its logo, the "G1" name and its end card.
- **Claims:** "50% less than Seedance" and "10 minutes in 1 prompt", which are their claims.
- **Copy and look:** their tagline and the exact wording and look of their text cards.
- **Characters:** I'd also swap the samurai and the snowy-forest look for your own subject. I've left that as a placeholder below.

## Units
| Unit | Time | Mode | Attach in this order | Hands over to the next unit |
|---|---|---|---|---|
| **A: the set** | 11 s | Text to video, with sound | none | Ends on a camera lens filling the frame (dark). Hard cut into B. |
| **B: the shot** | 13 s | Reference mode, with sound | image 1 = character 1, image 2 = character 2 | Ends on a close two-shot of crossed swords (or your equivalent). |
| **C: the viewer** | 11 s | Start frame, with sound | start frame = a laptop on a desk showing B's last frame, with the woman at the right edge (made in Image Studio) | Fades to dark for the text cards. |

Then in the edit:
- **Pull-back transition:** Scale B's last frame down into C's laptop screen to get the reveal.
- **Text cards:** Add them over the dimmed image.
- **End card:** Use the Eclipse Motion tab or the timeline editor.
- **Music:** Lay it in Audio Studio, with about 4 seconds of silence under the text cards.

A reference-mode unit takes no start frame, so C must be a start-frame job. That is why B's last frame has to exist first.

## Prompts
Replace the bracketed parts with your own subject.

**Unit A: the set (11 s, 16:9, sound on)**
```
A night film set in heavy rain, one continuous handheld take that never breaks to a clean tripod shot, photoreal, 35mm look. Crew in rain gear and headlamps move through frame; stadium lights, makeup mirrors and a catering truck behind them. 0-1s: a hand holds a clapperboard, "SCENE 112 / TAKE 1", snaps shut. 1-4s: camera swings wide, crew crossing close to the lens, a gimbal on a crane arm, rain towers spraying. 4-7s: two crew carry a glowing white panel toward camera until it fills the frame, steam drifts across. 7-9s: a woman director with a megaphone, a man in a yellow poncho, a camera operator pushing a film camera. 9-11s: the film camera's lens pushes toward the lens and fills the frame to black. Cold blue night, warm bulb light on the makeup mirrors, wet street reflections. Sound: heavy rain, distant crew shouting, clap, no music. Keep identical: rain, lights, truck and headlamps look the same in every moment. Avoid: text overlays, subtitles, logos, extra limbs, floating objects.
```

**Unit B: the shot (13 s, 16:9, sound on)**
Attach: image 1 and image 2 are the two character sheets.
```
Image 1 is the first fighter (dark robe with a crest), image 2 is the second (grey robe with a crest); keep their faces, topknots, clothes and crests identical in every shot. Setting: snowy pine forest at low sun, golden backlight through trees, powder snow. 0-3s: fast low forward tracking through the trees with motion blur, ending in a wide of the two fighters facing off. 3-9s: duel coverage, camera circling, snow spray, blades clash, one shot per two seconds. 9-13s: close two-shot, swords crossed between them, breath steaming, snowflakes falling, camera slowly pushing in. Sound: wind, snow crunch, steel, no music. Avoid: third characters, swapped faces, extra swords, text.
```

**Unit C: the viewer (11 s, start frame, sound on)**
Start frame: the laptop-and-desk still.
```
Start from the supplied frame: a woman in a cream knit sweater sits in a cosy attic room at night, snowy window behind, brass desk lamp, a mug, a laptop showing the duel scene. 0-4s: she leans in, eyes on the screen, then smiles. 4-8s: she reaches for the mug. 8-11s: she drinks, relaxed. Camera slowly drifts in, shallow focus, warm lamp light. Sound: soft room tone, muffled laptop sound, no music. Keep identical: laptop screen content, room and sweater. Avoid: changed screen picture, text, extra people.
```

## How to run it safely
1. Make the character sheets and the laptop start frame in Image Studio or Higgsfield first, and approve them.
2. Generate each unit at 480p and review it frame by frame against the shot list above.
3. **Retry rule:** Change one thing per retry, with at most 2 or 3 re-rolls per unit. If unit A struggles with eight beats in 11 s, split it into A1 (0–5 s) and A2 (5–11 s) and join them in the edit.
4. Upgrade to 1080p only after the drafts pass.

Before anything runs I'll quote the exact credit cost with `estimate_video_cost` for your chosen settings and wait for a yes.

Do you want to keep the samurai/snow subject, or swap in your own (and your own tagline) before I tighten the prompts?

