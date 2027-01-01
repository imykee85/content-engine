---
name: guide-video-shot
description: The owner's format for EVERY guide video job (turning a 3D, blockout, guide or reference video into real video, Seedance 2.5 on Higgsfield), whatever the subject. Improve it as the work gets more complex.
---

# Guide video shot (the owner's format, proven on the race ad hairpin)

Use this for every guide video job. The wording below is the race car case: for other subjects, swap "car" for the people or objects in the shot, keep the headings and their order, and rewrite the sound and the negative lines that only fit cars. One video per shot. Show the price and wait for a yes before every paid run. When a job teaches something better, add it here.

## Steps
1. **Guide video:** always a grey blockout with flat car colours (a textured 3D clip gets its textures copied: tried, S-bend), at the shot's real speed. Never slow it down. Add plain black up to 2 s for a shot of 1 s or less (ByteDance allows a 2 s reference), else up to 4 s. Script: `Library/2026-12-26-eclipse-race-ad/film/part3/clay.py`.
2. **First frame, made real:** render a sharp textured still of the shot's first frame (motion blur off). Seedream 5.5 at 4K with that still as image 1 and the car sheets only. No other photo: it gets copied instead of the frame.
3. **Paint out real car badges** (they get the video rejected for copyright).
4. **Attach in the order of the Roles list, always** (the owner's rule): @video1 first, then @image1, @image2 and so on, exactly as the Roles list numbers them. When showing the files to the owner, number them the same way.
5. **Run:** Seedance 2.5, draft, 480p, 16:9, 4 s, omni_reference (12 credits).
6. **Cut** the result to the shot's length. The model may not keep the black.

## Prompt format
Fill in the shot's own details. Keep the headings and their order.

```
Roles:
1. @video1: STRICTLY for camera movement, motion and speed of the cars, and nothing else
2. @image1: first frame of the shot
3. @image2: how the same place looks about half a second in. Never cut to it; the camera follows @video1 only.
4. @image3: <car> sheet, for the <position> car in @image1
5. @image4: <car> sheet, for the <position> car in @image1 and the <position> car in @image2
6. @image5: <car> sheet, for the <position> car in @image2

Task:
1. @video1 is STRICTLY only a 3D blockout for the camera movement, motion and speed of the cars. DO NOT COPY ANY LOOKS, COLORS OR CARS FROM IT. ANYTHING BESIDES CAMERA MOVEMENT AND MOTION/SPEED IS FORBIDDEN.
2. @image1 is the first frame. Start exactly on it.
3. Transfer strictly only the camera movement and the motion/speed of the cars from @video1 to @image1 and @image2, using the cars in @image3, @image4 and @image5.
Real time, full race speed.

Sound:
- <engines, gear changes, tyres, smoke, crowd as they happen in this shot>
- Each car's engine swells as it comes close to the camera and fades as it drives away (Doppler).
- The sound stays in step with the cars on screen.

Negative:
- No camera movement, angle, zoom or cut that is not in @video1.
- No slow motion, speed ramps, freeze frames or changes of speed.
- No car reversing, sliding backwards, stopping, teleporting or passing through another car.
- No extra, missing, duplicated or merging cars. No car changes places unless it does in @video1.
- No change to any car's shape, colors, livery, numbers or lettering, and no liveries swapped between cars.
- No new logos, manufacturer badges, text, subtitles or watermarks.
- No morphing, warping, melting, flickering or bending wheels, bodies, track or grandstands.
- No grey surfaces, flat colors, blank sky, 3D, CGI, cartoon or video game look.
- No change to the track, kerbs, grandstands, weather, time of day or light.
- No mannequin, frozen or copy-pasted crowd.
- No music, speech or commentary. No slowed or muffled sound.
- After <shot length> seconds, plain black silent screen only, as in @video1. No new scene or picture.
```

## Known faults
Use the grey-background car sheet (car-sheet-grey.jpg), not the dark studio one. Small lettering is unreadable at 480p, even with an extra side picture and a written rule. Give each placeholder its real car's main colour (ours black, not dark red). The model may fill the spare seconds with better takes of the same shot: look through the whole clip before cutting, and check any filler take moves the same way as the guide. A guide car's placeholder colour can leak into the real car when no sheet is attached.

People in the background freeze if the prompt does not direct them: add a "People (alive the whole time, never a still pose)" section naming what each one does, and "No frozen, statue-like or motionless people." in the negatives.

Smoke or haze across a cut: give the last frame of the previous shot as a reference for the look, and draw the same haze in the guide.

The model may stretch a short guide over the whole clip (slow motion). Find where the action ends and retime the cut back to the guide length.

- **Always show the owner the full prompt and media order, and wait for their yes, before rendering any video** (owner, 2027-01-01).

Sharp first frames give sharp videos that feel slow (race ad shot 19). For fast shots, compare the result with the 3D film: wheels must be blurred discs and the road streaked. Ask for it in the prompt, or add it in code afterwards.
