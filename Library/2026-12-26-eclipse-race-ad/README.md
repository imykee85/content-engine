# Eclipse Race Ad

Started 26 December 2026. Based on the film Escapement (kit: `External-Tools/escapement`; frame numbers below are the 44 numbered frames cut from the finished film).

## Plan

| Frames | This film | Transition out |
| --- | --- | --- |
| 01-07 | Cinematic car engine parts | Spinning engine gear becomes the wheel |
| 08-16 | The car comes together in the showroom | Showroom starts breaking apart |
| 17-29 | Showroom disintegrates into a Formula 1 style race stadium; solo car on the track with the original angles | Cars line up to race |
| 30-36 | The race from different high-speed angles; win; the driver stands on the hood and pops champagne | Last shot holds still |
| 37-42 | Pull back to show the shot on a laptop (Eclipse web app), travel across the desk to a phone (Eclipse iPhone app) | Dive into the phone screen |
| 43-44 | Eclipse title | End |

The point of 37-42: you can create with Eclipse anywhere.

## Decided
- A different car from the original (owner to send references).
- Use real Eclipse app screens on the laptop and phone.
- Shot list written the Atlas DOP (`/dop`) way, outside Eclipse, so no user credits are spent.
- Anything generated on Higgsfield: show the cost and wait for a yes.
- Realistic race frames: use Seedream 5.5 at the highest quality (4K).

## Waiting for
- Track and driver references, if any. Car and engine references are in `references/`.

## Already made
- A 6.5 second car engine opening: `imykee85/Astra-Studio`, `projects/escapement-engine-opening/`.

Save all files and notes for this ad in this folder.


## Standing rule

Everything in this film uses the Escapement kit (cameras, lenses, timing, effects, tools) unless the owner says otherwise. Only the car, places and rivals are ours.

## Where things stand (1 January 2027)

Real video is made one shot per video on Higgsfield (Seedance 2.5 draft, 480p). Prompts and per-shot notes: `video-prompts/PROMPTS.md`. Files: `video-prompts/drafts/`; first frames: `real-frames/`.

### Owner's rules for these jobs
- Show the full prompt and the media order, then wait for a yes, before any video is rendered. Quote the credits; spend nothing extra without a yes.
- Use the owner's prompt format every time (`.claude/skills/guide-video-shot/SKILL.md`): Roles, Task, (People), Sound, Negative.
- One continuous film: same light and look from shot to shot.
- The crowd must look like real people.
- Fix the look inside Higgsfield with a strict rule in the prompt. A blur added in code was rejected as ugly.
- The desk scene stays 3D. Upscaling comes after the whole film is done.
- The owner's face stays off this public repo.

### Made
| Part | File in `drafts/` |
| --- | --- |
| Race, hairpin to the line | the `*-cut.mp4` clips (latest number of each) |
| Finish line with drift | `finish-seedance-1-cut.mp4` (3 s) |
| Celebration 1, on the bonnet | `celebration-1-seedance-1.mp4` |
| Celebration 2, champagne slow motion | `celebration-2-seedance-1.mp4` |
| Celebration 3, arms wide, no confetti | `celebration-3-clean.mp4` (arms end higher than in picture 34) |
| Room 1, picking up the phone | on Higgsfield only: job e9470c7f (the screen lettering reads "Eclipss"; a copy with the real video placed on the screen was sent to the owner) |
| Room 3, smiling at the phone, slight swivel | on Higgsfield only: job fe27032f (shows the owner's face) |
| Shot 19, beside the front wheel | `wheel19-seedance-1-cut.mp4`: rejected (speed feels off, no blur); being redone |

### Not done
- Shot 19 redo: blurred grey guide `wheel19-grey-guide-blur.mp4`, first frame with blur added by Nano Banana 3, strict motion blur rule in the prompt.
- Room 2, typing (rejected, "terrible": phone too small in frame). Needs a closer first frame; the chat animation goes on a green screen.
- Before the hairpin: engine, showroom, launch, shot 19a (side mirror).
- The chat animation still shows the old confetti picture of the ending.
- After all shots: upscale, put the chat and screens back on at full size, then the desk screens in 3D and the title.

### Lessons from 1 January
- Confetti: three drafts held it still, even with the champagne shot's wording. Remove it from the first picture and shoot without.
- A finish or crowd picture made from a 3D frame can keep the 3D mannequins: empty the stands and then fill them (Nano Banana 3, two edits).
- A sharp first frame gives a sharp, slow-feeling video. Compare fast shots with the 3D film.
- Paint out real car makers' badges that the picture models add.
