# Moving Pictures · 流动画册

The [bilingual gallery](https://xpfasd2.github.io/ai-animation-studio/atlas/) and the standalone skill use matching scene IDs. Volume 1 contains 101–113. Volume 2 contains 201–220 plus **202b** and **220b**. The first 32 styles follow the taxonomy of [Frame Atlas](https://lhlgithub.github.io/frame-atlas/). Styles 202 and 220 have two films each, bringing the collection to 35 films in 33 styles.

## 220 · By Airmail / 一封会飞的信

In [the drawing and score](../assets/atlas/airmail.py), keep the paper fixed and redraw ink on twos. Use the first cut to establish a small object, track it past faster foreground details and cut to a reaction. Anchor the wrist at contact and keep the seal singular when it lifts away. The optional finishing pass adds three short ink trails. The localized opening uses a printed title in the page margin.

在暖色纸上用黑色短排线刻画明暗，珊瑚红、芥末黄和青绿略微套印错位。每两帧更新线稿。让纸翼末端稍晚跟上翼根，4.6 秒信封落掌，随后让目光跟随红心移动。保留 24 fps 的音乐与拟音时间线。

```sh
python scripts/atlas.py prompt 220 --part recipe --lang both
python scripts/atlas.py render 220 --lang both --out letters
python scripts/finish_set.py letters 220 --out delivery
```

## 220b · Quiet Cut / 一封会飞的信 · 留白版

[Quiet Cut](../assets/atlas/quiet_mail.py) redraws the same delivery with negative space. Sketch the action in ink first. Cover the color with a finger and check that the letter, hand and gaze still carry the scene. Give the first shot a single teal impression. Keep the middle shot in ink. Wait eight frames after the catch before printing the seal in coral. Keep that red off the clothes and cheeks.

把留白放在视线和动作前方。先画黑白小稿，缩小检查信、手和眼神的关系。第一镜只给邮筒背后印一块青绿。飞行镜头撤掉所有彩墨。第 108 帧落掌，第 116 帧红心才着色，衣帽和脸颊都保留纸色。换题材时，把最后一次上色留给最能说明情绪变化的细节。

```sh
python scripts/atlas.py prompt 220b --part polish --lang both
python scripts/atlas.py render 220 220b --lang both --out versions
python scripts/finish_set.py versions 220 220b --out finished
```

## Find a look

Run in the installed skill directory. Prompts and listing use only Python's standard library. Use `--part art` for a still-image brief, `--part action` for movement against an existing frame, or omit it for a complete direction prompt. All three include style-specific exclusions.

```sh
python scripts/atlas.py list
python scripts/atlas.py prompt 105 202 202b --lang zh
python scripts/atlas.py prompt 209 --part art --lang en
python scripts/atlas.py prompt 219 --part action --lang zh
python scripts/atlas.py prompt 217 --part polish --lang zh
```

## Use the same look for a new subject

Search both languages by ID, medium, common name or visible action. Choose `--part recipe` for a template with a subject slot. A topic fills that slot without importing the sample cast or plot. Supply three concrete actions to replace the default timing. For a bilingual project, run once per language and translate the subject and beats while keeping contact and release at the same moments.

```sh
python scripts/atlas.py list --search "ink wash"
python scripts/atlas.py prompt 212 215 --part recipe --lang en
python scripts/atlas.py prompt 212 --lang en --topic "A paper plane crosses a valley" --beats "Skim pine boughs" "Catch a gust and shake loose needles" "Clear the ridge and dwindle"
python scripts/atlas.py prompt 212 --lang zh --topic "纸飞机穿过山谷" --beats "贴着松梢滑行" "借风爬升，惊动松针" "绕过山脊，身影渐小"
```

[Try a new topic in the gallery](https://xpfasd2.github.io/ai-animation-studio/atlas/?id=212&lang=en&mode=recipe). Enter a subject once, switch films to compare treatments, edit the beats and download TXT. Topics and edits live in the open page, separately for each language. They stay out of the shared URL. The preview and built-in render command still play the original story.

## Render locally

Install `scripts/requirements.txt` with Python 3.12. Use a CJK typeface for Chinese titles. On Linux install Noto Sans CJK, libgl1 and libegl1. Run a proof first. Its three stills show the action without typography. Inspect the MP4 for the actual title, rhythm and audio.

```sh
python scripts/atlas.py proof 103 105 202b 213 --out boards
python scripts/atlas.py render 202 202b --lang both --out films
python scripts/atlas.py render all --jobs 3 --out collection
```

Choose exact IDs, `vol1`, `vol2` or `all`. The default is both languages. The default render is 1280 × 720, 24 fps, 144 frames. Use `--width 1920` for a larger export. Each language folder gets one MP4 and one UTF-8 TXT prompt per scene. The separate `polish/zh` and `polish/en` folders contain shot-specific revision prompts. Files of the same ID are replaced on re-render. Keep earlier cuts in a different directory. The scores have no voice. Both editions share camera, animation and music, with different opening typography.

## Check a revision against the original

Use `--part polish` for the constraints and three timecodes. Each focus point is rounded to a frame at 24 fps. The contact for 217 is the butterfly settling on the cat's toes. In 108, compare the push, apex and landing. In 211, look for the tiny spring to settle after the lid opens. The three frames change with the film.

```sh
python scripts/atlas.py render 108 211 217 --out revised --lang both --resume
python scripts/atlas.py review 108 211 217 --films revised --before original --out review --jobs 2
```

The previous folder must have the same ID and language paths, such as `original/zh/217.mp4`. Omit `--before` to inspect only the current films. Use `--lang en` on both commands when working with English alone. Open `review/index.html` for the boards from the actual MP4s. The previous frames are above the current ones. The page works offline with the images in its language folders. `checks.json` records frame numbers, decoded audio hashes and, when comparing, differences at those frames. Listen when the audio changes. Inspect silhouettes, articulation, contact shadows and recovery at full speed as well.

`--resume` applies to renders. The local `.atlas-cache` stores fingerprints of the scene and common source, prompt, width, fonts and renderer versions, together with checksums of all three output files. Missing receipts, changed inputs or modified outputs trigger a fresh render for that language. Keep personal prompt edits outside generated folders.

### Check the motion between the three frames

Add `--pairs` to compare two six-second edits in a single synchronized MP4. The previous cut plays on the left, the revision on the right. Each side is scaled to 640 × 360. The audio comes from the revision. Listen to both originals separately if their audio hashes differ.

```sh
python scripts/atlas.py review 217 --films revised --before original --pairs --out review --lang zh
```

Open the player below the board. Use the half-speed loop to catch a drifting contact or a one-frame jump. Return to normal speed to assess weight and rhythm. To share offline, keep `pairs/` and the language folders next to the HTML pages.

## Direct a new story

For a new subject, separate the visual ingredients from the scene-specific nouns. Reuse the medium, composition, depth, lighting and timing. Rewrite the action in three beats with a visible cause and consequence. Rebuild the moving objects in a working copy of the scene. A prompt edit alone changes no geometry.

- **Prints** in [prints.py](../assets/atlas/prints.py) cover graphic silhouettes, printing, cut paper, the landscape epic and ornament. Check registration against moving contours.
- **Portraits** in [portraits.py](../assets/atlas/portraits.py) emphasize gazes, hands and facial acting. Compare 202 and 202b to separate style choices from lighting and plot.
- **Sculpted looks** in [dolls.py](../assets/atlas/dolls.py) simulate felt, clay, porcelain and other tactile materials with layered shading. Preserve the intentional held poses in stop motion. For an actual editable 3D pipeline see [Fantasy Express](fantasy.md).
- **Nature** in [wilds.py](../assets/atlas/wilds.py) includes articulated wildlife, cloth and water. Five scenes use locally bundled, AI-generated environment paintings or photographic plates. Keep the actors in scene coordinates and check that fins, eyes, wings and paws follow the action.

Each module exposes `draw(canvas, key, seconds)` in 960 × 540 logical coordinates. Its matching JSON stores Chinese and English pairs for title, style, art, action, avoid, polish and recipe. Write the recipe using only composition, light, medium and transferable motion. Keep old prop names and plot beats out of it. Set `focus` to three increasing times in seconds before, during and after the key event, on different frames. Choose a middle frame after the localized opening fades at 1.96 s. The public gallery uses that image for both languages.

## 中文速查

用 `python scripts/atlas.py list --search 水墨` 搜技法或动作。用 `--part recipe` 提取可换题材的画风说明。用上方 `--topic` 和 `--beats` 指定新主题、起势、变化与结果。可把 212 换成 `212 215` 比较同一故事的两种画法。双语版分别填入相应语言的动作，片名、主体、道具和节奏要对应。[网页换主题](https://xpfasd2.github.io/ai-animation-studio/atlas/?id=212&lang=zh&mode=recipe)会同步更新可编辑提示词。刷新前请下载需要保留的 TXT。

在 `review` 命令已有 `--before` 时加 `--pairs`，可逐片生成六秒同屏对照。左侧旧版，右侧新版，配新版音轨。先半速看接触点，再原速检查节奏。只需静态对照时省略 `--pairs`。

精修时用 `--part polish` 读取该片的三个时间点和验收要求。用 `proof` 看源码绘制的无字动作图，用 `review` 从真实成片抽帧。命令中的 `--films revised` 指向新版影片目录，`--before original` 指向旧版目录。只看当前版本时省略后者。打开生成的 `review/index.html`，上排旧版，下排新版。画面差值仅供定位，仍需检查接触动作与音画节奏。

批量渲染可加 `--resume`。只跳过输入和三份输出都通过校验的语言版本。修改过的导出文件可能被覆盖，另存个人改稿。

第一辑用 `vol1`，第二辑用 `vol2`。202 与 202b 分别展示山城列车和夜间星仪。220 和 220b 是同一封信的套色版与留白版。`proof` 输出三帧动作对照，`render` 输出横屏短片和同名提示词。`--lang both` 同时导出中英文，在片头显示不同语言的片名。默认 720p，配乐无旁白。`--part art` 只看画面提示，`--part action` 只看分时动作提示。替换主题时同步改绘制逻辑与动作节拍，避免只改片名。
