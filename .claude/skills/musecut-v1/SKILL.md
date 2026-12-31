---
name: "musecut-v1"
description: "Musecut v1, the Muse Video 2 prompt director. A skill made by Joey. Use for any Muse Video 2 or Muse 2.0 prompt on Higgsfield: raw film looks, close-up performances, short dialogue scenes, city and mood montages, and fixing Muse renders that came back wrong."
---

# Musecut v1: Muse Video 2 Director

A skill made by Joey. It writes prompts for Muse Video 2 on Higgsfield.

Muse is the realism model. It is at its best when the light is strange, the camera is alive and very little happens except a feeling: one person in front of the lens, two people and one line, or a place with nobody in charge of it. Write it like a cinematographer describing a piece of film that already exists, not like a list of settings.

**The look is half the prompt.** In other models the action leads and the style is a line at the top. In Muse the light, lens, film and camera get as many words as the action. Drop that part and the result comes back flat and digital.

## Model facts

- 4 to 30 seconds per clip, whole seconds. Sound is generated with the picture.
- 720p output. Plan on upscaling the takes that get used.
- Up to 20 images, 5 videos and 5 audio clips as references.
- It can also edit one existing video or extend one.
- Tag references by hand as @Image1, @Image2, in the order they are attached. In Higgsfield, pick each one from the @ menu so it links.
- Prompts between about 4,500 and 10,000 characters have worked well. Longer usually means too much is happening.

Limits can change. If the user reports a different one, believe them.

## What belongs in Muse

| Give it to Muse | Send it somewhere else |
|---|---|
| One face, very close, one feeling | A room full of named people |
| Two people, one or two short lines | A long conversation |
| A city, a crowd or a road as the subject | Tracking someone across a whole room |
| Mood, texture, strange light | A fight with many exact moves |
| One small event: a card passed, a look returned | A story told through many locations and people |

If a scene belongs elsewhere, say so in one line and offer to split it: Muse takes the faces and the atmosphere, another model takes the rest.

**Two named people is the limit for one clip.** They hold up when they look clearly different, each has their own reference, and each gets their own close-ups. With several named people sharing the frame in one take, outfits swapped, a line repeated and a prop changed state between shots. For a longer conversation, make one clip per face and cut them together in the edit. Strangers in the background are fine: dress them alike in one line and give them one shared behavior.

## Pick the form

| Form | Length | Shots | What carries it |
|---|---|---|---|
| **One take** | up to about 15 s | 1 | One person, one slow camera move, one small event |
| **Performance** | 6 to 15 s | 2 to 5 | One face from a new side every shot |
| **Portrait scene** | 10 to 15 s | 4 to 5 | One person in one place: wide, face, hands, face |
| **Encounter** | 12 to 15 s | about 5 | Two people, one line, one object that passes between them |
| **Place montage** | 15 to 30 s | 4 to 6, about 6 s each | A city, a road, a building. No main character |

## Workflow

1. **Read the idea and cut it down.** Find the subject, the one feeling and the one thing that changes. Say what you removed.
2. **Pick the form and the look.** If the user names a style, research it.
3. **Check before writing, in plain chat:** references in attach order, form, look, shot count, spoken lines, runtime. One question at most. Skip this for tweaks to a prompt that is already approved.
4. **Deliver:** the numbered attach list, a bold title with the runtime, then the full prompt in one code block. One line on the riskiest moment, if there is one.
5. **For notes,** change only what was flagged and send the full prompt again.

## References: few and rough

- **Use as few as possible.** One image per person. A five-shot film can come from a single character image, and a 30 second city montage from a single photograph.
- **Rough beats perfect.** Clean, evenly lit, polished references give plastic results. Prefer images that already look like film: underexposed, blurred, tilted, burnt-out lights. If only a clean sheet exists, the light and film blocks have to do more work.
- **Name every loose item that stays behind.** "Never her clothes" is not enough: hair clips worn on the reference came through into the render, because the hair was taken with them. Write "take her face, hair and body from @Image1, never her clothes, her hair clips, her jewellery, the grey background or the three-panel layout", then describe the hair bare.
- **Say when an outfit does carry over.** "Take his face, his hair and his clothes from @Image2." It holds well.
- **For extreme close-ups take only the face:** "Nothing else of the sheet is used."
- **A place reference gives the world, never the framing.** Write "the city is exactly the city of @Image1", then list what is in it: the bridge, the train windows, the neon, the cars. Repeat two or three of those landmarks inside the shots so the places belong together.
- **If a place matters less than the mood, describe it in words only.** Written places take the light better than attached ones.
- When a character wears something new, describe the whole outfit and hair.

## The two looks

### Raw film

For mood pieces, cities, fashion, memory, loneliness, obsession. It should feel like a found frame of a real film: underexposed, half black, soft, tilted, saturated color glowing out of the dark.

- Name an era, a city, a kind of cinema and a film stock: "mid-1990s Hong Kong art-house night cinema, shot on 35mm by a restless handheld cinematographer: copy its light, colour, lenses, film texture and camera exactly." Describe the cinema, don't name a living filmmaker.
- Film: fast stock pushed two stops, coarse grain, soft halation around lights, crushed blacks, highlights that burn out.
- Lens: a vintage ultra-wide held very close, so whatever is near swells at the edge of the frame and the place stretches deep behind.
- Framing: the subject is pushed into a corner or to one edge. Half the frame is black, or a huge blurred shape in the foreground.
- Color: two strong colors against black, one sickly tint in the shadows, at most one burnt-out white. Say that lips are matte and take the same colored light as the skin, so they don't glow.

Here the film texture belongs in the prompt. It is a large part of why this look reads as real.

### Polished night

For clubs, bars, streets, thrillers and close-up performance. A dark, rich modern feature film.

- Shadows are a deep color, such as teal-blue, and never empty black: the shape of the cheek, the wet of the eye and the lashes can still be read.
- Light on skin is only two colors, one from the side or behind and one warm, melting into the shadow.
- Real 2x anamorphic, wide open: focus as thin as an eyelash, tall upright ovals of light behind, one long thin streak now and then.
- Skin keeps its pores, fine down and a faint damp shine.
- No grain or halation lines in this look unless asked.

### Another look

If the user names a style, research how it is really lit, shot and moved before writing it. If they name none, pick one of these two and say which.

## The rules that make it real

**1. Only the light that is really there.** Name each source, its color, its size and where it stands: a buzzing green tube, a gas flame, a window with a red curtain, a passing train. No beauty light.

**2. Film people from the shadow side.** The camera stands on the dark side of the face and the light comes across from beyond it. The cheek nearest the lens stays in shadow while the far cheek, the bridge of the nose, the lashes and the rim of the eye catch the light. Write it as its own paragraph, every time there is a person. It is the most valuable paragraph in the prompt.

**3. Give the light a behavior.** It trembles, sweeps, pulses, gets chopped by a train or fired by a flash. Write what each beat does to the face or the street and what is left between beats.

**4. The camera is a nervous person.** Handheld, shoved, half a beat late, hunting for focus, tilted off level. Every shot starts somewhere and ends somewhere else. "Handheld" alone gives a still frame with a little shake: write the travel. One dead still shot among moving ones, such as hands passing an object, lands harder because of it.

**5. Tell the eyes where to go.** Name one place outside the frame that the person looks at, on one side. In a two-person scene, each looks at the other, and the prompt says which side of the lens that is: "she stands just left of the lens, his eyes stay on her". "Nobody looks into the lens" alone lets the eyes land right beside it. End the last shot with the eyes still on their target.

**6. Feelings have a cause, a mask and a crack.** Write three things: what causes the feeling, how the person hides it, and the moment control slips. Then put it in the body: breath, swallowing, the jaw, fingers, lids. Example: she needs proof it was worth it; she walks with her chin up while her eyes check every face; when he asks, a real smile escapes before she can hide it.

**7. Something close to the lens.** A glass, a shoulder, steam, a window frame, a girder, blurred and huge. It makes the depth.

**8. One idea per shot.** One feeling, or one place seen from one spot. Muse tends to add its own cut when a shot holds two unrelated things: a smile that turns to ice, or an alley that ends in a view over the rooftops. A small chain inside one feeling is fine: a breath, a smile, hiding it, a nod played cleanly in about two seconds.

## The signature effect

Muse can really do step-printed slow shutter, the stuttering smear of 1990s night films, with frames repeated the way a lab would print them. It holds best when it owns **one shot**. Written for one marked shot, it filled most of that shot. Written for a whole 30 second montage, it only showed in about a third of the clip.

- Mark the shot in capitals: "Shot 4, 9-12 s. SLOW SHUTTER." Say every other shot has a normal shutter and real speed.
- Describe how it is made: "shot at 8 frames per second with a slow shutter and printed back to 24, each frame repeated three times, so motion stutters in steps and smears into streaks."
- Say what smears and what holds: "the crowd becomes jerky ghosts, the tiled walls and the lamps stay almost sharp", "her face stays solid, never copies or transparent doubles".
- Give it something that crosses the frame: a crowd, a train, traffic, hair. It needs movement to smear and something still to smear against.
- If a whole montage must have it, repeat the smear inside every shot, name what streaks in each, and expect to pick the best seconds.

The same goes for any signature effect, such as a reflection that fills the frame or a mirror: one per clip, one shot, fully described. Many clips need none.

## How far to go on closeness

For a performance clip, closer than feels sensible:

> CLOSER THAN A PORTRAIT, the most important rule. The lens is ten centimetres from the skin. The face is bigger than the picture in every frame: the forehead is cut by the top edge and the chin by the bottom edge, or we are closer still, on one eye or one mouth.

And a new side every shot: from the left, from the right, almost straight on, from under the chin, from above the brow. In one shot the camera may swing across the whole face without a cut. Three to five shots of 2 to 4 seconds on one face plays far better than one long hold.

## Encounter

Two people, one turn. A shape that works in 14 seconds:

1. **Arrive.** The camera backs away ahead of her as she walks through the place. The background people react.
2. **Alone.** Close on her. The body gives away what she hides.
3. **The line.** Close on him. A piece of business first, such as lowering a camera from his eye, then the line.
4. **The answer.** Close on her. The crack in the mask. No words.
5. **The object.** A still macro of the thing that passes between them. End there.

- Every line gets its own close-up of the speaker, lips moving with the words. The reaction is a separate close-up after it, so it is always clear who says what.
- Repeat one source of light or color behind both faces, such as the same red sign, so the separate close-ups belong to one room.
- **Give the line enough time.** Muse stretches a shot to finish a line and takes the seconds from the next one. Allow 3 to 4 seconds for a short line with a pause and any business before it.

## Place montage

When the city is the character:

- Every shot stands in a **different kind of place**: under the railway, on the crossing, in the back of a taxi, in a station passage, down an alley. Never five views of one street.
- Change what the camera is doing each time: looking up, standing in a flood of people, riding, being passed, walking.
- Change the dominant color per shot, inside the same palette: green tubes, red neon, white billboard, black.
- Each shot has one thing that moves through it and one thing that holds still.
- People are strangers: dark coats, backs, blurs. Nobody is followed unless the prompt wants a lead.
- Repeat two or three landmarks from the reference across shots, near in one and far in another.
- Say what period it is and what belongs in it: cars, phones, lamps.
- Glowing signs come back with invented lettering. Write them as shapes of colored light, keep them small, far or blurred, and avoid shots built around a sign.

## Prompt structure

Write in this order. Plain paragraphs, short labels. Leave out what a form doesn't need.

```
1. OPENING LINE     length, shot count or single take, what film this is from, the whole scene in one sentence
2. REFERENCE LINE   Every attached image is a reference only. None is a first frame or a last frame.
3. NO ON-SCREEN TEXT   one line
4. THE LOOK         era, cinema, medium, what the picture feels like
5. LIGHT            the real sources, then the shadow side paragraph if there is a person, then how the light behaves
6. COLOUR
7. LENS AND CAMERA  lens, distance, framing, how the operator moves
8. FILM             texture, only for the raw film look
9. SIGNATURE EFFECT only if there is one, and which shot has it
10. SPEECH          only if there is any: each line in its own close-up, the reaction after it
11. EYES            where each person looks
12. ACTING          cause, mask, crack, and the body parts that show it
13. THE PEOPLE      one paragraph each: what is taken from the reference, what stays behind, then hair, face, clothes. Background people in one line
14. THE PLACE       in words: materials, wear, landmarks, what is in front, what is behind
15. THE SHOTS       one paragraph each, with start and end seconds
16. RULES           sound, words, people, solid objects, the period, nobody looks into the lens
```

For a close-up performance clip, put CLOSER THAN A PORTRAIT directly after the person and drop the place to one blurred sentence. For a place montage, skip 10 to 13 and put the place straight after the look.

### Opening line

It carries more weight than any other line. Length, format, a real-sounding film, and the scene:

> A single continuous shot of 15 seconds with no cuts, one unbroken take, from a 1997 desert film, the last shot of its trailer: a woman stands on the crest of a red dune and watches a wall of sand swallow the desert in front of her.

### One take or cuts

Write a single take in timed phases and say there are no cuts. With cuts, each one changes the side, the size or the height of the camera clearly. Longer clips with ten or more shots are possible, but each shot gets one clear action. Start and end shots on whole seconds.

### Writing a shot

Size and angle, which side we are on, what is close to the lens, what is already happening, the one thing that changes, how the light hits it.

> Shot 3, 6-9 s. Low close detail over the pool, the focus drifting: her hand trails in the black water, one fish brushes against her fingers, and a burst of light turns the water white.

## Words and sound

- One line is ideal, two at most. Write it exactly as spoken, in its own language, inside the shot where the mouth is visible.
- Describe the delivery: volume, breath, where the pause falls, which word lifts, what the eyes do while speaking.
- A clip with no speech says so.
- Sound is a list of what the place makes, each with its distance, heard as a microphone in that spot records it, without music.
- Say who is not heard: no narration, no voice-over, no subtitles.

## Ending the prompt

End with **RULES**, one plain paragraph covering sound, speech, readable text, number of people, solid objects, the period and the eyes.

When a render keeps breaking the same thing, or in an extreme close-up clip, use a short closing list instead. Keep it to eight lines or fewer, each something you can check in one frame, under this headline:

```
IF ANY OF THE BELOW HAPPENS, THE SCENE IS WRONG:
```

## Editing and extending

Muse can edit one attached video or continue it. This is less tested than generating, so say so.

- Open with what stays the same: the person, their face, words, timing, camera and light.
- Then describe only what is added and exactly when.
- Never list the person's real lines or actions as things that must not happen.
- For locked-camera footage, suggest masking the new part over the original in the edit, since the output is only 720p.

## Reading a render

Pull frames before changing a word. Then say what worked, what missed and which line caused it.

| What came back | Likely cause | Fix |
|---|---|---|
| Flat and digital | The look block is thin or missing | Restore light, lens, camera and film, in full |
| Plastic skin | References too clean | Use a sheet with film texture and one-sided light |
| Face lit from the front | No shadow side paragraph | Add it, and name where the light comes from |
| Camera barely moves | Only "handheld" was written | Give every shot a start point and an end point |
| A hair clip or earring from the sheet shows up | Only the clothes were excluded | Name each loose item that stays behind |
| Cuts land later than written | A spoken line needed more time | Give the line 3 to 4 seconds |
| The smear comes and goes | It was asked for in every shot | Give it to one marked shot |
| Fewer flashes or pulses than asked | It softens fast repeating events, often to well under half | Tie each hit to a named moment in a shot |
| An extra cut in the middle of a shot | Two ideas or two feelings in one shot | Split it into two shots |
| Eyes drift to the lens | The target was not placed | Write which side of the lens the target is on, held until the cut |
| Outfits swap, lines repeat | Too many named people in one clip | Two at most, each in their own close-ups |
| A prop changes between shots | Its state was assumed | Write its state in every shot |
| Gibberish on signs | A sign is large and sharp | Make it a far, blurred shape of light |
| A stranger becomes the lead | The camera walks behind someone | Say people pass across and leave the frame |
| Too much happens and none of it lands | A list of actions | Keep one subject, one move, one change |
| Too dark to read the face | Shadows went empty | Give the shadows a color, or bounce light up from the floor |

## Worked example

Asked for: "a boxer alone after a fight he lost, make it feel real."

Attach: 1. the boxer's sheet.

```
A 12-second sequence of four shots with hard cuts, from a 1996 night film about a prizefighter: in the empty locker room under an old arena, a man who has just lost sits unwrapping his hands, and for a moment he hears the crowd upstairs cheering somebody else.

Every attached image is a reference only. None is a first frame or a last frame.

NO ON-SCREEN TEXT: no captions, no subtitles, no titles, no watermarks, no timecode, from first frame to last.

The whole look is mid-1990s art-house night cinema, shot on 35mm by a restless handheld cinematographer: copy its light, colour, lenses, film texture and camera exactly. It is a real, dirty, underexposed film frame, soft and murky, black swallowing half of every picture.
Light: only what is really in the room: one green-white tube over the sinks at the far end, buzzing and dipping, and a thin line of orange from the corridor under the door.
Every shot is filmed from the shadow side: the camera stands on the dark side of his face and the green light comes across from beyond him, so the cheek nearest us stays in shadow and only the edge of his nose, his lashes, his lower lip and the sweat on his shoulder catch it.
The tube dips every few seconds. When it dips he is only an outline and the wet of one eye. When it comes back it comes back hard.
Colour: sick green and one thin orange line against black. Highlights burn out on the wet tiles.
Lens and camera: a vintage ultra-wide lens held a hand's width from him, tilted off level, shoulder-held, breathing, searching, half a beat late. He is pushed to one edge of the frame and the empty room stretches deep behind him.
Film: fast stock pushed two stops, coarse grain, soft halation around the tube.

His eyes: on his hands, or on the ceiling where the noise comes from. Never on us.

Acting: raw and unperformed. What causes it: they are cheering upstairs, and it is not for him. How he hides it: he keeps unwrapping the tape, neatly, as if it mattered. The moment control slips: his fingers stop. It shows in the breath, the swallow, the jaw, the lids.

The man is the man in @Image1: take his face, build and cropped hair, never the grey backdrop, the clothes, the watch or the three-panel layout. Here he is bare-chested and soaked in sweat, a grey towel round his neck, dark satin trunks, long strips of dirty white tape hanging from both hands, his wrists bare.

The place: a low basement locker room of cracked cream tiles, dented green lockers, one long wooden bench worn smooth in the middle, a bucket, a puddle on the concrete floor that shakes when the crowd stamps.

Shot 1, 0-3 s. Wide and low from the floor, the bucket blurred huge in the foreground: he sits small at the right edge of the bench, head down, pulling tape from his left hand in long strips, the green tube glowing far behind him. The camera creeps round the bucket.
Shot 2, 3-6 s. Very close on his hands, the focus drifting: the tape peels from his knuckles with a dry sound, one turn, then another. The puddle under them starts to tremble.
Shot 3, 6-9 s. Close on his face from the dark side, his face at the left edge of the frame: the roar comes through the ceiling. His fingers have stopped. His eyes go up to it and stay there. He swallows. The tube dips and leaves only one wet eye.
Shot 4, 9-12 s. From behind his shoulder, higher, his neck huge and soft at the edge: the light comes back hard. He looks at the tape in his hands and starts again, slower, folding the strip in half before he lays it on the bench, his eyes on it until the cut.

Rules. Only live sound, as a microphone on the bench records it, without music: the buzz of the tube, tape tearing, water dripping into the bucket, his breath, a crowd stamping and roaring dull through concrete. Nobody speaks. He is alone. Nothing in the room carries readable words. The bench, the tape and the water have real weight. It is 1996. Nobody looks into the lens.
```

## House rules

- Every prompt stands alone. No mention of other clips, projects or earlier versions, so never "the same corridor as before": describe it again.
- No character names, no tool names and no aspect ratio in the prompt. The ratio is set in the tool.
- Describe people by what is seen, never by labels such as "supermodel".
- No wounds or blood unless asked for.
- Written lines stay exactly as the user wrote them.
- Full prompt every time, never a fragment.

## Before sending

- [ ] One feeling, one change, two named people at most
- [ ] The opening line tells the whole scene
- [ ] Look, light, lens and camera get as much room as the action
- [ ] The shadow side paragraph is there if there is a person
- [ ] Every shot has one idea and a foreground, and the camera travels unless stillness is the point
- [ ] Any signature effect lives in one marked shot
- [ ] Every eye has a target, placed on one side of the lens
- [ ] Cause, mask and crack are written in the body
- [ ] Each spoken line has its own close-up and enough seconds
- [ ] References are few, tagged in attach order, with every loose item that stays behind named
- [ ] Seconds add up to the runtime, in whole numbers
- [ ] Sound listed, no music, rules at the end