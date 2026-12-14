---
name: pixel-explainer
description: AI Animation Studio, also known as Pixel Explainer. Create, refine or localize short science and product explainer animations with Python, original procedural art, narration, captions and MP4. Use for visual mechanism demos, bilingual shorts, 8-bit animation, dialogue-free animated stories, stick figures, shot refinement, animation prompts, Three.js fantasy shorts, or the 60 Pixel Explainer styles. 用于科普短片、产品原理动画、像素动画、中英双语视频、火柴人故事、奔月计划、画风对比、动画精修、魔幻 3D、环球冒险和中英文提示词。
---

# AI Animation Studio · AI 动画生成工作室

Reply in the user's language. Resolve all paths in this file relative to the installed skill. Use a separate writable project and output directory for the user's work. Work through to playable films unless the request stops at concepts, a script, storyboards, or code.

## Choose the task

- **Prompts and revision.** Use `python scripts/brief.py` to list 60 styles and two extra subjects. Print an editable brief with `python scripts/brief.py 22 --lang zh` or adapt it with `python scripts/brief.py 04 --lang en --topic "How a bicycle pump works"`. Omit --lang for both languages. For bonus IDs use moon (A) or shadow (B). The flag selects the prompt language. Adapt delivery languages when the user requests just one. These are creative instructions. Use the renderers below for MP4 output. For a prompt-only request, return the requested text. For an animation request, apply it and render. The art directions in [directions.json](assets/directions.json) are creative goals. Inspect the output before reporting any detail as present.
- **Polish existing animation.** Inspect the supplied scene or film first. Use `python scripts/brief.py 51 --mode polish --lang zh` for the corresponding revision brief. For a different subject keep the topic, e.g. `python scripts/brief.py 04 --mode polish --topic "How a bicycle pump works" --lang en`. Keep the original subject. Work on a copy and keep a baseline. Check contact points before adding light, texture or particles. Inspect the frames just before, during and after the main action. Fix motion in scene coordinates, keep patterns attached and time secondary motion after the force. Use [the field guide](references/field-guide.md) for a comparison checklist. Preserve the original brief, timing, sound and languages unless a change is needed. Compare the same moment across versions, then inspect at playback speed. When revising a collection, re-render each requested language, rebuild reels and posters, and verify the outputs against the inventory.

- **Fantasy 3D / 魔幻 3D (40–59).** Read [the 3D guide](references/fantasy.md) for the three volumes, gallery and title workflow. These are five-second Three.js animations with an original instrumental score and synthesized effects. Install `python -m pip install -r assets/fantasy/requirements.txt` and use an installed Edge browser or run `python -m playwright install chromium`. Run `python assets/fantasy/render.py output 40 45 59 --draft` to inspect each shot. Render selected IDs using `python assets/fantasy/render.py output 51 --lang both` for clean, Chinese and English MP4s. Choose clean for a text-free request. Preserve the set's dialogue-free audio unless requested otherwise. For a new topic, transfer design and motion from the matching brief into a working copy of the scene. Rebuild geometry and actions and rewrite both title lines. A title edit alone cannot change the story.

- **Dialogue-free story or Moonbound (31–39).** Read [Moonbound](references/moonbound.md) for the visual guide, six trials, character motion and nine synthesized scores. After the dependency install below, use `python assets/nightshift/render.py output 31 33 --lang both --draft` to inspect storyboards. Remove `--draft` to render the full 36-second films. Omit the numbers for all nine. Each language has its own tracking labels and ending. Preserve a dialogue-free brief unless asked for voice-over. For a new style, redesign characters, framing, marks, lighting, props and movement in a working copy. Compare against all three catalogs before claiming a new style.

- **Reproduce or compare the existing cold-can films.** Consult [the illustrated catalog](references/styles.md) for style numbers. Run the following from the skill directory. Replace the output path with a new writable location. If a requested size or frame rate differs, adapt a working copy.
- **New topic or product.** Write an original plan and draw the actual mechanism. Read [the project interface](references/project.md) before writing code. [Field guide and reusable prompts](references/field-guide.md) gives bilingual examples of story structure and evidence checks.
- **Translate an existing project.** Preserve scene IDs and time boundaries when A/B playback matters. Localize every visible label, props with text, titles, captions, narration and numbers. Use separate outputs. See the [English soda plan](assets/soda/en.json) and [Chinese plan](assets/soda/plan.json).

```sh
python -m pip install -r scripts/requirements.txt
python scripts/demo.py output 0 21 30 --lang both --draft
python scripts/demo.py output 0 21 30 --lang both --jobs 2
```

On Ubuntu, install fonts-noto-cjk, libgl1 and libegl1 for CJK fonts and Skia.

The demo command renders fixed 30-second soda scenes in styles 00–30. It reads local bilingual narration, draws the art and synthesizes music. It writes to output/en and output/zh. Use --clean to omit spoken subtitles. Keep headings and diagram labels.

## Produce a new film

1. Establish one concrete question and the visible answer. Verify unfamiliar claims and any consequential advice using reliable sources. Record direct links in the plan. Mark illustrative thresholds as examples. Use supplied product specifications for performance claims.
2. Start with [the moon phases scene](assets/moon/scene.py) or [the soda scene](assets/soda/scene.py) as an interface example. Create plan.json and scene.py for the new topic. Reuse rendering techniques and motifs from assets/stylebook. [The optics example](assets/shadow/scene.py) reuses style 26 primitives for a moving lamp. Replace subject-specific geometry, labels, motion and cause-and-effect sequences. A new script alone leaves the old pictures intact.
3. Select a [voice mode](references/project.md#voice). Prefer the user's recordings, local Kokoro if configured, or installed Windows voices. If no appropriate voice is available, produce a captioned musical preview, explain the remaining narration step and continue any available work. Online synthesis is opt-in. Keep sensitive scripts local.
4. Run `python scripts/studio.py PROJECT OUT --speech none --draft` with the chosen speech mode in place of none. Inspect preview.jpg, especially the legibility of moving labels, the endpoint of each explanation and the safe area for captions. Shorten or retime overlapping text. Repeat without --draft for film.mp4 and checks.json. Render the other language with --plan en.json in a separate output directory.
5. Check the full videos, audio, timing, first and last frames and translated labels in context. Deliver clickable film and project paths, state which languages have narration, and report any unresolved limitations. Never publish files or contact clients without permission.

Only execute trusted scene code. Install dependencies with the same interpreter used to run the scripts. Pillow and Skia use local fonts. Set PIXEL_FONT to an installed CJK-capable font file if needed. For licensing and credits see [notices](NOTICES.md).
