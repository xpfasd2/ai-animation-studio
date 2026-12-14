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
python scripts/films.py render all --out exports --plan
python scripts/films.py draft 22 31-32 51 A B --out boards --lang both
python scripts/films.py render 22 31-32 51 A B --out cut1 --lang both --jobs 2 --resume
python scripts/brief.py 39 --mode shot --lang zh
```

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
