"""Generate the bilingual indexes for the science and Moonbound collections."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "skills/pixel-explainer/assets/styles.json").read_text("utf8"))
MOONBOUND = [
    (31, "月夜火柴人", "Moonlit Sticks"),
    (32, "磷光雷达", "Phosphor Radar"),
    (33, "朱金漆鲤", "Gilded Koi"),
    (34, "粉雪绘本", "Pastel Ascent"),
    (35, "铜版飞艇", "Etched Airship"),
    (36, "航空海报", "Air Rally"),
    (37, "透视飞鲼", "X-Ray Manta"),
    (38, "新艺术花庭", "Art Nouveau"),
    (39, "星盘列车", "Astral Express"),
]


def fantasy_table(lang):
    data = json.loads((ROOT / "skills/pixel-explainer/assets/directions.json").read_text(encoding="utf8"))
    rows = []
    for item in data:
        key = item["id"]
        if not key.isdigit() or not 40 <= int(key) < 60:
            continue
        zh = f"[中文](docs/fantasy/zh/{key}.mp4)"
        en = f"[EN](docs/fantasy/en/{key}.mp4)"
        first, second = (zh, en) if lang == "zh" else (en, zh)
        label = "提示词" if lang == "zh" else "Brief"
        brief = f"[{label}](docs/prompts/{lang}.md#p-{key})"
        rows.append(f"| {key} | {item[lang]} | {first} | {second} | {brief} |")
    return "\n".join(rows)


def moonbound_table(lang):
    rows = []
    for number, zh, en in MOONBOUND:
        left = f"[中文](docs/night/zh/{number}.mp4)"
        right = f"[EN](docs/night/en/{number}.mp4)"
        if lang == "en":
            left, right = right, left
        name = en if lang == "en" else zh
        rows.append(f"| {number} | {name} | {left} | {right} |")
    return "\n".join(rows)


EN = """# AI Animation Studio

**English** · [简体中文](README.zh-CN.md)　|　[Download the skill](https://raw.githubusercontent.com/xpfasd2/ai-animation-studio/main/docs/pixel-explainer.zip) · [Fantasy 3D](#fantasy) · [62 prompt pairs](docs/prompts/en.md) · [Moonbound](#moonbound) · [Science gallery](#gallery) · [MIT](LICENSE)

Generate vertical animations with the **Pixel Explainer** AI skill for Codex, powered by Python and Three.js. Explore **60 styles** across 31 science explainers, 9 Moonbound shorts and 20 fantasy worlds. The English and Chinese editions include **128 videos** with reels and bonus films.

[Watch the 3D films](https://xpfasd2.github.io/ai-animation-studio/fantasy/?lang=en) · [Play Moonbound](https://xpfasd2.github.io/ai-animation-studio/night/?lang=en) · [Compare science styles](https://xpfasd2.github.io/ai-animation-studio/?lang=en) · [Edit a prompt](https://xpfasd2.github.io/ai-animation-studio/prompts/?lang=en&id=51&mode=polish)

<a id="fantasy"></a>
## Fantasy Express · 20 Three.js worlds

[![Twenty travelers in four groups of five](docs/fantasy/preview.webp)](docs/fantasy/styles.jpg)

[Open the 3D gallery locally](docs/fantasy/index.html) · [All 20 styles](docs/fantasy/styles.jpg) · [Scene and sound guide](skills/pixel-explainer/references/fantasy.md) · [Edit a prompt](docs/prompts/index.html)

Follow the mechanical bird from the train to the traveler’s glove. At 2.6 seconds, look inside the telescope for a tiny reflection. The bird banks past the gondola at 4.2 seconds. Each five-second film has its own 3D characters, architecture, materials, score and synthesized effects. Switch between the train, portrait and wide shots in the gallery. The English and Chinese editions localize the opening title and closing line. The close-up stays clear and the score has no dialogue.

<details>
<summary>Watch the 20 films in either language and copy a brief</summary>

| ID | Style | English | 中文 | Prompt |
| --- | --- | --- | --- | --- |
@FANTASY@

</details>

After unpacking the skill, run these commands from the pixel-explainer folder. If you have Microsoft Edge, you can skip the Chromium installation and pass `--browser edge` when rendering.

```sh
python -m pip install -r assets/fantasy/requirements.txt
python -m playwright install chromium
python scripts/brief.py 54 --lang en --topic "The journey of a seed"
python assets/fantasy/render.py output 40 45 54 --draft
python assets/fantasy/render.py output 54 --lang both
```

The last command renders the built-in Paper Cranes scene into clean, zh and en. For a new subject, use the printed brief to redesign the actual models and motion in a working copy. The [3D guide](skills/pixel-explainer/references/fantasy.md) maps each ID to the scene files. The supplied Three.js modules carry their [MIT license](skills/pixel-explainer/assets/fantasy/three/LICENSE).

<a id="moonbound"></a>
## Moonbound · Nine ways to reach the Moon

The Doer starts building. The Perfectionist keeps refining the plans. Who gets there first? Each 36-second film follows six attempts through movement, original music and Foley. Watch the fourth flight at 14.8 seconds. A different canopy catches the rider in each world. Compare the landing with the leap to the Moon at 33.9 seconds. The characters never speak. Their moving name tags and the closing message change with the language.

[![All nine Moonbound styles, from Moonlit Sticks to Astral Express](docs/night/en.webp)](docs/night/en/reel.mp4)

**[Play the English reel](docs/night/en/reel.mp4)** · [中文混剪](docs/night/zh/reel.mp4) · [Style chart](docs/night/styles.jpg) · [Compare films locally](docs/night/index.html) · [Animation guide](skills/pixel-explainer/references/moonbound.md)

| ID | Style | English | 中文 |
| --- | --- | --- | --- |
@MOONBOUND@

## The soda collection · Science in motion

**One can. 31 worlds.** Why do water droplets form on a cold soda can? Follow the same explanation in 31 visual styles, each with its own score and narration in English and Mandarin.

[![Five short excerpts from Shadow Play, Clay Cat, Pixel Beach, Monster Graffiti and Luminous Forest](docs/en.webp)](docs/en/reel.mp4)

**[Play the English reel](docs/en/reel.mp4)** · [中文混剪](docs/zh/reel.mp4) · [Style sheet](skills/pixel-explainer/references/styles.jpg) · [English subtitles](docs/en/captions.srt)

**Interactive gallery.** Open [docs/index.html](docs/index.html) in a local browser after downloading the repository. You can switch languages mid-shot, compare two styles at the same time and download any film. The table below links directly to the MP4 files. If GitHub displays a file preview, use its download button.

## Direct the next shot

[Browse the prompts](docs/prompts/en.md) · [中文提示词](docs/prompts/zh.md) · [Open the offline prompt library](docs/prompts/index.html)

Each of the 62 films has two prompts in each language. Choose **Create** for a new animation or **Polish** to revise an existing shot. In **New topic**, enter a different subject to keep the visual treatment while rewriting the action. Copy the result into Codex with the skill installed. For a revision, include your film or editable project.

[Try polishing the porcelain dragon shot](https://xpfasd2.github.io/ai-animation-studio/prompts/?lang=en&mode=polish&id=51). At 2.5 seconds the traveler follows a porcelain flower. Check that the blue inlay stays inside the petals and the flower clears the eyes. Compare matching frames before and after the adjustment.

From the skill directory, print a brief with the following commands. The rendering commands below produce videos.

```sh
python scripts/brief.py 33 --lang en
python scripts/brief.py 51 --mode polish --lang en
python scripts/brief.py 04 --topic "How a bicycle pump works" --lang en
python scripts/brief.py 04 --topic "How a bicycle pump works" --mode polish --lang en
```

## Try it

1. Download [pixel-explainer.zip](https://raw.githubusercontent.com/xpfasd2/ai-animation-studio/main/docs/pixel-explainer.zip). Unzip the enclosed pixel-explainer folder into `~/.agents/skills/` or the [skill location for your Codex client](https://developers.openai.com/codex/skills/). Check for `pixel-explainer/SKILL.md`. If the folder already exists, back it up first.
2. In the installed folder, use Python 3.12 and the same environment for dependency installation and rendering. A virtual environment is recommended. Install a local CJK font such as Noto Sans CJK SC for Chinese. On Ubuntu, install fonts-noto-cjk, libgl1 and libegl1 for the Skia renderer.
3. Open a fresh Codex session. Try a prompt below, or run the commands yourself.

```sh
python -m pip install -r scripts/requirements.txt
python assets/nightshift/render.py output 31 32 --lang both --jobs 2
python scripts/demo.py output 21 30 --lang both --draft
python scripts/demo.py output 21 30 --lang both --jobs 2
```

The first render creates Moonlit Sticks and Phosphor Radar (36 s, 30 fps). The two demo commands preview and render Shadow Play and Luminous Forest (30 s, 24 fps). Both collections export 1080 × 1920 masters to output/en and output/zh. Use one worker if memory is limited. Local rendering requires no API key.

> $pixel-explainer Compare frames at 23 and 25 seconds in Shadow Play and Luminous Forest. Refine the fog on both lenses. Keep a clear rim and let fine beads form before they join. Render both films with the bundled English narration.

> $pixel-explainer Make a 20-second explainer about why a pencil looks bent in water. Draw the rays crossing the waterline in blueprint style 04. Render English and Mandarin versions with captions and music.

### Make a new subject

Science presets 00–30 reproduce the soda story. For another subject, the skill writes a fresh plan.json and scene.py. Reuse the drawing primitives, then illustrate the mechanism specific to the new question. See the [project interface](skills/pixel-explainer/references/project.md), [field guide](skills/pixel-explainer/references/field-guide.md), [moon phases example](skills/pixel-explainer/assets/moon) and [31 science style sources](skills/pixel-explainer/references/styles.md).

```sh
python scripts/studio.py assets/moon output/moon --speech none
```

Voice options include your own WAV files, installed Windows voices and optional local Kokoro. The online speech backend requires explicit selection. The built-in soda voice tracks work offline once dependencies are installed. For other topics, the studio starts with music, effects and captions unless you choose narration. Run only trusted Python scene files.

## Gallery

31 styles × 2 languages. Every linked film has on-screen labels, a matching voice-over and subtitles. Watch a burst, porcelain petals and pixel steps frame a single molecule at 10 seconds. Compare the dew point diagrams at 14 seconds. At 26 seconds, watch what the sliding drop uncovers in each pair of glasses.

| ID | Style | English | 中文 |
| --- | --- | --- | --- |
"""

ZH = """# AI Animation Studio · AI 动画生成工作室

[English](README.md) · **简体中文**　|　[下载 Skill](https://raw.githubusercontent.com/xpfasd2/ai-animation-studio/main/docs/pixel-explainer.zip) · [魔幻 3D](#fantasy) · [62 组提示词](docs/prompts/zh.md) · [奔月计划](#moonbound) · [科普作品库](#gallery) · [MIT](LICENSE)

用 Codex Skill **Pixel Explainer**、Python 和 Three.js 生成和精修竖屏动画。**60 种画风**涵盖 31 款科普动画、9 款奔月故事和 20 款魔幻 3D 短片。每款都有中英文版，连同混剪和番外共 **128 支视频**。

[在线看魔幻 3D](https://xpfasd2.github.io/ai-animation-studio/fantasy/?lang=zh) · [看奔月计划](https://xpfasd2.github.io/ai-animation-studio/night/?lang=zh) · [对比科普画风](https://xpfasd2.github.io/ai-animation-studio/?lang=zh) · [试用精修提示词](https://xpfasd2.github.io/ai-animation-studio/prompts/?lang=zh&id=51&mode=polish)

<a id="fantasy"></a>
## 幻境列车 · 20 种魔幻 3D 画风

[![四组旅人近景，每组五款](docs/fantasy/preview.webp)](docs/fantasy/styles.jpg)

[打开本地 3D 展厅](docs/fantasy/index.html) · [画风总览](docs/fantasy/styles.jpg) · [场景和声音指南](skills/pixel-explainer/references/fantasy.md) · [改写提示词](docs/prompts/index.html)

机械鸟掠过车头，收翼落在旅人的手套上。第 2.6 秒，看看望远镜里映出的是星环、朱梅还是另一件小物。第 4.2 秒，飞鸟从吊篮旁转弯爬升。每支 5 秒短片都有独立的三维角色、场景、材质、配乐和合成拟音。展厅可切换列车、人物与远景。中英文版分别绘制片名和末镜短句，中段人物特写无字。两版都保留无对白配乐。

<details>
<summary>展开 20 款中英文成片与对应提示词</summary>

| 编号 | 画风 | 中文 | English | 提示词 |
| --- | --- | --- | --- | --- |
@FANTASY@

</details>

解压 Skill 后，进入 pixel-explainer 目录执行。已有 Microsoft Edge 时可跳过安装 Chromium 的命令，渲染时加 `--browser edge`。

```sh
python -m pip install -r assets/fantasy/requirements.txt
python -m playwright install chromium
python scripts/brief.py 54 --lang zh --topic "种子的旅行"
python assets/fantasy/render.py output 40 45 54 --draft
python assets/fantasy/render.py output 54 --lang both
```

最后一条命令会在 clean、zh、en 目录分别输出内置的「折纸千鹤」无字版和两种题字版。换题时将新提示词交给 Skill，在工作副本中重画模型、动作与镜头。[3D 指南](skills/pixel-explainer/references/fantasy.md)列出编号和场景源码的对应关系。随附的 Three.js 保留其 [MIT 许可](skills/pixel-explainer/assets/fantasy/three/LICENSE)。

<a id="moonbound"></a>
## 奔月计划 · 九种奔向月亮的方式

实践派先动手，完美派反复改图纸。谁先到达月亮？每支短片用 36 秒讲完六次试飞。第 14.8 秒，九种救生翼各自撑开。先看旅人怎样屈膝落地，再对比第 33.9 秒跳向月亮的动作。角色全程无对白，动作、原创配乐和拟音带着故事往前走。跟随角色移动的名牌和片尾文字都有中英文版。

[![从月夜火柴人到星盘列车，奔月计划九款画风](docs/night/zh.webp)](docs/night/zh/reel.mp4)

**[播放中文混剪](docs/night/zh/reel.mp4)** · [English reel](docs/night/en/reel.mp4) · [画风对照图](docs/night/styles.jpg) · [本地双片对照](docs/night/index.html) · [制作指南](skills/pixel-explainer/references/moonbound.md)

| 编号 | 画风 | 中文 | English |
| --- | --- | --- | --- |
@MOONBOUND@

## 冰汽水系列 · 科普动画

**一罐汽水，31 个世界。** 冰汽水罐上的水珠从哪里来？同一个问题用 31 种画风讲清楚，每款都有独立配乐和中英文旁白。

[![灯影奇谈、黏土猫屋、海滩像素、怪兽涂鸦与夜光菌林的动画片段](docs/zh.webp)](docs/zh/reel.mp4)

**[播放中文混剪](docs/zh/reel.mp4)** · [English reel](docs/en/reel.mp4) · [31 款画风总览](skills/pixel-explainer/references/styles.jpg) · [中文字幕](docs/zh/captions.srt)

**互动放映室**　下载仓库后，双击 [docs/index.html](docs/index.html)。播放中可以切换语言，还能在同一秒比较两种画风、切换两侧声音和保存单片。下表也可以直接打开 MP4。若 GitHub 只显示文件信息，可点下载按钮观看。

## 找一条提示词，改出下一个镜头

[逐条看中文提示词](docs/prompts/zh.md) · [English prompts](docs/prompts/en.md) · [打开离线提示词库](docs/prompts/index.html)

62 部作品每部都有中英文「生成」和「精修」两条提示词。做新片选 **生成**，修改现有镜头选 **精修**。想沿用画风另讲一个故事，点 **换主题**。复制改好的提示词到装有 Skill 的 Codex 会话，精修时一并提供原片或工程。

[试改第 51 款「青花龙宫」](https://xpfasd2.github.io/ai-animation-studio/prompts/?lang=zh&mode=polish&id=51)。在约 2.5 秒处，旅人的目光跟着一朵瓷花。让花瓣倾斜时，检查钴蓝内瓣是否越出瓷边、花朵是否挡住眼睛，再把修前修后的同一帧并排对照。

在 Skill 目录运行下列命令即可获取提示词。生成视频请使用下方的渲染命令。

```sh
python scripts/brief.py 33 --lang zh
python scripts/brief.py 51 --mode polish --lang zh
python scripts/brief.py 04 --topic "自行车打气筒怎样工作" --lang zh
python scripts/brief.py 04 --topic "自行车打气筒怎样工作" --mode polish --lang zh
```

## 快速上手

1. 下载 [pixel-explainer.zip](https://raw.githubusercontent.com/xpfasd2/ai-animation-studio/main/docs/pixel-explainer.zip)，将里面的 pixel-explainer 目录解压到 `~/.agents/skills/` 或[当前 Codex 客户端的技能目录](https://developers.openai.com/codex/skills/)。检查下一级文件是否为 `pixel-explainer/SKILL.md`。已有同名目录时先备份。
2. 进入安装后的技能文件夹，建议使用 Python 3.12 虚拟环境。安装依赖和渲染时使用同一个解释器。中文需要可用的本地中文字库，例如思源黑体或 Noto Sans CJK SC。Ubuntu 需安装 fonts-noto-cjk、libgl1 和 libegl1。
3. 开一个新的 Codex 会话，试试下方提示词。也可直接运行命令。

```sh
python -m pip install -r scripts/requirements.txt
python assets/nightshift/render.py output 31 32 --lang both --jobs 2
python scripts/demo.py output 21 30 --lang both --draft
python scripts/demo.py output 21 30 --lang both --jobs 2
```

第一条渲染命令生成月夜火柴人和磷光雷达，每支 36 秒、每秒 30 帧。后两条命令预览并渲染灯影奇谈和夜光菌林，每支 30 秒、每秒 24 帧。两个系列的 1080 × 1920 母版都写入 output/zh 和 output/en。内存有限时把 --jobs 改为 1。渲染内置示例无需 API 密钥。

> $pixel-explainer 对比 21 号灯影奇谈和 30 号夜光菌林第 23 秒与第 25 秒的画面。精修镜片起雾的过程，保留清晰的镜框，先出现细雾珠，再逐渐连成一片。用内置中文配音输出两版成片。

> $pixel-explainer 为什么铅笔插进水里看起来会弯？请沿用 04 号工程蓝图的画法，画出光线经过水面时的路径，做成 20 秒中英文双语短片，配字幕和音乐。

### 换一个选题

00 至 30 号用于复现冰汽水样片。新主题由 Skill 编写对应的 plan.json 与 scene.py，复用笔触、角色或镜头动作，重新绘制科学机制。可参考[项目接口](skills/pixel-explainer/references/project.md)、[创作指南](skills/pixel-explainer/references/field-guide.md)、[月相示例](skills/pixel-explainer/assets/moon)和[科普画风源码](skills/pixel-explainer/references/styles.md)。

```sh
python scripts/studio.py assets/moon output/moon --speech none
```

可导入逐句 WAV，使用 Windows 本机语音或另装 Kokoro 离线模型。在线配音需显式选择。安装完依赖，内置汽水示例可离线播放和渲染。新题引擎默认提供音乐、音效和字幕，另选语音模式即可加入解说。请仅运行可信的场景代码。

<a id="gallery"></a>
## 双语作品库

31 种画风各有两套完整的画面标注、旁白和字幕。从第 10 秒看漫画爆框、青花花瓣和掌机方格怎样引出一颗水分子。第 14 秒对比露点图解。第 26 秒，留意大水滴在雾面上划过时，镜片后面露出的细节。

| 编号 | 画风 | 中文 | English |
| --- | --- | --- | --- |
"""

for lang, content in [("en", EN), ("zh", ZH)]:
    content = content.replace("@FANTASY@", fantasy_table(lang))
    content = content.replace("@MOONBOUND@", moonbound_table(lang))
    for row in CATALOG:
        i = row["id"]
        zh = f"[中文](docs/zh/{i}.mp4)"
        en = f"[EN](docs/en/{i}.mp4)"
        links = (en + " | " + zh) if lang == "en" else (zh + " | " + en)
        content += f"| {i} | {row[lang]} | {links} |\n"
    content += (
        """
## Two more subjects

| Study | English | 中文 | Project |
| --- | --- | --- | --- |
| Lunar phases · 9 s | [Watch](docs/en/moon.mp4) | [观看](docs/zh/moon.mp4) | [Pixel sky](skills/pixel-explainer/assets/moon) |
| Moving shadows · 10 s | [Watch](docs/en/shadow.mp4) | [观看](docs/zh/shadow.mp4) | [Reuse style 26](skills/pixel-explainer/assets/shadow) |

## Build and contribute

[Rebuild the gallery and run checks](CONTRIBUTING.md) · [Prepare a GitHub release](PUBLISH.md) · [Credits and usage notes](skills/pixel-explainer/NOTICES.md)

Tested on Windows with Python 3.12. The portable font resolver also looks for Linux and macOS fonts. Different fonts may change text spacing. The artwork simulates materials such as clay, sand and cut paper in 2D. Narration uses offline Kokoro inference. Models, third-party binaries and fonts are separate from this repository. See the [MIT license](LICENSE) and the usage notes before distributing your own versions.
"""
        if lang == "en"
        else """
## 两个新选题

| 主题 | 中文 | English | 源程序 |
| --- | --- | --- | --- |
| 月相变化 · 9 秒 | [观看](docs/zh/moon.mp4) | [Watch](docs/en/moon.mp4) | [像素天文台](skills/pixel-explainer/assets/moon) |
| 移动的影子 · 10 秒 | [观看](docs/zh/shadow.mp4) | [Watch](docs/en/shadow.mp4) | [复用第 26 款画法](skills/pixel-explainer/assets/shadow) |

## 构建与贡献

[重建展厅与检查](CONTRIBUTING.md) · [准备 GitHub 发布](PUBLISH.md) · [来源和使用说明](skills/pixel-explainer/NOTICES.md)

在 Windows 与 Python 3.12 下测试。程序也会查找 Linux 和 macOS 上的字体，替换字体后请检查排版。黏土、沙画、剪纸等材质均为二维程序模拟。旁白由本地 Kokoro 合成。仓库不含模型、第三方可执行文件和字体。发行自己的版本前请阅读 [MIT 许可](LICENSE) 与使用说明。
"""
    )
    (ROOT / ("README.md" if lang == "en" else "README.zh-CN.md")).write_text(content, encoding="utf8")
