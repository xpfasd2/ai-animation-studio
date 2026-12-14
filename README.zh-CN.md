# AI Animation Studio · AI 动画生成工作室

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
| 40 | 星环夜航 | [中文](docs/fantasy/zh/40.mp4) | [EN](docs/fantasy/en/40.mp4) | [提示词](docs/prompts/zh.md#p-40) |
| 41 | 朱墨山水 | [中文](docs/fantasy/zh/41.mp4) | [EN](docs/fantasy/en/41.mp4) | [提示词](docs/prompts/zh.md#p-41) |
| 42 | 极光水晶 | [中文](docs/fantasy/zh/42.mp4) | [EN](docs/fantasy/en/42.mp4) | [提示词](docs/prompts/zh.md#p-42) |
| 43 | 浮梦深海 | [中文](docs/fantasy/zh/43.mp4) | [EN](docs/fantasy/en/43.mp4) | [提示词](docs/prompts/zh.md#p-43) |
| 44 | 几何奇境 | [中文](docs/fantasy/zh/44.mp4) | [EN](docs/fantasy/en/44.mp4) | [提示词](docs/prompts/zh.md#p-44) |
| 45 | 鎏金时隙 | [中文](docs/fantasy/zh/45.mp4) | [EN](docs/fantasy/en/45.mp4) | [提示词](docs/prompts/zh.md#p-45) |
| 46 | 萤火菌森 | [中文](docs/fantasy/zh/46.mp4) | [EN](docs/fantasy/en/46.mp4) | [提示词](docs/prompts/zh.md#p-46) |
| 47 | 云鲸糖境 | [中文](docs/fantasy/zh/47.mp4) | [EN](docs/fantasy/en/47.mp4) | [提示词](docs/prompts/zh.md#p-47) |
| 48 | 灰烬凤歌 | [中文](docs/fantasy/zh/48.mp4) | [EN](docs/fantasy/en/48.mp4) | [提示词](docs/prompts/zh.md#p-48) |
| 49 | 彩窗圣域 | [中文](docs/fantasy/zh/49.mp4) | [EN](docs/fantasy/en/49.mp4) | [提示词](docs/prompts/zh.md#p-49) |
| 50 | 云端藏书阁 | [中文](docs/fantasy/zh/50.mp4) | [EN](docs/fantasy/en/50.mp4) | [提示词](docs/prompts/zh.md#p-50) |
| 51 | 青花龙宫 | [中文](docs/fantasy/zh/51.mp4) | [EN](docs/fantasy/en/51.mp4) | [提示词](docs/prompts/zh.md#p-51) |
| 52 | 霓虹电路 | [中文](docs/fantasy/zh/52.mp4) | [EN](docs/fantasy/en/52.mp4) | [提示词](docs/prompts/zh.md#p-52) |
| 53 | 沙海神殿 | [中文](docs/fantasy/zh/53.mp4) | [EN](docs/fantasy/en/53.mp4) | [提示词](docs/prompts/zh.md#p-53) |
| 54 | 折纸千鹤 | [中文](docs/fantasy/zh/54.mp4) | [EN](docs/fantasy/en/54.mp4) | [提示词](docs/prompts/zh.md#p-54) |
| 55 | 幽灵剧院 | [中文](docs/fantasy/zh/55.mp4) | [EN](docs/fantasy/en/55.mp4) | [提示词](docs/prompts/zh.md#p-55) |
| 56 | 琥珀蜂巢 | [中文](docs/fantasy/zh/56.mp4) | [EN](docs/fantasy/en/56.mp4) | [提示词](docs/prompts/zh.md#p-56) |
| 57 | 月下竹林 | [中文](docs/fantasy/zh/57.mp4) | [EN](docs/fantasy/en/57.mp4) | [提示词](docs/prompts/zh.md#p-57) |
| 58 | 雷霆之巅 | [中文](docs/fantasy/zh/58.mp4) | [EN](docs/fantasy/en/58.mp4) | [提示词](docs/prompts/zh.md#p-58) |
| 59 | 孔雀花国 | [中文](docs/fantasy/zh/59.mp4) | [EN](docs/fantasy/en/59.mp4) | [提示词](docs/prompts/zh.md#p-59) |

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
| 31 | 月夜火柴人 | [中文](docs/night/zh/31.mp4) | [EN](docs/night/en/31.mp4) |
| 32 | 磷光雷达 | [中文](docs/night/zh/32.mp4) | [EN](docs/night/en/32.mp4) |
| 33 | 朱金漆鲤 | [中文](docs/night/zh/33.mp4) | [EN](docs/night/en/33.mp4) |
| 34 | 粉雪绘本 | [中文](docs/night/zh/34.mp4) | [EN](docs/night/en/34.mp4) |
| 35 | 铜版飞艇 | [中文](docs/night/zh/35.mp4) | [EN](docs/night/en/35.mp4) |
| 36 | 航空海报 | [中文](docs/night/zh/36.mp4) | [EN](docs/night/en/36.mp4) |
| 37 | 透视飞鲼 | [中文](docs/night/zh/37.mp4) | [EN](docs/night/en/37.mp4) |
| 38 | 新艺术花庭 | [中文](docs/night/zh/38.mp4) | [EN](docs/night/en/38.mp4) |
| 39 | 星盘列车 | [中文](docs/night/zh/39.mp4) | [EN](docs/night/en/39.mp4) |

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
| 00 | 海滩像素 | [中文](docs/zh/00.mp4) | [EN](docs/en/00.mp4) |
| 01 | 波普漫画 | [中文](docs/zh/01.mp4) | [EN](docs/en/01.mp4) |
| 02 | 水墨山水 | [中文](docs/zh/02.mp4) | [EN](docs/en/02.mp4) |
| 03 | 粉笔黑板 | [中文](docs/zh/03.mp4) | [EN](docs/en/03.mp4) |
| 04 | 工程蓝图 | [中文](docs/zh/04.mp4) | [EN](docs/en/04.mp4) |
| 05 | 赛博霓虹 | [中文](docs/zh/05.mp4) | [EN](docs/en/05.mp4) |
| 06 | 瑞士平面 | [中文](docs/zh/06.mp4) | [EN](docs/en/06.mp4) |
| 07 | 立体剪纸 | [中文](docs/zh/07.mp4) | [EN](docs/en/07.mp4) |
| 08 | 日系赛璐璐 | [中文](docs/zh/08.mp4) | [EN](docs/en/08.mp4) |
| 09 | 金属光影 | [中文](docs/zh/09.mp4) | [EN](docs/en/09.mp4) |
| 10 | 博物图鉴 | [中文](docs/zh/10.mp4) | [EN](docs/en/10.mp4) |
| 11 | 雨巷侦探 | [中文](docs/zh/11.mp4) | [EN](docs/en/11.mp4) |
| 12 | 深海夜潜 | [中文](docs/zh/12.mp4) | [EN](docs/en/12.mp4) |
| 13 | 西部日落 | [中文](docs/zh/13.mp4) | [EN](docs/en/13.mp4) |
| 14 | 彩绘玻璃 | [中文](docs/zh/14.mp4) | [EN](docs/en/14.mp4) |
| 15 | 蓝染刺绣 | [中文](docs/zh/15.mp4) | [EN](docs/en/15.mp4) |
| 16 | 浮世绘浪 | [中文](docs/zh/16.mp4) | [EN](docs/en/16.mp4) |
| 17 | 橡皮管乐队 | [中文](docs/zh/17.mp4) | [EN](docs/en/17.mp4) |
| 18 | 齿轮剧院 | [中文](docs/zh/18.mp4) | [EN](docs/en/18.mp4) |
| 19 | 黏土猫屋 | [中文](docs/zh/19.mp4) | [EN](docs/en/19.mp4) |
| 20 | 超现实梦游 | [中文](docs/zh/20.mp4) | [EN](docs/en/20.mp4) |
| 21 | 灯影奇谈 | [中文](docs/zh/21.mp4) | [EN](docs/en/21.mp4) |
| 22 | 青花瓷境 | [中文](docs/zh/22.mp4) | [EN](docs/en/22.mp4) |
| 23 | 敦煌飞天 | [中文](docs/zh/23.mp4) | [EN](docs/en/23.mp4) |
| 24 | 掌机对战 | [中文](docs/zh/24.mp4) | [EN](docs/en/24.mp4) |
| 25 | 故障电视 | [中文](docs/zh/25.mp4) | [EN](docs/en/25.mp4) |
| 26 | 等距工厂 | [中文](docs/zh/26.mp4) | [EN](docs/en/26.mp4) |
| 27 | 折纸极地 | [中文](docs/zh/27.mp4) | [EN](docs/en/27.mp4) |
| 28 | 怪兽涂鸦 | [中文](docs/zh/28.mp4) | [EN](docs/en/28.mp4) |
| 29 | 流沙幻境 | [中文](docs/zh/29.mp4) | [EN](docs/en/29.mp4) |
| 30 | 夜光菌林 | [中文](docs/zh/30.mp4) | [EN](docs/en/30.mp4) |

## 两个新选题

| 主题 | 中文 | English | 源程序 |
| --- | --- | --- | --- |
| 月相变化 · 9 秒 | [观看](docs/zh/moon.mp4) | [Watch](docs/en/moon.mp4) | [像素天文台](skills/pixel-explainer/assets/moon) |
| 移动的影子 · 10 秒 | [观看](docs/zh/shadow.mp4) | [Watch](docs/en/shadow.mp4) | [复用第 26 款画法](skills/pixel-explainer/assets/shadow) |

## 构建与贡献

[重建展厅与检查](CONTRIBUTING.md) · [准备 GitHub 发布](PUBLISH.md) · [来源和使用说明](skills/pixel-explainer/NOTICES.md)

在 Windows 与 Python 3.12 下测试。程序也会查找 Linux 和 macOS 上的字体，替换字体后请检查排版。黏土、沙画、剪纸等材质均为二维程序模拟。旁白由本地 Kokoro 合成。仓库不含模型、第三方可执行文件和字体。发行自己的版本前请阅读 [MIT 许可](LICENSE) 与使用说明。
