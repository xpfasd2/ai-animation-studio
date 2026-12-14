# Batch rendering and review · 批量生成与逐帧对照

Run from the skill directory, with Python 3.12. See [setup](../SKILL.md#preview-render-and-compare) for dependencies. `list` and `--plan` run without rendering packages. Quote multiword titles. An ambiguous title lists candidate IDs.

在 Skill 目录执行。先用 `list` 搜索中英文片名，再用编号或唯一匹配的片名选片。可混用分组和连续编号，重复项只做一次。`--plan` 只显示选择结果，不创建目录。

| Selector · 选片 | Films · 内容 |
| --- | --- |
| `science` · 科普 | 00–30 · Soda |
| `moonbound` · 奔月 | 31–39 · Moonbound |
| `fantasy` · 魔幻 | 40–59 · Fantasy Express |
| `bonus` · 番外 | A = moon · 月相，B = shadow · 光影 |
| `all` · 全部 | 62 source films · 62 支原片，另行剪辑的合辑除外 |

```sh
python scripts/films.py list moonbound
python scripts/films.py doctor 22 31-32 51 A B
python scripts/films.py render all --out exports --plan
python scripts/films.py draft 22 31-32 51 A B --out boards --lang both
python scripts/films.py render 22 31-32 51 A B --out cut1 --lang both --jobs 2 --resume
python scripts/brief.py 39 --mode shot --lang zh
```

`doctor` checks the installed interpreter, imports, fonts and a tiny H.264/AAC encode. When the selection includes fantasy it also starts the chosen browser and tests WebGL 2. Add the same `--browser` and `--software` flags you will render with. No downloads or installations are performed.

按准备生成的编号做离线自查。`python scripts/films.py doctor 22` 只查科普所需依赖。`python scripts/films.py doctor 51 --browser edge` 还会试绘 WebGL 画面。留意中文字体警告，缺少中文字库时请先补齐再出中文版。

## Screening room · 离线放映

```sh
python scripts/films.py gallery boards
python scripts/films.py gallery cut1 --lang en
python scripts/films.py gallery cut2 22 31-32 51 --before cut1 --lang zh
```

Open `screening-room.html` inside the selected output folder. It works offline from disk. If you select IDs, the page includes only matching titles that exist. Use **Find shot** to pause on the chosen action, **Loop shot** for the full motion and **Compare** to synchronize a matching earlier edition. Only the current edition plays sound. You can also open a board, switch to a clean master, or copy a prompt. For an exact metric and audio check, use `compare` below.

打开目标文件夹里的 `screening-room.html`。可按中英文片名或编号筛选，切换分镜、成片、无字母版和双语提示词。用「定位动作」暂停在关键帧附近，用「循环动作」配合慢放检查接触和回弹。「并排对照」只在两批都有同编号、同语言的成片时出现，左侧旧版静音。`--lang` 只指定初始界面语言。

The frame buttons pause both players and step through preset frames at 24 fps for science and extras, 30 fps for Moonbound and fantasy. Use the separate comparison report for media with other frame rates. The page uses relative links to media when possible. Keep the folders together if you move it. Regenerate after adding movies, changing selection or editing the bundled cues.

「上一帧」和「下一帧」按原片帧率同步步进，科普与番外为 24 fps，奔月和魔幻为 30 fps。网页引用原文件，不会复制影片。移动时请保持两批目录的相对位置，跨盘移动后需重新生成。每次运行会更新同名放映页。新增作品后请重新运行命令。定位秒点对应内置样片，重新剪辑的作品可用下方自选秒点对照。

## Outputs · 交付文件

- `--lang both` writes Chinese and English by default. Pick `zh` or `en` to render one language. Find movies in `cut1/zh/22.mp4` and `cut1/en/22.mp4`. Each draft and render includes creation and polish prompts in `briefs/<lang>/<id>.md`.
- 预览只出分镜和配套文件。科普与番外示例为 `zh/22-preview.jpg`、`en/moon-preview.jpg`，奔月为 `zh/31-board.jpg`。魔幻 3D 共用无字预览 `boards/51.jpg`，正式生成时另保留 `clean` 目录下的无字母版。
- `--jobs 2` runs two illustrated presets at a time. 3D presets run one at a time afterward. Select a local browser with `--browser edge` or `--browser chromium`. Try `--software` if GPU rendering is unavailable. 三维渲染需要可启动的浏览器，软件渲染也需浏览器。
- To resume, repeat the command with `--resume`. Keep `.films` inside the output folder. The skill checks renderer code, assets, selected options and saved file hashes before skipping a preset. Keep the same environment, including fonts. Use a new directory for a new version.
- 中断后沿用原目录和参数，加 `--resume` 继续。只跳过通过校验的整款作品。缺文件、文件损坏或代码、素材有变动时会重新生成。若更换字体或依赖，请换目录或去掉续做参数。保留旧版时请用新目录。

## Compare two edits · 新旧版对照

```sh
python scripts/films.py compare cut1/zh/22.mp4 cut2/zh/22.mp4 --out review
python scripts/films.py compare cut1/zh/22.mp4 cut2/zh/22.mp4 --out detail --at 20.9 21.3 21.65
```

Use two cuts with matching action, duration and language. `strongest_segment` finds the quarter second with the most sustained change. Its `peak` is local to that window. `global_peak.seconds` locates the largest single-frame difference anywhere in the film. Unchanged visuals return null for both. For a subtle edit use `--at` with seconds before, during and after the action. Inspect the full frames as well as the detail crop. A change in captions can dominate the score.

`strongest_segment` 标出变化最集中的 0.25 秒，`peak` 是这段内的峰值。要找全片单帧差异最大的时间，读 `global_peak.seconds`。如果画面完全相同，两项都为空。

打开 `compare.html` 同步播放，保留两支原片的相对路径。`compare.jpg` 用于快速看图，`compare.json` 记录帧号、时刻、变化区域与音频比对。两片都没有音轨时 `audio_same` 为空。重点看接触点是否准确、动作前后是否连贯，不能只凭变化幅度判断优劣。
