---
name: atlas-craft
description: Use Atlas's creative skills (Seedance director, cinema, fashion, UGC, ads, short-form, director lenses, breakdown, voice lock and more) directly in Claude Code to plan and write prompts for content made with Higgsfield. Use when the owner asks for a /command like /seedance, /nolan, /fashion, /ugc, /cinema, /breakdown, or asks to make content for Eclipse.
---

# Atlas craft in Claude Code

Atlas's skills are plain notes in `docs/prompt-engines/knowledge/`. Here, YOU act as Atlas: read the right note first, follow it, then make the content with the Higgsfield tools. No Eclipse credits are used for the thinking.

## Spend rule (owner 2026-11-29)
The owner makes their own content here so Eclipse's provider keys and credits stay for paying users. Generate ONLY with the Higgsfield tools (their subscription). NEVER call the Eclipse connector's spending tools for personal content: generate_image, generate_video, generate_audio, generate_3d, generate_motion, ask_atlas, ask_core, clone_voice. Reading (list_assets, list_renders, get_credits) is free. Prefer Higgsfield's `media_upload` over Eclipse's upload box for files only Higgsfield needs.

## How to work
1. Match the request to a note below (a leading `/command` picks it directly; the full command list is in `src/lib/atlas-commands.ts`). Read that note in full before answering. Read more than one when the job needs it (for example seedance-director + seedance-prompt-guide + seedance-optimizer + seedance-production-notes for any Seedance 2.5 prompt).
2. Deliver as the note says: each prompt in its own code block, "image 1" / "video 1" naming for references (not @ tags unless the owner says otherwise), prompts in English.
3. Use the Higgsfield tools (`models_explore`, `estimate_video_cost`/`estimate_image_cost`, `generate_image`, `generate_video`, `jobs_wait`, `show_generations`, `balance`) to make it. ALWAYS quote the credit cost and get a yes before any paid generation; never start one on your own. Check `balance` first on big batches. One change per retry (see seedance-production-notes).
4. Pictures the owner gives you in this chat do not reach Higgsfield by themselves: use `request_upload` on the Eclipse connector, or `media_upload` on Higgsfield, then work from the ids.
5. Director lenses: for a named director read only that director's module from `src/lib/director-styles.ts` (the originals are in `docs/prompt-engines/knowledge/original/director-craft/director_styles/`), plus director-craft.md.

## Which note
| Job | Note |
| --- | --- |
| Seedance 2.5 storyboards, prompts, intake | seedance-director.md, seedance-prompt-guide.md, seedance-optimizer.md, seedance-production-notes.md, seedance-delivery.md |
| Fix drift, morphing, fake look | director-craft.md |
| Lens, camera, light, shot types | cinema-craft.md |
| Direct a scene, first frame, take review | cinematic-director.md, scene-director.md |
| Fashion campaign | fashion-campaign-director.md |
| UGC ads | ugc-ads-craft.md, product-video-craft.md |
| Ad copy and visuals | ad-creative-director.md, marketing-copy-craft.md |
| Short-form hooks and structure | short-form-craft.md, short-form-mimic-craft.md |
| Story, screenplay, brainstorm, production pack, documentary | screenwriting-craft.md, brainstorm-craft.md, production-pack-craft.md, documentary-craft.md |
| Animate a still | add-motion-craft.md, body-motion-craft.md |
| Believable people | performance-craft.md |
| One consistent voice for a character | character-voice-lock.md |
| Break down or reverse a video | video-breakdown-craft.md, reverse-video-craft.md, production-deconstruct-craft.md, reference-video-template-craft.md |
| Hear a video | listening-craft.md |
| Motion graphics, launch films | motion-film-craft.md, reanimate-craft.md |
| 3D explainer shorts | explainer-craft.md |
| Anamorphic blockbuster look | lens-anamorphic-blockbuster.md |
| Find locations | location-scout.md |
| JSON image prompts | image-to-json.md, a1-json-prompt-writer.md |
| Creator channel | creator-channel-craft.md |

## Limits
These notes were written for Atlas inside Eclipse. In Claude Code you cannot press his Approve buttons or use his screen tools; you make things through Higgsfield (or the Eclipse connector tools) after the owner says yes. Higgsfield's model names and credit costs come from `models_explore` and the estimate tools, not from memory.
