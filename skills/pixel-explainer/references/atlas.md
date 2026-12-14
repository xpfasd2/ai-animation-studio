# Moving Pictures · 流动画册

The [bilingual gallery](https://xpfasd2.github.io/ai-animation-studio/atlas/) and the standalone skill use matching scene IDs. Volume 1 contains 101–113. Volume 2 contains 201–219 and **202b**, a second scene for 202. The 32 styles follow the taxonomy of [Frame Atlas](https://lhlgithub.github.io/frame-atlas/). Each of the 33 scripts approaches it with a new story.

## Find a look

Run in the installed skill directory. Prompts and listing use only Python's standard library. Use `--part art` for a still-image brief, `--part action` for movement against an existing frame, or omit it for a complete direction prompt. All three include style-specific exclusions.

```sh
python scripts/atlas.py list
python scripts/atlas.py prompt 105 202 202b --lang zh
python scripts/atlas.py prompt 209 --part art --lang en
python scripts/atlas.py prompt 219 --part action --lang zh
```

## Render locally

Install `scripts/requirements.txt` with Python 3.12. Use a CJK typeface for Chinese titles. On Linux install Noto Sans CJK, libgl1 and libegl1. Run a proof first. Its three stills show the action without typography. Inspect the MP4 for the actual title, rhythm and audio.

```sh
python scripts/atlas.py proof 103 105 202b 213 --out boards
python scripts/atlas.py render 202 202b --lang both --out films
python scripts/atlas.py render all --jobs 3 --out collection
```

Choose exact IDs, `vol1`, `vol2` or `all`. The default is both languages. The default render is 1280 × 720, 24 fps, 144 frames. Use `--width 1920` for a larger export. Each language folder gets one MP4 and one UTF-8 TXT prompt per scene. Files of the same ID are replaced on re-render. Keep earlier cuts in a different directory. The scores have no voice. Both editions share camera, animation and music, with different opening typography.

## Direct a new story

For a new subject, separate the visual ingredients from the scene-specific nouns. Reuse the medium, composition, depth, lighting and timing. Rewrite the action in three beats with a visible cause and consequence. Rebuild the moving objects in a working copy of the scene. A prompt edit alone changes no geometry.

- **Prints** in [prints.py](../assets/atlas/prints.py) cover graphic silhouettes, printing, cut paper, the landscape epic and ornament. Check registration against moving contours.
- **Portraits** in [portraits.py](../assets/atlas/portraits.py) emphasize gazes, hands and facial acting. Compare 202 and 202b to separate style choices from lighting and plot.
- **Sculpted looks** in [dolls.py](../assets/atlas/dolls.py) simulate felt, clay, porcelain and other tactile materials with layered shading. Preserve the intentional held poses in stop motion. For an actual editable 3D pipeline see [Fantasy Express](fantasy.md).
- **Nature** in [wilds.py](../assets/atlas/wilds.py) includes articulated wildlife, cloth and water. Five scenes use locally bundled, AI-generated environment paintings or photographic plates. Keep the actors in scene coordinates and check that fins, eyes, wings and paws follow the action.

Each module exposes `draw(canvas, key, seconds)` in 960 × 540 logical coordinates. Its matching JSON stores Chinese and English pairs for title, style, art, action and avoid. Preview each language, compare movement around 2 s and 4 s and listen for clipping before delivery.

## 中文速查

第一辑用 `vol1`，第二辑用 `vol2`。202 与 202b 分别展示山城列车和夜间星仪。`proof` 输出三帧动作对照，`render` 输出横屏短片和同名提示词。`--lang both` 同时导出中英文，在片头显示不同语言的片名。默认 720p，配乐无旁白。`--part art` 只看画面提示，`--part action` 只看分时动作提示。替换主题时同步改绘制逻辑与动作节拍，避免只改片名。
