# 05 — Study of the 100 most-liked Higgsfield community projects

Done in the same session to learn how top creators write Seedance prompts. Source: the public page https://higgsfield.ai/community/projects?sort=most_liked, loaded in a browser so the page's own sorted feed was read. (My first attempt only saw the default feed, missed "Don't Poison Ivy" and said so.)

## What was collected
- `Research/top100_most_liked_projects.csv`: rank, likes, views, comments, length, type, title, creator, slug. #1 is "Don't Poison Ivy" (1,903 likes), then Detour (1,500), The Kiss (1,427).
- `Research/prompts_top100.zip`: 10,104 prompts (CSV and JSON) read from each project's published generations: 5,153 video, 4,838 image, 113 audio. Up to 150 items per project; two projects returned none; 38% of rows are repeat runs of the same prompt.
- `Tools/crawl*.cjs`: the scripts that did it (Playwright; they only read what the pages load).
- `Research/all-video-jobs-this-session.json`: every generation made in this session.

## What I learnt about the prompts (Seedance 2.5, 3,238 unique prompts, 85 projects)
**Length.** Median 5,450 characters; top project median about 19,000. The 20 most-liked projects had a median of about 7,000 against about 4,600 for the bottom of those with 5+ prompts (a weak signal; no baseline of unpopular projects).

**Structure.** 60% use ALL-CAPS block headers. Most common: AUDIO/SOUND (about 60%), ACTIVE REFERENCES, LIGHTING, CAMERA, SCENE CONTEXT, FORMAT MODE, OPTICS, PHYSICS, PERFORMANCE, LOCATION MAP, ACTION, POSITIVE LOCKS, OUTPUT SETTINGS. One clean example order: scene context → references → location map → first frame / blocking → format and cuts → optics per shot → camera and action per shot → performance → physics → lighting and grade → audio → style → output settings → closing locks. Others write one flowing paragraph.

**References.** `<<<image_1>>>`, `<<<video_1>>>`, `<<<audio_1>>>` or raw ids (Chinese prompts use `@图片1`). Each reference gets a role line ("100% matches the reference"), the tag is repeated in the action text, and a line says references are knowledge only, not framings.

**Shots.** Median shot 3.0 s (10th to 90th percentile 1.5 to 6 s). About 2 shots for 4 to 8 s, 3 for 10 to 15 s, 5 for 20 s, 8 for 25 to 30 s. A shot plan often opens the prompt ("7 shots. Total 25 seconds — shot 1 runs 4 seconds…"). 33% mention hard cuts; some say "ONE SHOT — NO CUTS, EVER".

**Sound.** About 56% state a no-music rule, often stacking synonyms; "diegetic sound effects and ambience only" is the standard replacement; dialogue is quoted with delivery notes; half say no subtitles or on-screen text.

**Rules.** NEVER in 61%, LOCK in 59%, MUST 31%, CRITICAL 20%, IDENTICAL 20%. A common last block is a lock block; the strongest rules define failure ("any change here is a failed take").

**Look.** Lens in mm in 48%, ARRI/Alexa in 38%, handheld in 47%, anamorphic and film grain common. Animation projects open with a style paragraph that also says what the look is NOT.

## How consistency and continuity are held
- **Inputs, not only words:** 74% of generations carry reference images (median 2, up to 18); 51% carry named saved references ("Elements": character, environment, prop; median 3); start frames are rare (1.6%); about a quarter take a video reference; 188 are extensions; seeds set in 46%; 671 draft jobs with 222 finals linked to a draft. The built-in multi-shot setting was used 0 times: shots are written in the text.
- **Scene building:** stills first (about one image prompt per video prompt: location plates, character sheets, prop sheets, "edit the attached image, nothing else changes"), then the video.
- **Continuity wording:** end state described in 23%; continuing-from wording 6%; identity lock 17%; wardrobe lock 4%; count lock ("no additional characters") 12%; no duplicates or morphing 16%; LEFT/RIGHT geography words 61%; 180-degree rule only 3%; match cut 2%.
- **Typical lines:** "Same room, same night, same light, same wardrobe, same geography as `<<<video_1>>>`." / "VIDEO EXTENSION — CRITICAL: this continues directly from the end of the attached video." / "This clip ends exactly where the attached video begins."

## Limits of the study
Keyword counts only; no failed projects to compare; up to 150 generations per project; whether the heavy capital-letter style improves results is unproven.

## The skill idea that came out of it (not built)
One Atlas skill, working name "Seedance Blocks" (`/blocks`): ask length, shot count, references, sound and continuation; build the shot plan from the numbers above; write the labelled blocks in a fixed order; handle references with role lines; write the sound block by rule; close with locks and failure rules; add a continuation template; add image-prep prompts for plates and sheets; run a self-check. I said it would mostly help multi-shot character scenes, much less these single-move painting clips, and suggested a cheap A/B test (short prompt versus block prompt, two 480p drafts) before building anything. Open questions: which reference syntax the owner's route reads best (`<<<image_1>>>` or "image 1"), and the prompt length limit.
