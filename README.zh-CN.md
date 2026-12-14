# Pixel Explainer · 科普动画片场

[English](README.md) · **简体中文**　|　[下载 Skill](docs/pixel-explainer.zip) · [62 支完整视频](#gallery) · [MIT](LICENSE)

**一罐汽水，31 个世界。** 用 Python 把一个科学问题做成竖屏动画。这个 Codex Skill 从脚本、分镜和程序绘图，一直做到旁白、音乐、字幕和 MP4。这里用 31 种画风讲同一个故事，每种都有中文版和英文版。

[![灯影奇谈、黏土猫屋、海滩像素、怪兽涂鸦与夜光菌林的动画片段](docs/zh.webp)](docs/zh/reel.mp4)

**[播放中文混剪](docs/zh/reel.mp4)** · [English reel](docs/en/reel.mp4) · [31 款画风总览](skills/pixel-explainer/references/styles.jpg) · [中文字幕](docs/zh/captions.srt)

**互动放映室**　下载仓库后，双击 [docs/index.html](docs/index.html)。播放中可以切换语言，还能在同一秒比较两种画风、切换两侧声音和保存单片。下表也可以直接打开 MP4。若 GitHub 只显示文件信息，可点下载按钮观看。

## 快速上手

1. 下载 [pixel-explainer.zip](docs/pixel-explainer.zip)，将里面的 pixel-explainer 目录解压到 `~/.agents/skills/` 或[当前 Codex 客户端的技能目录](https://developers.openai.com/codex/skills/)。检查下一级文件是否为 `pixel-explainer/SKILL.md`。已有同名目录时先备份。
2. 进入安装后的技能文件夹，建议使用 Python 3.12 虚拟环境。安装依赖和渲染时使用同一个解释器。中文需要可用的本地中文字库，例如思源黑体或 Noto Sans CJK SC。
3. 开一个新的 Codex 会话，试试下方提示词。也可直接运行命令。

```sh
python -m pip install -r scripts/requirements.txt
python scripts/demo.py output 21 30 --lang both --draft
python scripts/demo.py output 21 30 --lang both --jobs 2
```

两条命令依次生成分镜和成片，在 output/zh 和 output/en 中各得到一版灯影奇谈、一版夜光菌林。每支 30 秒，1080 × 1920，24 帧。内存有限时把 --jobs 改为 1。渲染内置示例无需 API 密钥。展示页视频为 720p，源程序可以重做 1080p 母版。

> $pixel-explainer 用 21 号灯影奇谈和 30 号夜光菌林各做一版冰汽水动画，使用内置中文配音，比较眼镜起雾的镜头。

> $pixel-explainer 为什么铅笔插进水里看起来会弯？请沿用 04 号工程蓝图的画法，画出光线经过水面时的路径，做成 20 秒中英文双语短片，配字幕和音乐。

### 换一个选题

编号命令用于复现冰汽水样片。新主题由 Skill 编写对应的 plan.json 与 scene.py，复用笔触、角色或镜头动作，重新绘制科学机制。可参考[项目接口](skills/pixel-explainer/references/project.md)、[创作指南](skills/pixel-explainer/references/field-guide.md)、[月相示例](skills/pixel-explainer/assets/moon)和[全部画风源码](skills/pixel-explainer/references/styles.md)。

```sh
python scripts/studio.py assets/moon output/moon --speech none
```

可导入逐句 WAV，使用 Windows 本机语音或另装 Kokoro 离线模型。在线配音需显式选择。安装完依赖，内置汽水示例可离线播放和渲染。新题引擎默认提供音乐、音效和字幕，另选语音模式即可加入解说。请仅运行可信的场景代码。

<a id="gallery"></a>
## 双语作品库

31 种画风各有两套完整的画面标注、旁白和字幕。第 14 秒适合比较露点图解，第 23 秒可以看不同角色戴上起雾的眼镜。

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
