# 06 — "TO BE GREAT" title behind the subject

## The question
Can the title sit behind the objects in the painting where that makes sense (like a magazine cover)?

## Answer and method
Yes, with layers: clean picture (no text) + a cutout of the foreground + the text drawn between them.
1. The owner supplied the picture without text (`Images/12-title_clean-scene.jpg`) and the version with the text burned in (`12-title_original-with-text.jpg`, text box x 78 to 772, y 718 to 795).
2. Cutout: `rembg` with the `isnet-general-use` model. It found the man, his chair, the table and the items on it (`Images/12-title_cutout-mask-man-chair-table.png`). The mask was softened a little and the distant crowd at the right was removed from it, so the text stays in front of the crowd.
3. Text: Inter Bold, 106 px (cap height 77 px, 694 px wide, the same size and weight as the owner's version), white.
4. Composite: foreground pasted back over the text.

## What was tried
- **Same position as the owner's text (y 718):** the man's robe hides G, R, E, A and the table items leave ghost letters. Unreadable.
- **Moved up to y 634:** the text sits behind his head and the candle flame. His head hides most of R and E, so it reads "TO BE G… AT". **The owner chose this one** (`12-title_FINAL-text-behind-head-and-candle-chosen.png`).
- **Moved up to y 548:** only the bottoms of R and E are covered; fully readable (`12-title_alt-text-behind-head-bottoms-only.png`), offered as the safer alternative.
- **Moved up to y 566:** R mostly hidden, rejected.
- A version that placed the word gap behind his head pushed the text to the right edge and was dropped.

## Honest limits
The cutout is automatic, so the edge around the head is slightly soft. The chosen version trades some readability (R and E mostly hidden) for the depth effect.

Script: `Tools/text_behind_subject.py`.
