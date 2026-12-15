"""Generate the image-first READMEs and matching watch queue."""

from html import escape

if __package__:
    from .showcase import PUBLIC, ROOT, SECTIONS, films, save_catalog
else:
    from showcase import PUBLIC, ROOT, SECTIONS, films, save_catalog

if __package__:
    from .landscapes import SCENES
else:
    from landscapes import SCENES


def widescreen(lang):
    zh = lang == "zh"
    url = PUBLIC+"atlas/"
    name = "流动画册 · 33 种画风，35 部横屏短片" if zh else "Moving Pictures · 33 styles, 35 widescreen shorts"
    items = ['<a id="atlas"></a>', '', f'### {name}', '', '<table>']
    for i,(key,row) in enumerate(SCENES.items()):
        if i % 3 == 0:
            items.append('<tr>')
        title = escape(row["title"][int(not zh)])
        style = escape(row["style"][int(not zh)])
        dest = escape(f"{url}?id={key}&lang={lang}")
        items.append(
            f'<td width="33%" align="center" valign="top"><a href="{dest}">'
            f'<img src="docs/atlas/{key}.webp" alt="{title}" width="288"><br>'
            f'<strong>{title}</strong></a><br><sub>{key} · {style}<br>'
            f'<a href="{url}zh/{key}.mp4">中文</a> · <a href="{url}en/{key}.mp4">EN</a>'
            f'</sub></td>'
        )
        if i % 3 == 2 or i == len(SCENES)-1:
            items.append('</tr>')
    items.append('</table>')
    return "\n".join(items)


HEADINGS = {
    "fantasy": ("Fantasy Express · 20 worlds · 5s", "幻境列车 · 20 种魔幻 3D · 每支 5 秒"),
    "moonbound": ("Moonbound · 9 styles + reel · 36s", "奔月计划 · 9 种画风与混剪 · 每支 36 秒"),
    "gallery": ("Why does a cold can sweat? · 31 styles + reel · 30s", "冰汽水为什么会冒汗？ · 31 种画风与混剪 · 每支 30 秒"),
    "bonus": ("Two more experiments", "两支科普番外"),
}


def card(row, lang, columns):
    key = row["id"]
    title = escape(row[lang])
    # GitHub strips custom CSS. Allow long words to wrap on small phones.
    display = title
    for word in ("Ver-milion", "Geo-metric", "Cloud-whale", "Dream-ing", "Thun-der",
                 "Pea-cock", "Phos-phor", "Moon-bound", "Chalk-board", "Blue-print",
                 "Ani-mation", "West-ern", "Wood-block", "Clock-work", "Iso-metric",
                 "Porce-lain", "Lumi-nous", "Dun-huang"):
        display = display.replace(word.replace("-", ""), word.replace("-", "&shy;"))
    label = {"moon": "A", "shadow": "B"}.get(key, key)
    play = escape(f"{PUBLIC}watch/?id={key}&lang={lang}", quote=True)
    action = "播放" if lang == "zh" else "Play"
    direct = []
    for version in (("zh", "en") if lang == "zh" else ("en", "zh")):
        url = PUBLIC + row[version + "Path"].removeprefix("../")
        text = "中文" if version == "zh" else "EN"
        direct.append(f'<a href="{url}" title="{title} · {text} MP4">{text}</a>')
    return (
        f'<td align="center" colspan="{6 // columns}" width="{100 // columns}%" valign="top">'
        f'<a href="{play}"><img src="docs/watch/previews/{key}.webp" width="236" '
        f'alt="{action} {label} · {title}"><br><strong>{display}</strong></a><br>'
        f'<sub>{label} {" · ".join(direct)}</sub></td>'
    )


def gallery(lang):
    rows = {row["id"]: row for row in films()}
    groups = []
    for slug, keys in SECTIONS:
        heading = HEADINGS[slug][int(lang == "zh")]
        grid = [f'<a id="{slug}"></a>\n\n### {heading}', "", "<table>"]
        # Keep narrow screens to three columns and avoid a lone final card.
        first = 0
        while first < len(keys):
            cols = 2 if len(keys) - first in (2, 4) else 3
            grid.append("<tr>")
            grid.extend(card(rows[k], lang, cols) for k in keys[first:first + cols])
            grid.append("</tr>")
            first += cols
        grid.append("</table>")
        groups.append("\n".join(grid))
        if slug == "fantasy":
            groups.append(widescreen(lang))
    return "\n\n".join(groups)


EN = """# AI Animation Studio

**English** · [简体中文](README.zh-CN.md)　|　[Fantasy Express](#fantasy) · [Moving Pictures](#atlas) · [Moonbound](#moonbound) · [Science](#gallery) · [Bonus](#bonus) · [Get started](#start)

**[▶ 64 vertical films](https://xpfasd2.github.io/ai-animation-studio/watch/?id=40&lang=en&auto=1)** · **[▶ 35 widescreen films and prompts](https://xpfasd2.github.io/ai-animation-studio/atlas/?lang=en&auto=1)** · **[Review all 99 films frame by frame](https://xpfasd2.github.io/ai-animation-studio/screening.html?lang=en)**　Select a cover to watch. Open **EN** or **中文** for the MP4.

@GALLERY@

<a id="start"></a>

## Make your own animation

The **Pixel Explainer** skill creates animations with Python and Three.js. Explore **93 styles** in **198 videos** across the English and Chinese editions, including bonus films and reels.

### Moving Pictures · Six seconds in widescreen

The [Frame Atlas](https://lhlgithub.github.io/frame-atlas/) style index inspired 33 original scenes, including two takes on 202. In the new [220 · By Airmail](https://xpfasd2.github.io/ai-animation-studio/atlas/?id=220&lang=en), a letter grows paper wings and flies across ink-drawn rooftops. Compare its [220b · Quiet Cut](https://xpfasd2.github.io/ai-animation-studio/atlas/?id=220b&lang=en). Only the block behind the postbox and the seal at the end carry color. Each film opens with a localized title over an original instrumental cue. The drawings and shaded 2D puppets interpret the materials, including the 3D looks. Five films combine AI-generated backgrounds with animated geometry. [English prompts](docs/atlas/en.md) · [Chinese prompts](docs/atlas/zh.md) · [Offline player](docs/atlas/index.html) · [Render guide](skills/pixel-explainer/references/atlas.md)

After installing the skill dependencies, run `python scripts/atlas.py render 104 202b --out wide --lang both` from the skill directory.

[Try a new topic](https://xpfasd2.github.io/ai-animation-studio/atlas/?id=212&lang=en&mode=recipe). Enter a subject once, then switch films to compare how each style handles it. Edit the three beats and save the prompt. The preview plays the original short. Search the skill with `python scripts/atlas.py list --search "ink wash"` or write a brief with `python scripts/atlas.py prompt 212 --lang en --topic "A paper plane crosses a valley"`.

Open [Polish for A Pawful of Summer](https://xpfasd2.github.io/ai-animation-studio/atlas/?id=217&lang=en&mode=polish) to inspect three specific frames or loop the reach at half speed. Each clip has a bilingual revision prompt. Run `python scripts/atlas.py review 104 202b --films wide --out boards` to check the encoded films. Add `--before older --pairs` to play both cuts side by side.

[Download the skill](https://raw.githubusercontent.com/xpfasd2/ai-animation-studio/main/docs/pixel-explainer.zip) · [Prompt editor](https://xpfasd2.github.io/ai-animation-studio/prompts/?lang=en) · [MIT license](LICENSE)

### Quick start

1. Download [pixel-explainer.zip](https://raw.githubusercontent.com/xpfasd2/ai-animation-studio/main/docs/pixel-explainer.zip). Unzip the enclosed pixel-explainer folder into `~/.agents/skills/` or the [skill location for your Codex client](https://developers.openai.com/codex/skills/). Check for `pixel-explainer/SKILL.md`. If the folder already exists, back it up first.
2. In the installed folder, use Python 3.12 and the same environment for dependency installation and rendering. A virtual environment is recommended. Install a local CJK font such as Noto Sans CJK SC for Chinese. On Ubuntu, install fonts-noto-cjk, libgl1 and libegl1 for the Skia renderer.
3. Open a fresh Codex session. Try a prompt below, or run the commands yourself.

```sh
python -m pip install -r scripts/requirements.txt
python scripts/films.py list
python scripts/films.py doctor 21 30-32
python scripts/films.py draft 21 30-32 --out boards
python scripts/films.py render 21 30-32 --out output --lang both --jobs 2 --resume
python scripts/films.py gallery output --lang en
```

The local check tests the selected renderers. Preview four styles, then render 1080 × 1920 masters in `output/en` and `output/zh` with matching prompts in `output/briefs`. Open `output/screening-room.html` for offline playback, shot loops and editable briefs. Add `--before older-output` to the gallery command to compare matching editions side by side. Repeat the render with `--resume` to skip verified work. Try `python scripts/brief.py 22 --mode shot --lang en` for a single timing note. Compare two exports with `python scripts/films.py compare before.mp4 after.mp4 --out review`. Open `review/compare.html` to play them in sync. See the [batch guide](skills/pixel-explainer/references/batch.md). Local rendering requires no API key.

> $pixel-explainer Track one vapor molecule in 19 Clay Cat and 30 Luminous Forest. Show it rebounding near 15.4 seconds and settling on the cooler wall at 16.8 seconds. Keep the temperature visible and deliver an offline gallery with both English films.

> $pixel-explainer Make a 20-second explainer about why a pencil looks bent in water. Draw the rays crossing the waterline in blueprint style 04. Render English and Mandarin versions with captions and music.

## Direct the next shot

[Browse the prompts](docs/prompts/en.md) · [中文提示词](docs/prompts/zh.md) · [Open the offline prompt library](docs/prompts/index.html)

The 60 vertical style samples and two bonus films each have two prompts in each language. The reels link to their collections. Choose **Create** for a new animation or **Polish** to revise an existing shot. In **New topic**, enter a different subject to keep the visual treatment while rewriting the action. Copy the result into Codex with the skill installed. For a revision, include your film or editable project.

[Try polishing the porcelain dragon shot](https://xpfasd2.github.io/ai-animation-studio/prompts/?lang=en&mode=polish&id=51). At 2.67 seconds, watch a porcelain flower rise between the doors of the scarf clasp. Follow the blue center and check that the stitched border bends with the fabric.

From the skill directory, print a brief with the following commands. The rendering commands below produce videos.

```sh
python scripts/brief.py 33 --lang en
python scripts/brief.py 51 --mode polish --lang en
python scripts/brief.py 04 --topic "How a bicycle pump works" --lang en
python scripts/brief.py 04 --topic "How a bicycle pump works" --mode polish --lang en
```

### Make a new subject

Science presets 00–30 reproduce the soda story. For another subject, the skill writes a fresh plan.json and scene.py. Reuse the drawing primitives, then illustrate the mechanism specific to the new question. See the [project interface](skills/pixel-explainer/references/project.md), [field guide](skills/pixel-explainer/references/field-guide.md), [moon phases example](skills/pixel-explainer/assets/moon) and [31 science style sources](skills/pixel-explainer/references/styles.md).

```sh
python scripts/studio.py assets/moon output/moon --speech none
```

Voice options include your own WAV files, installed Windows voices and optional local Kokoro. The online speech backend requires explicit selection. The built-in soda voice tracks work offline once dependencies are installed. For other topics, the studio starts with music, effects and captions unless you choose narration. Run only trusted Python scene files.

## Inside the three vertical collections

### Fantasy Express · 20 Three.js worlds

Watch the enamel iris open on the boiler to reveal a different miniature in each world. Follow the mechanical bird from the train to the traveler’s glove. At 2.6 seconds, look inside the telescope for a tiny reflection. The bird banks past the gondola at 4.2 seconds. Each five-second film has its own 3D characters, architecture, materials, score and synthesized effects. Switch between the train, portrait and wide shots in the gallery. The English and Chinese editions localize the opening title and closing line. The close-up stays clear and the score has no dialogue.

[Style chart](docs/fantasy/styles.jpg) · [Fantasy gallery](https://xpfasd2.github.io/ai-animation-studio/fantasy/?lang=en)

After unpacking the skill, run these commands from the pixel-explainer folder. If you have Microsoft Edge, you can skip the Chromium installation and pass `--browser edge` when rendering.

```sh
python -m pip install -r assets/fantasy/requirements.txt
python -m playwright install chromium
python scripts/brief.py 54 --lang en --topic "The journey of a seed"
python assets/fantasy/render.py output 40 45 54 --draft
python assets/fantasy/render.py output 54 --lang both
```

The last command renders the built-in Paper Cranes scene into clean, zh and en. For a new subject, use the printed brief to redesign the actual models and motion in a working copy. The [3D guide](skills/pixel-explainer/references/fantasy.md) maps each ID to the scene files. The supplied Three.js modules carry their [MIT license](skills/pixel-explainer/assets/fantasy/three/LICENSE).

### Moonbound · Nine ways to reach the Moon

The Doer starts building. The Perfectionist keeps refining the plans. Who gets there first? Each 36-second film follows six attempts through movement, original music and Foley. Watch the fourth flight at 14.8 seconds. A different canopy catches the rider in each world. At 30 seconds the launch supports fold away and loose sheets take flight. Follow the leap to the Moon at 33.9 seconds. The characters never speak. Their moving name tags and the closing message change with the language.

[Moonbound gallery](https://xpfasd2.github.io/ai-animation-studio/night/?lang=en) · [Style chart](docs/night/styles.jpg) · [Animation guide](skills/pixel-explainer/references/moonbound.md)

### The soda collection · Science in motion

31 styles × 2 languages. Every linked film has on-screen labels, a matching voice-over and subtitles. Follow a droplet down the painted can. Watch a burst, porcelain petals and pixel steps frame a single molecule at 10 seconds. Compare the dew point diagrams at 14 seconds. At 26 seconds, watch what the sliding drop uncovers in each pair of glasses.

[Compare the films](https://xpfasd2.github.io/ai-animation-studio/?lang=en) · [Style sheet](skills/pixel-explainer/references/styles.jpg) · [English subtitles](docs/en/captions.srt) · [Shadow project](skills/pixel-explainer/assets/shadow)

For offline viewing, download the full repository and open [docs/watch/index.html](docs/watch/index.html) in your browser. Keep the docs directory intact to play, switch languages and download individual films.

## Build and contribute

[Rebuild the gallery and run checks](CONTRIBUTING.md) · [Prepare a GitHub release](PUBLISH.md) · [Credits and usage notes](skills/pixel-explainer/NOTICES.md)

Tested on Windows with Python 3.12. The portable font resolver also looks for Linux and macOS fonts. Different fonts may change text spacing. The artwork simulates materials such as clay, sand and cut paper in 2D. Narration uses offline Kokoro inference. Models, third-party binaries and fonts are separate from this repository. See the [MIT license](LICENSE) and the usage notes before distributing your own versions.

[↑ Back to the films](#fantasy)
"""

ZH = """# AI 动画生成工作室

[English](README.md) · **简体中文**　|　[幻境列车 · 魔幻 3D](#fantasy) · [流动画册](#atlas) · [奔月](#moonbound) · [科普](#gallery) · [番外](#bonus) · [快速上手](#start)

**[▶ 竖屏 64 部连播](https://xpfasd2.github.io/ai-animation-studio/watch/?id=40&lang=zh&auto=1)** · **[▶ 流动画册 35 部连播与提示词](https://xpfasd2.github.io/ai-animation-studio/atlas/?lang=zh&auto=1)** · **[99 部逐帧看细节](https://xpfasd2.github.io/ai-animation-studio/screening.html?lang=zh)**　点封面看完整视频，点 **中文** 或 **EN** 直接打开 MP4。

@GALLERY@

<a id="start"></a>

## 从看动画到制作动画

用 Codex Skill **Pixel Explainer**、Python 和 Three.js 制作动画。四个系列共 **93 种画风**，中英文版连同混剪和番外共 **198 支视频**。

### 流动画册 · 六秒横屏小故事

参照[画风志](https://lhlgithub.github.io/frame-atlas/)的风格目录设计了 33 个原创镜头。编号 202 有两支，一支从列车上看山城，另一支看星仪里飞出金鱼。新增的[第 220 号《一封会飞的信》](https://xpfasd2.github.io/ai-animation-studio/atlas/?id=220&lang=zh)用复古套色线描，让一封信长出纸翼，飞过街角的屋顶。对照看 [220b 留白版](https://xpfasd2.github.io/ai-animation-studio/atlas/?id=220b&lang=zh)，只有开场邮筒后的青绿和片尾的红心用了彩墨。每支都有中英文片名和原创器乐配乐。立体材质由二维绘制和光影模拟，五支使用 AI 生成的原创底景配合程序动画。[中文提示词](docs/atlas/zh.md) · [英文提示词](docs/atlas/en.md) · [离线放映](docs/atlas/index.html) · [渲染指南](skills/pixel-explainer/references/atlas.md)

安装好下方依赖后，在 Skill 目录运行 `python scripts/atlas.py render 104 202b --out wide --lang both` 即可生成两部双语样片。

试试[换主题](https://xpfasd2.github.io/ai-animation-studio/atlas/?id=212&lang=zh&mode=recipe)。输入「纸飞机穿过山谷」，切换影片就能比较同一题材的不同画法。分镜可编辑、下载，视频仍播放原片。用 `python scripts/atlas.py list --search 水墨` 搜画风，或用 `python scripts/atlas.py prompt 212 --lang zh --topic "纸飞机穿过山谷"` 生成提示词。

打开[《一爪夏天》的精修页](https://xpfasd2.github.io/ai-animation-studio/atlas/?id=217&lang=zh&mode=polish)，点时间定位到抬爪、停蝶和收爪，也能半速循环。每部均配双语精修提示词。运行 `python scripts/atlas.py review 104 202b --films wide --out boards` 从成片抽帧。加上 `--before older --pairs` 可导出六秒新旧同屏视频。

[下载 Skill](https://raw.githubusercontent.com/xpfasd2/ai-animation-studio/main/docs/pixel-explainer.zip) · [提示词编辑器](https://xpfasd2.github.io/ai-animation-studio/prompts/?lang=zh) · [MIT 许可](LICENSE)

### 快速上手

1. 下载 [pixel-explainer.zip](https://raw.githubusercontent.com/xpfasd2/ai-animation-studio/main/docs/pixel-explainer.zip)，将里面的 pixel-explainer 目录解压到 `~/.agents/skills/` 或[当前 Codex 客户端的技能目录](https://developers.openai.com/codex/skills/)。检查下一级文件是否为 `pixel-explainer/SKILL.md`。已有同名目录时先备份。
2. 进入安装后的技能文件夹，建议使用 Python 3.12 虚拟环境。安装依赖和渲染时使用同一个解释器。中文需要可用的本地中文字库，例如思源黑体或 Noto Sans CJK SC。Ubuntu 需安装 fonts-noto-cjk、libgl1 和 libegl1。
3. 开一个新的 Codex 会话，试试下方提示词。也可直接运行命令。

```sh
python -m pip install -r scripts/requirements.txt
python scripts/films.py list
python scripts/films.py doctor 21 30-32
python scripts/films.py draft 21 30-32 --out boards
python scripts/films.py render 21 30-32 --out output --lang both --jobs 2 --resume
python scripts/films.py gallery output
```

先检查这四款的依赖、字体与视频编码，再预览分镜，输出中英文 1080 × 1920 母版。成片在 `output/zh` 和 `output/en`，配套提示词在 `output/briefs`。打开 `output/screening-room.html` 离线看成片、循环关键动作和复制提示词。在最后一条命令后加 `--before older-output` 可以对照上一批同编号、同语言的影片。渲染中断后用同一条命令续做，`--resume` 会跳过校验通过的作品。运行 `python scripts/brief.py 22 --mode shot --lang zh` 查看动作和秒点。用 `python scripts/films.py compare before.mp4 after.mp4 --out review` 对比两版成片，打开 `review/compare.html` 同步播放。更多用法见[批量生成与逐帧对照](skills/pixel-explainer/references/batch.md)。渲染内置示例无需 API 密钥。

> $pixel-explainer 对比 19 号黏土猫屋和 30 号夜光菌林。跟住一颗水分子，15.4 秒从暖壁弹起，16.8 秒回到冷壁凝成小珠。让两版的温度读数一直清楚可辨，做好中文成片后放在同一个离线放映页。

> $pixel-explainer 为什么铅笔插进水里看起来会弯？请沿用 04 号工程蓝图的画法，画出光线经过水面时的路径，做成 20 秒中英文双语短片，配字幕和音乐。

## 找一条提示词，改出下一个镜头

[逐条看中文提示词](docs/prompts/zh.md) · [English prompts](docs/prompts/en.md) · [打开离线提示词库](docs/prompts/index.html)

竖屏系列的 60 部画风样片和两部番外均提供中英文提示词，两支混剪可查看对应系列的提示词。做新片选 **生成**，修改现有镜头选 **精修**。想沿用画风另讲一个故事，点 **换主题**。复制改好的提示词到装有 Skill 的 Codex 会话，精修时一并提供原片或工程。

[试改第 51 款「青花龙宫」](https://xpfasd2.github.io/ai-animation-studio/prompts/?lang=zh&mode=polish&id=51)。在 2.67 秒看围巾扣打开、瓷花升起。顺着钴蓝色花芯检查旋转中心，再看白色绣纹有没有紧跟布料的起伏。

在 Skill 目录运行下列命令即可获取提示词。生成视频请使用下方的渲染命令。

```sh
python scripts/brief.py 33 --lang zh
python scripts/brief.py 51 --mode polish --lang zh
python scripts/brief.py 04 --topic "自行车打气筒怎样工作" --lang zh
python scripts/brief.py 04 --topic "自行车打气筒怎样工作" --mode polish --lang zh
```

### 换一个选题

00 至 30 号用于复现冰汽水样片。新主题由 Skill 编写对应的 plan.json 与 scene.py，复用笔触、角色或镜头动作，重新绘制科学机制。可参考[项目接口](skills/pixel-explainer/references/project.md)、[创作指南](skills/pixel-explainer/references/field-guide.md)、[月相示例](skills/pixel-explainer/assets/moon)和[科普画风源码](skills/pixel-explainer/references/styles.md)。

```sh
python scripts/studio.py assets/moon output/moon --speech none
```

可导入逐句 WAV，使用 Windows 本机语音或另装 Kokoro 离线模型。在线配音需显式选择。安装完依赖，内置汽水示例可离线播放和渲染。新题引擎默认提供音乐、音效和字幕，另选语音模式即可加入解说。请仅运行可信的场景代码。

## 三个竖屏系列的制作细节

### 幻境列车 · 20 种魔幻 3D 画风

锅炉上的珐琅叶片旋开，星环、朱梅和青花等二十款浮雕依次登场。机械鸟掠过车头，收翼落在旅人的手套上。第 2.6 秒，看看望远镜里映出的是星环、朱梅还是另一件小物。第 4.2 秒，飞鸟从吊篮旁转弯爬升。每支 5 秒短片都有独立的三维角色、场景、材质、配乐和合成拟音。展厅可切换列车、人物与远景。中英文版分别绘制片名和末镜短句，中段人物特写无字。两版都保留无对白配乐。

[对照 20 种画风](docs/fantasy/styles.jpg) · [魔幻 3D 展厅](https://xpfasd2.github.io/ai-animation-studio/fantasy/?lang=zh)

解压 Skill 后，进入 pixel-explainer 目录执行。已有 Microsoft Edge 时可跳过安装 Chromium 的命令，渲染时加 `--browser edge`。

```sh
python -m pip install -r assets/fantasy/requirements.txt
python -m playwright install chromium
python scripts/brief.py 54 --lang zh --topic "种子的旅行"
python assets/fantasy/render.py output 40 45 54 --draft
python assets/fantasy/render.py output 54 --lang both
```

最后一条命令会在 clean、zh、en 目录分别输出内置的「折纸千鹤」无字版和两种题字版。换题时将新提示词交给 Skill，在工作副本中重画模型、动作与镜头。[3D 指南](skills/pixel-explainer/references/fantasy.md)列出编号和场景源码的对应关系。随附的 Three.js 保留其 [MIT 许可](skills/pixel-explainer/assets/fantasy/three/LICENSE)。

### 奔月计划 · 九种奔向月亮的方式

实践派先动手，完美派反复改图纸。谁先到达月亮？每支短片用 36 秒讲完六次试飞。第 14.8 秒，九种救生翼各自撑开。第 30 秒，支臂外翻，气流掀起图纸。再看旅人怎样在第 33.9 秒跳向月亮。角色全程无对白，动作、原创配乐和拟音带着故事往前走。跟随角色移动的名牌和片尾文字都有中英文版。

[奔月展厅](https://xpfasd2.github.io/ai-animation-studio/night/?lang=zh) · [画风对照图](docs/night/styles.jpg) · [制作指南](skills/pixel-explainer/references/moonbound.md)

### 冰汽水系列 · 科普动画

31 种画风各有两套完整的画面标注、旁白和字幕。开场先看水珠滑过罐标，再从第 10 秒看漫画爆框、青花花瓣和掌机方格怎样引出一颗水分子。第 14 秒对比露点图解。第 26 秒，留意大水滴在雾面上划过时，镜片后面露出的细节。

[同屏对比科普画风](https://xpfasd2.github.io/ai-animation-studio/?lang=zh) · [31 款画风总览](skills/pixel-explainer/references/styles.jpg) · [中文字幕](docs/zh/captions.srt) · [光影番外源码](skills/pixel-explainer/assets/shadow)

离线观看时，下载完整仓库，双击 [docs/watch/index.html](docs/watch/index.html)。保持 docs 目录结构不变，就能播放竖屏影片、切换语言和下载单片。

## 构建与贡献

[重建展厅与检查](CONTRIBUTING.md) · [准备 GitHub 发布](PUBLISH.md) · [来源和使用说明](skills/pixel-explainer/NOTICES.md)

在 Windows 与 Python 3.12 下测试。程序也会查找 Linux 和 macOS 上的字体，替换字体后请检查排版。黏土、沙画、剪纸等材质均为二维程序模拟。旁白由本地 Kokoro 合成。仓库不含模型、第三方可执行文件和字体。发行自己的版本前请阅读 [MIT 许可](LICENSE) 与使用说明。

[↑ 回到作品库](#fantasy)
"""


def readme(lang):
    return (ZH if lang == "zh" else EN).replace("@GALLERY@", gallery(lang))


if __name__ == "__main__":
    save_catalog()
    for language, name in (("en", "README.md"), ("zh", "README.zh-CN.md")):
        (ROOT / name).write_text(readme(language), encoding="utf8")
