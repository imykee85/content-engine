# 03 — Workflow and tools

## Higgsfield steps (Seedance 2.5)
1. `media_upload` with the filename and content type, then a `curl -X PUT -H "Content-Type: image/png" -H "If-None-Match: *" --data-binary @file URL` (must return 200), then `media_confirm` with the media id.
2. `generate_video` with:
   `model seedance_2_5`, `mode omni_reference`, `duration` (4 to 30), `resolution 480p`, `aspect_ratio 9:16`, `draft true`, `generate_audio` (false from the lab video on), `medias` = the painting as `start_image` (or `image_references` when it is only a reference), and the prompt.
3. Wait with `jobs_wait` (15 s polls). Drafts take about 3 to 5 minutes.
4. Download the result link (the sandbox needed `d8j0ntlcm91z4.cloudfront.net` and `upload.higgsfield.ai` allowed in the environment).
5. Check the video: `Tools/video_checks.sh` makes a contact sheet of ten frames; look closer at any frame that matters.
6. Report: what matches the path, what does not, what could not be checked.
Finals: a draft can be finished at higher resolution within 7 days with `draft_job_id`; none was finished here.

## Picture work done locally (free, no credits)
- **Colour transfer** (`Tools/colour_transfer.py`): the Tesla painting took the colour look of a photoreal still. Shapes and brushwork untouched. Pictures: `Images/10-tesla_*`.
- **Removing the owner's red path line** (`Tools/remove_red_path_lines.py`): used on the rider painting; faint smudges remained near the horse's neck and chest. For the studio the owner supplied a clean copy.
- **Drawing a path on a painting to confirm my reading**: used for the rider (`Images/08-rider_my-drawing-of-the-corrected-path.png`); numbered, coloured legs over the owner's picture. `Tools/draw-path-diagram.py` is an earlier diagram script from the hall work.
- **Text behind the subject** (`Tools/text_behind_subject.py`): see `06_Title-Text-Behind.md`.
- **Playable copies:** 4K H.264 and 1080p copies of the rider's 4K upscale.

## Environment notes
- The system Python may lack OpenCV; `/usr/bin/python3` had cv2 and Pillow working, `pip install --break-system-packages` was used for extras.
- `rembg` downloads its model from GitHub on first use (179 MB) and worked here.
- Foreground `sleep` is blocked; long waits were done with polling.
