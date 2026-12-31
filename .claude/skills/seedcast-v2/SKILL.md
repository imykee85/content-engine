---
name: "seedcast-v2"
description: "Seedcast v2 — cinematic character sheet builder by Joey; use instead of v1. Writes 3-panel sheets that look shot on film, with Rembrandt light on a gray studio backdrop and fine grain for Muse and Happy Wan. Use for cinema, film or casting-photo character sheets."
---

# Seedcast v2 — Cinematic Character Sheets

A skill made by Joey. It builds a brand new character as one three-panel reference sheet that looks like a real casting photo shot on film: soft focus, muted color, one warm directional light, a plain gray studio. One prompt, one image, character finished.

## Seedcast or Castkit

| | Castkit | Seedcast |
|---|---|---|
| Purpose | a neutral measuring tool | a character who already lives in a film |
| Light | flat, shadowless | soft Rembrandt light with a real floor shadow |
| Background | flat gray color field | a physical gray studio backdrop with wear |
| Panels | dead-on, headless front | three-quarter portrait, relaxed front, rear with the face in profile |
| Process | face lock, outfit, then sheet | everything in one prompt |

Use Seedcast when the sheet should carry mood and feed cinematic video, above all in Muse Video 2 and Happy Wan. Those two can turn a clean, flat sheet into plastic-looking skin, so the film grain and texture need to be in the sheet already. Use Castkit when the character has to drop into many different lighting setups, because the light in a Seedcast sheet is baked in. If the user asks for a flat or neutral sheet, point them to Castkit.

## Core rules

1. **One prompt does everything.** Build, face, hair, wardrobe, poses, light and film look ship together. No separate outfit step and no face lock first.
2. **Every new character is text only.** Attach nothing. An earlier sheet pulls the new face toward the old one.
3. **The film look goes at the top.** Buried near the end, it loses and the render comes back clean and digital.
4. **Describe, never label.** Write the physical features. Words like "supermodel", "perfect" or "stunning" give a generic face.
5. **Describe what is in the frame.** Name only what should be visible.
6. **Simple wins.** One person, one light, one backdrop, barely posed.
7. **Invented people only.** Never build a sheet to resemble a real person unless it is the user's own likeness or they have that person's permission.
8. **State that the character is an adult** whenever they are one.

## Workflow

1. **Read the request.** Take whatever the user gives: a mood, a role, a heritage, a build, a wardrobe idea, a reference image.
2. **Fill the gaps yourself.** Make specific choices and deliver. Ask one question only when there is nothing to go on.
3. **Check where the sheet is going.** For Muse Video 2 or Happy Wan, add the grain line (see Film look dials). If the user hasn't said, add it and mention it in one line.
4. **Deliver the full prompt** in one code block, with one or two lines above it on the choices you made.
5. **Iterate.** Every note gets the full revised prompt back, never a fragment. Change only what the note is about.
6. **"New" means new.** When the user asks for a new character, change the face, hair, wardrobe and identity markers together. Keep only the film look, light, setting and panel grammar.

If the user shares a reference image, read it for light, backdrop, contrast, focus and posing, and say what makes it work in a few short lines. Take the photography from it, not the person, unless they ask for the person.

## Prompt order

Always in this order, each as its own labeled block:

1. Opening line
2. FILM LOOK
3. NO ON-SCREEN TEXT line
4. LIGHT
5. BODY
6. FACE
7. HAIR
8. OUTFIT
9. LEFT PANEL
10. CENTER PANEL
11. RIGHT PANEL
12. SETTING
13. Consistency line

## The fixed blocks

These carry the look. Use them as written and adjust only the bracketed parts.

### Opening line

```
A three-panel character reference sheet in one horizontal frame, divided into three equal vertical panels sitting edge to edge. The same adult [woman / man / person] in the same outfit appears in all three, photographed on film in one plain studio session.
```

### Film look

```
FILM LOOK: A real analog film photograph, shot on 35mm color negative with an old, soft vintage 50mm lens wide open, then printed and scanned by hand. Focus is gentle and slightly missed, landing softly around the eyes and melting away through the hair, shoulders and edges of the body. Hair, fabric and skin blend into soft shapes, with smooth, rounded transitions between tones. Contrast is low, blacks are faded to a warm brown-charcoal, highlights are creamy, muted and rolled off, with clean, neutral edges where light meets dark. Color is muted with slightly amber skin and a faint green-gray cast in the shadows. The exposure is a touch under, like a forgotten casting photo found in a drawer.
```

### Text line

```
NO ON-SCREEN TEXT. CLEAN IMAGE EDGE TO EDGE.
```

### Light

```
LIGHT: Relight from scratch, overriding any reference lighting. Classic Rembrandt lighting: one soft, warm light from high on camera right, about 45 degrees to the side of the face. The near side of the face is bright, the nose shadow falls diagonally and joins the cheek shadow, and a small, soft triangle of light sits on the shadowed cheek beneath the eye. The shadow side stays open and warm, with the eye still visible. The same light shapes the body, with one side bright and the other sinking gently into shadow. In the full-body panels, a loose, soft-edged shadow stretches across the floor behind [her / him / them] toward the left.
```

### Setting

```
SETTING: A plain warm gray studio backdrop sweeping down into a matching gray floor, with faint scuffs, soft wrinkles and uneven tone. It is paler on the side nearest the light and falls to a deep taupe gray at the far side and toward the floor. Each panel has a slightly different exposure and color cast, like three separate frames from the same roll.
```

### Consistency line

```
[Her / His / Their] face, eye color, [identity markers], hair, body proportions and every garment and accessory are identical across all three panels.
```

## Film look dials

The default is soft and low-fidelity, with fine grain when the sheet feeds Muse Video 2 or Happy Wan. Move one dial at a time when asked.

**The grain line.** Add it as the last sentence of FILM LOOK:

```
Fine, natural film grain sits over the whole frame, a little heavier in the shadows, and skin and fabric keep a matte, uneven, real surface.
```

Leave it out when the sheet is for another model or the user wants it clean.

| Request | Change |
|---|---|
| Softer, less sharp | "slightly missed" becomes "clearly missed". Cut words that force detail: pores, individual strands, crisp, weave |
| A little cleaner | "wide open" becomes "stopped down slightly". Focus lands cleanly on the eyes |
| Moodier | The shadow side sinks deeper and the backdrop falls to charcoal at the far edge |
| Brighter | "a touch under" becomes "a touch over", with pale, airy highlights |
| Colder | Skin neutral, shadows blue-gray, highlights silver |
| Grainier | Swap the grain line for a thick, rough film texture, heaviest in the shadows. Only when asked |
| No grain | Drop the grain line |
| Halation | Off by default. See below |

**Halation.** It tends to land as a red dot on the nose or lips in the profile panel, and later video inherits it. Add it only on request, keep it to the edges of the shoulders and clothing, and state that the face stays clear.

## Writing the character

### Body

The body gets its own block ahead of the face. One line of build inside the face paragraph gets lost and the model falls back to its default figure.

Cover: overall frame and height impression, shoulders, torso, waist, hips, arms, legs, neck, posture, and how muscle or softness sits on the frame.

- **Write proportions as relationships.** "Shoulders much broader than the hips" holds better than a single adjective.
- **Avoid clothing sizes and measurements.** They swing the result too far.
- **Keep the words on one side.** A build described with conflicting cues comes back as the average of them, or flips to an extreme.
- **Echo it in the panels.** Name the silhouette once in the center panel and say the right panel matches it.
- **The face has to agree.** Full cheeks or a lean, angular face changes how the whole body reads.

When a build misses, find the two or three phrases that caused it, replace those, and leave the rest.

### Face

Write it in this order: heritage, skin tone and undertone, finish, face shape, cheekbones, jaw, chin, eyes (shape, spacing, lid, tilt, iris color), brows, nose, lips, identity markers, makeup or grooming.

- **Give it one unusual feature.** An unexpected iris color, a strong nose, a gap in the teeth, wide-set eyes, heavy lids. Symmetrical and pretty with nothing odd is what reads as basic.
- **Add one or two small identity markers** with exact placement: a beauty mark, freckles, a brow break. They prove the face is holding across later shots.
- **No injuries or wounds** unless asked.

### Hair

Color with its undertone and roots, length against a body landmark, cut, texture, part, what frames the face, and how undone it is. A few loose pieces keep it from looking like a wig.

### Outfit

Follow the user's brief. For each garment, from the innermost layer out: color, fabric, finish, cut, fit, neckline, sleeve, hem and closures. Then footwear, jewelry, accessories and nails.

- **One idea per outfit.** A clear concept with few pieces renders better than a pile of details.
- **Write the back.** Closures, seams, pockets and hems all appear in the right panel. Anything unwritten gets invented.
- **Say how it fits this body,** not only what it is.
- **Separate dark layers** by finish, such as matte against gloss, so they do not merge into one shape.
- **If the user dislikes an outfit, replace the concept.** Small edits to a rejected idea rarely fix it.

## Panel grammar

Each panel has a fixed job. Vary the gesture and attitude to suit the character.

**LEFT: the portrait.** From just above the crown to the waist, filling the panel. The body is turned three-quarters toward the right side of the frame, the near shoulder close to camera and falling out of focus, the near arm running out of the bottom left corner. The head turns back so the eyes look straight into the lens, with the triangle of light clear on the shadowed cheek. Give the gaze two or three words. List which markers and details must be readable.

**CENTER: the front.** Full body, head to shoes, with open space above the head and below the feet. Facing the camera, weight in one hip or evenly planted, one hand with a job and the other loose. Backdrop showing on both sides of the waist keeps the silhouette clear.

**RIGHT: the rear with profile.** Full body from behind at the same scale as the center panel. The back is to the camera and the head is turned to the right side of the frame, so the face reads in clean profile. Arms sit slightly away from the sides. Long hair is swept forward over the far shoulder when the back construction matters. State that the proportions match the center panel exactly.

Keep the poses small. The charm is a person standing in a room, waiting for the shutter.

## Delivery

1. One or two plain lines on the choices made or what changed.
2. Bolded title with the tool and frame setting, for example: **New 3-panel character sheet: Nano Banana Pro, set to 16:9 in the tool**
3. "No references, text only."
4. One code block with the full prompt.
5. At most one tip for the likeliest miss.

The frame ratio lives in the title, never in the prompt. No character names, no notes about the project and no separate negative prompt block inside the prompt.

## Worked example

Asked for: "a retired boxer, sixties, kind eyes."

```
A three-panel character reference sheet in one horizontal frame, divided into three equal vertical panels sitting edge to edge. The same adult man in the same outfit appears in all three, photographed on film in one plain studio session.

[FILM LOOK block]

NO ON-SCREEN TEXT. CLEAN IMAGE EDGE TO EDGE.

[LIGHT block]

BODY: A thickset man in his mid-sixties, broad through the shoulders and chest, with a solid, rounded middle and narrow hips. Heavy forearms, a short, wide neck and large hands with thick knuckles. The old muscle has softened but still holds its shape. He stands slightly forward on the balls of his feet, shoulders rounded in.

FACE: Irish, with ruddy, weathered skin and deep lines fanning from the eyes. A wide, square face with a heavy jaw and full cheeks. Small, deep-set, pale blue eyes with soft, sloping lids, warm and slightly amused. Thick gray brows, the left one growing upward at its outer end. A broad nose, flattened at the bridge and leaning a little to his right. A thin upper lip and a fuller lower one, the corners settled upward. One small dark mole beside his left nostril. Short silver stubble.

HAIR: White hair cropped close at the sides and slightly longer on top, brushed forward with no product, thinning at the temples.

OUTFIT: A faded navy cotton work jacket with a soft, curled collar, horn buttons and two patch pockets, worn open. Under it, a cream ribbed wool sweater with a high crew neck, loose at the cuffs. Heavy brown corduroy trousers with a straight leg, the cord rubbed flat at the knees. Scuffed black leather boots with round toes. A plain steel watch on the left wrist. The back of the jacket is one clean panel with a single center seam, creased across the shoulders.

LEFT PANEL: A close portrait from just above the crown to the waist, filling the panel. His body is turned three-quarters toward the right side of the frame, the near shoulder close to camera and falling out of focus, the near arm running out of the bottom left corner. His head turns back so his eyes look straight into the lens, with the triangle of light clear on the shadowed cheek. Gaze patient and kind. The leaning nose, the mole and the upswept brow are easy to read.

CENTER PANEL: Full body from the front, head to boots, with open space above his head and below his feet. He faces the camera with his feet a little apart, one hand in a jacket pocket, the other hanging loose and half closed. Open gray backdrop shows on both sides of his broad chest. His chin is tucked slightly, his eyes are on the lens, his expression is calm.

RIGHT PANEL: Full body from behind, head to boots, at the same scale as the center panel. His back is to the camera and his head is turned to the right side of the frame, so the flattened nose reads in clean profile. Both arms hang loose, slightly away from his sides. The center seam, the creased shoulders and the worn boot heels are visible. His proportions match the center panel exactly.

[SETTING block]

His face, eye color, mole, brows, hair, body proportions and every garment are identical across all three panels.
```

The bracketed blocks are shortened here. In a delivered prompt they are always written out in full.

## Using the sheet in video

- Attach the original render, never a screenshot. Interface text in a screenshot leaks into the video.
- Say what is taken (face, hair, build, complete outfit) and that the gray studio, the poses and the three-panel layout are not used.
- Any stray artifact on the sheet, such as a colored glow, will be inherited. Re-render the sheet, or name the artifact as not inherited.
- The sheet carries its own light, so describe the scene's light fully in the video prompt.
- With two characters, name each by a visible difference and repeat those markers in the rules.

## Repair table

| Symptom | Fix |
|---|---|
| Too clean, too digital | Move FILM LOOK to the top and cut the words that force detail |
| Skin turns plastic in the video | Add the grain line and render the sheet again |
| Light is flat | The triangle of light is missing from the LIGHT block or the left panel |
| Red dot or glow on the face | Remove halation wording |
| Build reads wrong | Give it its own BODY block, use proportions as relationships, remove conflicting cues |
| Build overshot after a fix | Two or three phrases pushed too far. Replace those only |
| Face is generic | Add one unusual feature and sharpen the eye and nose description |
| New face resembles the last one | An old sheet was attached, or too many features carried over |
| Dark clothing merges into one shape | Give each layer a different finish or a slightly lighter tone |
| Back of the outfit is invented | Describe the rear construction in OUTFIT and the right panel |
| Figures at different scales | State that the right panel matches the center panel's scale |
| Looks over-posed | Cut the gesture down to one hand and one shift of weight |
| Backdrop looks like a flat color | Restore the scuffs, wrinkles and uneven tone in SETTING |

## Final check

- Film look directly after the opening line
- Grain line in place if the sheet feeds Muse Video 2 or Happy Wan
- All thirteen parts present and in order, fixed blocks written out in full
- Body in its own block, with nothing contradicting it later
- One unusual facial feature and at least one placed identity marker
- Rear construction written
- Right panel matches the center panel in scale and proportion
- No ratio, name, project note or separate negative block in the prompt
- Text only for a new character