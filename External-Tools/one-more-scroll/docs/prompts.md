# Why your brain wants one more scroll: production prompt (sanitized)

This is the prompt that produced *Why your brain wants one more scroll*, sent once to GPT-6.3 Astra in the Codex desktop app. It is a **sanitized version of the original production prompt**:

- Promotional and publication-specific wording was removed or made neutral, including a request for material that was only needed for publishing.
- References to the earlier project became `[PREVIOUS_ANIMATION_PROJECT]`: the heart animation whose renderer and workflow this film reused. If you have no earlier project, delete that phrase and the sentence comparing the result with it.
- Extra blank lines were removed. Everything else is as sent.

It was written for this film. It was not made with the playbook's universal prompts. To start a different topic, use the master prompt instead.

````text
Let's create a 3D medical animation using the same workflow, rendering quality, and visual principles as [PREVIOUS_ANIMATION_PROJECT].

# New video: Why your brain wants one more scroll

The goal is to visualize what happens inside the human brain while someone endlessly scrolls through short-form videos.

This should feel like a premium, cinematic medical animation combined with a highly engaging short-form explainer.

## Visual storytelling

**Scene 1 — The hook (0–3 seconds)**

- Start with a realistic human holding a smartphone and scrolling.
- Immediately transition through the person's head to reveal a highly detailed, anatomically realistic 3D brain.
- Make the transition visually spectacular.
- The viewer should understand the concept without reading anything.

**Scene 2 — Processing the feed (3–8 seconds)**

- Show the person repeatedly swiping through different short-form videos.
- Visualize signals traveling from the eyes toward the visual cortex.
- Show different patterns of neural activity as the content changes.

**Scene 3 — Anticipation and reward (8–16 seconds)**

- Cinematically zoom into the brain's reward circuitry.
- Highlight relevant structures, including the ventral tegmental area and nucleus accumbens.
- Transition from the anatomical brain into a microscopic visualization of neurons and synapses.
- Illustrate how novelty, reward anticipation, and unpredictable content can reinforce repeated scrolling.
- Make the neural activity visually satisfying without misrepresenting the underlying science.

**Scene 4 — One more scroll (16–23 seconds)**

- Alternate between the smartphone, thumb movements, and internal brain activity.
- Show several uninteresting videos followed by something unexpectedly engaging.
- Visualize the concept of unpredictable rewards and the anticipation of discovering something interesting.
- Gradually increase the visual rhythm.

**Scene 5 — The loop (23–30 seconds)**

- Pull the camera back from the microscopic neural structures into the complete brain, then back outside the person's head.
- Reveal that the person is still scrolling.
- End with another swipe that connects seamlessly to the opening scene, creating a satisfying visual loop.

## Visual direction

- Photorealistic, anatomically detailed 3D models.
- Premium cinematic medical visualization.
- Realistic brain folds, tissue, blood vessels, and neural structures.
- Sophisticated lighting, realistic materials, depth of field, and subtle volumetric effects.
- Smooth camera movements and seamless transitions between anatomical and microscopic scales.
- Visually rich compositions with a clear focal point.
- No generic low-poly graphics, cartoonish organs, cheap glowing effects, or AI slop aesthetics.

The result must be at least as visually impressive as [PREVIOUS_ANIMATION_PROJECT], preferably better.

## Scientific accuracy

Research the relevant neuroscience using reliable scientific sources before implementation.

Distinguish established findings from illustrative interpretations. Do not portray every swipe as a guaranteed dopamine spike, invent dopamine levels, imply that scrolling necessarily damages the brain, or present correlations as proven causation.

Keep microscopic neural activity illustrative rather than presenting it as a literal recording.

## Retention

- Deliver an impressive visual hook within the first second.
- Introduce a new visual discovery every 2–4 seconds.
- Avoid static shots and unnecessary explanations.
- Make every scene interesting enough to watch without narration.
- Use satisfying, synchronized scrolling and transition sound effects.
- Make the final animation seamlessly loopable.

The audience should immediately think: "Wait, this is literally what I'm doing right now."

## Technical requirements

- Generate everything through reproducible code and 3D rendering.
- Reuse the existing animation workflow and technical infrastructure wherever appropriate.
- Do not use paid AI video generation services.
- Preserve all previous projects and files.
- Create this animation in a separate project directory.
- Vertical 9:16, 1080 × 1920, 30 FPS.
- Approximately 25–30 seconds.
- Deliver the final MP4, complete source code, assets, and rendering instructions.

Inspect the rendered frames and motion yourself. Fix visible defects, anatomical inaccuracies, weak transitions, and visual quality issues before delivery.

Do not stop at planning or a storyboard. Build, render, review, and deliver the actual finished video.
````
