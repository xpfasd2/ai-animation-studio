# Moving Pictures · 流动画册

The [bilingual gallery](https://xpfasd2.github.io/ai-animation-studio/atlas/) and the standalone skill use matching scene IDs. Volume 1 contains 101–113. Volume 2 contains 201–219 and **202b**, a second scene for 202. The 32 styles follow the taxonomy of [Frame Atlas](https://lhlgithub.github.io/frame-atlas/). Each of the 33 scripts approaches it with a new story.

## Find a look

Run in the installed skill directory. Prompts and listing use only Python's standard library. Use `--part art` for a still-image brief, `--part action` for movement against an existing frame, or omit it for a complete direction prompt. All three include style-specific exclusions.

```sh
python scripts/atlas.py list
python scripts/atlas.py prompt 105 202 202b --lang zh
python scripts/atlas.py prompt 209 --part art --lang en
python scripts/atlas.py prompt 219 --part action --lang zh
python scripts/atlas.py prompt 217 --part polish --lang zh
```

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

## Direct a new story

For a new subject, separate the visual ingredients from the scene-specific nouns. Reuse the medium, composition, depth, lighting and timing. Rewrite the action in three beats with a visible cause and consequence. Rebuild the moving objects in a working copy of the scene. A prompt edit alone changes no geometry.

- **Prints** in [prints.py](../assets/atlas/prints.py) cover graphic silhouettes, printing, cut paper, the landscape epic and ornament. Check registration against moving contours.
- **Portraits** in [portraits.py](../assets/atlas/portraits.py) emphasize gazes, hands and facial acting. Compare 202 and 202b to separate style choices from lighting and plot.
- **Sculpted looks** in [dolls.py](../assets/atlas/dolls.py) simulate felt, clay, porcelain and other tactile materials with layered shading. Preserve the intentional held poses in stop motion. For an actual editable 3D pipeline see [Fantasy Express](fantasy.md).
- **Nature** in [wilds.py](../assets/atlas/wilds.py) includes articulated wildlife, cloth and water. Five scenes use locally bundled, AI-generated environment paintings or photographic plates. Keep the actors in scene coordinates and check that fins, eyes, wings and paws follow the action.

Each module exposes `draw(canvas, key, seconds)` in 960 × 540 logical coordinates. Its matching JSON stores Chinese and English pairs for title, style, art, action, avoid and polish. Set `focus` to three increasing times in seconds before, during and after the key event, on different frames. Choose a middle frame after the localized opening fades at 1.96 s. The public gallery uses that image for both languages.

## 中文速查

精修时用 `--part polish` 读取该片的三个时间点和验收要求。用 `proof` 看源码绘制的无字动作图，用 `review` 从真实成片抽帧。命令中的 `--films revised` 指向新版影片目录，`--before original` 指向旧版目录。只看当前版本时省略后者。打开生成的 `review/index.html`，上排旧版，下排新版。画面差值仅供定位，仍需检查接触动作与音画节奏。

批量渲染可加 `--resume`。只跳过输入和三份输出都通过校验的语言版本。修改过的导出文件可能被覆盖，另存个人改稿。

第一辑用 `vol1`，第二辑用 `vol2`。202 与 202b 分别展示山城列车和夜间星仪。`proof` 输出三帧动作对照，`render` 输出横屏短片和同名提示词。`--lang both` 同时导出中英文，在片头显示不同语言的片名。默认 720p，配乐无旁白。`--part art` 只看画面提示，`--part action` 只看分时动作提示。替换主题时同步改绘制逻辑与动作节拍，避免只改片名。
