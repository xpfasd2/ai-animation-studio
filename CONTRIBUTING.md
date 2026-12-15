# Building the collection · 重建作品集

Use Python 3.12 from the repository root. The scripts assume the Python files and models you provide are trusted. Keep the master videos outside docs. A virtual environment is convenient. A full rebuild can take a while on CPU. Preview one ID before starting the batch.

在仓库根目录运行命令，建议使用 Python 3.12 虚拟环境。请仅运行可信项目。先检查一支预览，再批量渲染。科普母版保存在 masters 目录，奔月母版另存到 OUT，展示页使用 docs 下的压缩副本。

## README previews and playlist · 首页动图与播放列表

After replacing videos under `docs`, run `python tools/preview_cards.py` to rebuild the animated WebPs. For just a few films, pass their IDs, for example `python tools/preview_cards.py 40 51 R2`. Check the framing in both READMEs. Edit the shot times and crops in `tools/preview_cards.py` and the shared order in `tools/showcase.py`. Run `python tools/readmes.py` to regenerate both READMEs and the playlist, then `python tools/audit.py` to verify the links and media.

替换展示视频后，运行 `python tools/preview_cards.py` 更新全部动图，也可以在命令后加编号，只更新指定作品。检查两种语言的封面效果。在 `tools/preview_cards.py` 调整截取时间和范围，在 `tools/showcase.py` 调整顺序。运行 `python tools/readmes.py` 同步生成中英文首页和播放列表，再用 `python tools/audit.py` 检查链接和文件。

## Fantasy 3D · 魔幻 3D 40–59

Use a separate directory for these 5 s, 30 fps masters. The first run can use `--browser edge` with a local Edge installation. See the [3D guide](skills/pixel-explainer/references/fantasy.md) for the scene mapping.

```sh
python -m pip install -r skills/pixel-explainer/assets/fantasy/requirements.txt
python -m playwright install chromium
python skills/pixel-explainer/assets/fantasy/render.py build/worlds 40 45 59 --draft
python skills/pixel-explainer/assets/fantasy/render.py build/worlds
python tools/fantasy.py build/worlds --jobs 2
python tools/fantasy_art.py
python tools/prompts.py
python tools/readmes.py
python tools/package.py
python tools/audit.py
python tools/pack_fantasy.py build/worlds build/Fantasy-3D-HD.zip
```

The renderer writes the twenty text-free masters with fresh programmatic soundtracks. The gallery build adds the two HD title editions and 40 compact web videos. Check all 100 files without encoding with `python tools/fantasy.py build/worlds --verify`. The released edition keeps the original three volumes’ rendered picture streams and pairs them with rebuilt WAVs. To use your own existing 40.mp4 through 59.mp4, add `--original VIDEO_DIR --scores WAV_DIR` to the gallery build. It discards the original audio. You can regenerate the WAVs with the renderer's `--scores-only` option.

第一步先试渲三辑各一款，再渲染全部无字版。fantasy.py 生成中英文高清题字版和展示视频，分别检查五秒时长、150 帧、运动、字幕差异及三版音轨一致性。发布版保留三辑已渲染的画面流，重新合成全部音乐与拟音。自备视频时可在构建命令后添加 `--original 视频目录 --scores 音轨目录`，按编号配对 MP4 与 WAV。所有高清母版和独立压缩包请放在 docs 外。

## Moonbound · 奔月计划 31–39

Use a separate output directory for Moonbound. Omit film IDs to render all nine shorts. Once `OUT/en/31.mp4` through `39.mp4` and their Chinese counterparts in `OUT/zh` are ready, build the two reels and the [gallery](docs/night/index.html). See the [animation guide](skills/pixel-explainer/references/moonbound.md).

《奔月计划》单独使用 OUT 目录。省略编号可渲染全部九部。等 OUT/en 和 OUT/zh 都生成 31 至 39 号成片后，再依次运行 night.py 与 mosaic.py，制作中英文混剪、展厅和九宫格预览。

```sh
python -m pip install -r skills/pixel-explainer/scripts/requirements.txt
python skills/pixel-explainer/assets/nightshift/render.py OUT 31 --lang both --draft
python skills/pixel-explainer/assets/nightshift/render.py OUT --lang both --jobs 2
python tools/night.py OUT --jobs 2
python tools/mosaic.py OUT
```

Run `python tools/night.py OUT --verify --jobs 2` to check all 20 videos at both resolutions without re-encoding. Review the moving name tags, all six trials, the final message, music and Foley in both languages.

加上 `--verify` 可复查 20 支视频的母版和展示版，无需重新编码。逐一检查两种语言的跟随名牌、六次试飞、片尾文字、配乐及拟音。

The mosaic step exports two synchronized 3 × 3 comparisons to OUT and refreshes the four-second previews in both READMEs. To package the nine shorts per language, both reels and the offline player, run `python tools/pack_moonbound.py OUT ../Moonbound-HD.zip`. Keep the output ZIP outside the repository.

九宫格脚本将两支同步对照片写入 OUT，同时更新中英文首页的四秒循环预览。运行 `python tools/pack_moonbound.py OUT ../Moonbound-HD.zip`，打包 18 支高清单片、两支混剪和离线展厅。请把压缩包存放在仓库之外。

## Science collection · 冰汽水系列 00–30

```sh
python -m pip install -r skills/pixel-explainer/scripts/requirements.txt
python skills/pixel-explainer/scripts/demo.py masters 26 --lang both --draft
python skills/pixel-explainer/scripts/demo.py masters 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 --lang both --jobs 3
python tools/stories.py masters
python tools/reel.py masters
python tools/web.py build --masters masters
python tools/web.py check-hd --masters masters --report masters/checks.json
python tools/web.py check --report checks.json
python tools/teaser.py
python tools/package.py --chart
python tools/prompts.py
python tools/readmes.py
python tools/audit.py
python tools/masters.py masters masters/checks.json masters/Pixel-Explainer-HD.zip
```

For one style, pass its numeric ID to demo.py and a **two-digit ID** to tools/web.py with --ids, for example `python tools/web.py build --masters masters --ids 04`. The command replaces the selected assets. Rebuild the reel and the animated README headers if the changed art appears there. Keep the two language folders parallel. Run tools/package.py whenever you change skill files.

只重做某一支时，demo.py 用整数编号，web.py 使用 --ids 和两位编号，可再加 --lang zh 或 --lang en。文件将写入对应语言目录。修改技能后运行 tools/package.py。需要更换主题时，参考[创作指南](skills/pixel-explainer/references/field-guide.md)和[脚本接口](skills/pixel-explainer/references/project.md)。

## Prompts · 提示词

Each entry supplies a creation brief and a revision brief in both languages, with separate templates for new subjects. Add a visible action, time cue and review criterion to `polish_zh` and `polish_en`. Keep `transfer_zh` and `transfer_en` independent of the example subject. Test `python skills/pixel-explainer/scripts/brief.py 51 --mode polish --lang both`. Check that the mode link opens the matching film and that a new topic does not overwrite a draft in the other mode.

每条记录包含中英文生成、精修和相应的换题模板。精修字段写出时间点、画面动作与验收标准。换题字段保留画风和运动方式。检查两个模式能分别编辑、复制、撤销和还原，分享链接能直达对应影片和模式。

Edit [directions.json](skills/pixel-explainer/assets/directions.json) for the individual art notes and [brief.py](skills/pixel-explainer/scripts/brief.py) for the story, delivery and topic templates. Run `python tools/prompts.py` to refresh the interactive library and both Markdown editions. Open [the library](docs/prompts/index.html) and check the matched movie and copy action in each language. The gallery needs no web service.

逐款修改动作与材质时编辑 directions.json，系列节奏、换题和交付说明由 brief.py 生成。运行 `python tools/prompts.py` 同步网页及两份 Markdown。用同一时间点核对新版成片与旧版，确认改动能在手机上看清，之后再更新安装包。

## Compare two editions · 精修对照

With both versions on disk, generate a local review page. Each of the four folders contains zh and en directories. Paths in the result are relative to the HTML file. Keep the folders together when moving them. Add `--partial` during a batch render to show only finished pairs.

```sh
python tools/review.py old/science new/science old/moonbound new/moonbound review.html
```

可选参数 `--fantasy 旧版目录 新版目录` 用于加入 40–59 号的魔幻 3D 双语对照。

准备两组科普和奔月母版，按上面命令生成本地对照页。空格键播放或暂停，左右方向键逐帧看动作，按住 Shift 加方向键前后跳一秒。点击放大按钮后可拖动查看同一处细节。生成的文件引用本地母版，请留在仓库之外。

## Review · 检查

- Use deterministic seeds. Verify that text fits in both languages and that the picture explains the claim without relying on the subtitles. Check terms such as dew point with the sources listed in the plan.
- Run the offline gallery in a browser. Open a clip, seek to 19 seconds, compare two styles, switch the voice, change languages, and check the downloads. A local web server is optional. Run `python -m http.server 8000 --directory docs --bind 127.0.0.1` and visit [the local gallery](http://127.0.0.1:8000/).
- The video checks decode every frame and the full audio, test motion and record SHA-256 checksums. Science clips also undergo narration checks. Rendered bytes may vary with the font set, encoder, OS and dependencies. The manifest identifies the bundled edition.
- Submit only original or properly licensed material. Keep private customer information, credentials, generated caches, font files and model weights out of contributions.

检查中英文标题和细小标注，核对解说与画面。在浏览器中测试切换画风、跳转时间、切换语言、两侧声音和下载。自动检查读取全部音视频，比较旁白、镜头变化与校验值。编码器或字体变化可能造成文件哈希不同。提交前请检查作品授权和隐私。

## Motion review · 精修对照

The local review player pairs the same film and language by timecode. Choose **Polish brief** to pause a shot and copy its revision instructions. Use --partial while rendering. Include --reels to add both showreels, or omit --fantasy when comparing just the illustrated sets.

本地对照页按相同时间码播放两版。点「精修提示词」会暂停视频并显示这支片子的修改指令。渲染期间可加 --partial 预览已完成的片子。--reels 包含两组混剪，--fantasy 加入 20 部魔幻短片。

```sh
python tools/review.py before/science after/science before/story after/story review.html --fantasy before/3d after/3d --reels
```

## Moving Pictures · 流动画册

With the illustrated renderer dependencies installed, rebuild the 34 landscape films from the repository root. Keep the full-quality masters outside the website. The publishing tool creates smaller playback copies where needed, decodes the videos, extracts posters, builds animated covers and checks the bilingual manifest.

在仓库根目录运行以下命令。母版保存在 build/wide，网页播放版与双语提示词位于 docs/atlas。只改提示词时可运行 `python tools/landscapes.py --text`，再更新首页和安装包。

```sh
python skills/pixel-explainer/scripts/atlas.py render all --out build/wide --lang both --jobs 3
python tools/landscapes.py --masters build/wide
python tools/readmes.py
python tools/package.py
python tools/audit.py
```
