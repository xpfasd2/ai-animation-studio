---
name: pixel-explainer
description: AI Animation Studio. Create and refine 2D and Three.js films, bilingual MP4s, keyframe and motion prompts, style transfer prompts and offline screening rooms. 用于科普和产品动画、奔月、魔幻 3D、流动画册、画风志风格参考、双语批渲、换题材分镜、逐镜精修和新旧版本同屏对照。
---

# AI Animation Studio · AI 动画生成工作室

Answer in the user's language. Resolve commands below from this skill directory. Keep new work in a separate writable output folder. When asked for animation, deliver playable media. When asked only for prompts or storyboards, stop at that deliverable.

## Choose the workflow

- **Widescreen art direction, Frame Atlas or 流动画册.** The [landscape guide](references/atlas.md) covers 33 styles in 35 original six-second scenes. Use `python scripts/atlas.py list --lang zh`, `python scripts/atlas.py prompt 202b --lang en` and `python scripts/atlas.py render 104 202b --out wide --lang both`. For all 93 styles, include this set and the vertical set below. The two collections have separate ID ranges and commands.
- **Retro pen and ink / 复古纸本套色线描.** Use style 220 for hand-drawn profiles, dry hatching, offset color blocks and a still paper grain. Run `python scripts/atlas.py render 220 --lang both --out letters`. For a new subject use `python scripts/atlas.py prompt 220 --lang zh --topic "风把一顶帽子送回原主"` and animate the new action separately.
- **Negative space / 留白版.** Use 220b for sparse pen animation. Spend one tint on the setting, remove it for the movement and save the second tint for a single late reaction. Compare both versions with `python scripts/atlas.py proof 220 220b --out boards`. Adapt the pacing with `python scripts/atlas.py prompt 220b --part recipe --lang zh`.
- **Reuse a widescreen style for another subject.** Search by technique or movement with `python scripts/atlas.py list --search "ink wash"`. Use `python scripts/atlas.py prompt 212 --lang zh --topic "纸飞机穿过山谷" --beats "贴着松梢滑行" "借风爬升，惊动松针" "绕过山脊，身影渐小"`. Choose three observable actions in the target language. The command writes a brief. To animate it, redraw the subject and its interaction in a working copy, test the contact and render that copy.
- **Refine a widescreen shot.** Read `python scripts/atlas.py prompt 217 --part polish --lang zh`. Preserve a baseline, then revise the cause of the motion in the drawing code. Render to a separate folder. Run `python scripts/atlas.py review 217 --films revised --before original --pairs --out review`. In `review/index.html` compare the three frames and the synchronized movies, then check at normal speed. Use `--lang zh` or `--lang en` for one edition. Omit `--pairs` for lightweight boards.
- **Vertical shorts and prompts.** List 60 styles and two extras with `python scripts/films.py list`. Filter by title or series. Print a creation brief with `python scripts/brief.py 51 --lang zh`. Use `--mode polish` for a revision, or `--mode shot` for one short, timecoded check. Only the standard library is needed.
- **Render a built-in sample or a mixed batch.** Use `scripts/films.py` below. The [batch guide](references/batch.md) covers IDs, language variants, output paths, browser selection, resuming and visual comparisons. Keep the numeric ID when comparing versions.
- **Review files that already exist.** Use `python scripts/films.py gallery OUTPUT --before PREVIOUS --lang en`. Omit `--before` for a single batch. Open `OUTPUT/screening-room.html` for playback, boards, shot loops and prompts. This reads existing folders without rendering. For a single pair of movies, use `compare` for the timecodes and difference report.
- **Adapt a vertical short.** Start with `python scripts/brief.py 04 --topic "Why a pencil looks bent in water" --lang en`. A topic changes the brief. The bundled renderers still draw the original scenes. Create the new plan and actual geometry, motion and labels in a working copy. Never deliver a retitled sample as a new subject.
- **Polish an existing animation.** Inspect the original and keep a baseline. Read the [shot checklist](references/field-guide.md). Identify the least legible action, then check the lead-in, contact and recovery. Anchor hands, feet, joints and shadows in scene coordinates. Preserve duration, languages, sound and unrelated shots unless the request changes them. Re-render affected variants and inspect both cuts at normal speed and on matched frames. With only a flattened movie, distinguish edits to the supplied pixels from reconstruction of the source scene.
- **Localize.** Preserve scene IDs and timing. Translate labels, titles, artwork containing text, dialogue, numbers and captions. See the [English](assets/soda/en.json) and [Chinese](assets/soda/plan.json) plans. Confirm that changing language keeps the same action in view.

## Finish and review a complete collection

- **Batch polishing / 整批精修.** Run `python scripts/finish_set.py masters 09 37 51 217 --out revised --before previous --plan` first. Replace the IDs with `all` only for a complete 99-title master set. Resolve missing languages before rendering. Omit `--plan` to create the films and `revised/screening.html`. Use `--resume` after an interruption. A changed master, renderer or edited output needs a fresh destination. See [batch finishing and projection](references/finishing.md) for input layout, tracking and audio verification.
- **Check the cause of each visible change.** At 6.2 s watch two drops join on the cold can. At 2.57 s follow the telescope rim. If the camera or lens moves, rebuild the projected positions before rendering. For orbiting objects, check both sides of the silhouette. Use **Loop detail** to inspect the approach and follow-through at half speed.

- For a request covering **all films**, count published paths per language, including both reels and both bonus films. The complete showcase has 99 titles and 198 MP4s. Keep the original edits, languages and audio unless the brief changes them.
- For the bundled scenes, follow [shot finishing](references/finishing.md). Start from clean masters. Use `python scripts/finish_cut.py 51 masters/fantasy/zh/51.mp4 --out revised/fantasy/zh/51.mp4` once per matching master. This adds timed effects in screen space. For changes in acting, geometry, camera or narrative, revise the renderer first.
- For a combined portrait and landscape review, run `python scripts/screening.py revised --before previous --out review.html`. Omit `--before` for one set. Compare the marked frames, then watch at normal speed. Check audio, frame count, bilingual coverage and layout separately. The page lists only existing movies.

## Preview, render and compare

Use the same Python 3.12 environment throughout. Before a large render, run `python scripts/films.py doctor 22 31-32 moon` with the requested IDs. It checks only the selected renderers and makes no installations. Install `scripts/requirements.txt` for the illustrated sets. For fantasy, install `assets/fantasy/requirements.txt` and use Edge or `python -m playwright install chromium`. On Ubuntu the illustrated renderer uses libgl1 and libegl1. Install a local CJK font such as Noto Sans CJK SC for Chinese.

```sh
python scripts/films.py draft 22 31-32 moon --out draft
python scripts/films.py render 22 31-32 moon --out first --lang both --resume
python scripts/films.py gallery first --lang zh
python scripts/films.py compare first/zh/22.mp4 revised/zh/22.mp4 --out review --at 15.42 16.8 17.62
```

The comparison needs two real, matching cuts. Omit `--at` to find the largest visual change automatically. Review the selected times with the audio and captions. A difference score measures change, not improvement. Use fresh output paths when preserving an earlier cut. The selected language controls the film. 3D previews are text-free boards.

## Match the source

- [Soda styles 00–30](references/styles.md) share a 30-second, 24 fps timeline and recorded demo narration. The original drawing code is in `assets/soda` and `assets/stylebook`. The two short extras use [Moon phases](assets/moon/scene.py) and [Light and shadow](assets/shadow/scene.py).
- [Moonbound 31–39](references/moonbound.md) has six flights in 36 seconds at 30 fps. Preserve dialogue-free storytelling, tracked labels and the synthesized score.
- [Fantasy Express 40–59](references/fantasy.md) uses three Three.js camera shots in five seconds at 30 fps. Match motion across the cuts and check occlusion in depth. Keep a clean master alongside localized titles.

For new explainers, follow the [project interface](references/project.md). Verify unfamiliar claims, record sources in the plan and mark illustrative numbers. Draw the mechanism itself. From a trusted project, run `python scripts/studio.py PROJECT OUT --speech none --draft`, inspect the generated board, then render without `--draft` using the chosen [voice mode](references/project.md#voice). Use `--plan en.json` and a different output folder for the second language. Online speech is opt-in.

Check the actual files, first and last frames, audio, readable captions and output inventory. Rebuild derived reels and gallery assets when revising their sources. Report what was rendered and link to the files. Keep private work local unless authorized to publish. See [credits](NOTICES.md).
