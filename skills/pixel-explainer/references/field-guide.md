# Science animation field guide · 科普动画创作指南

[English](#english) · [简体中文](#chinese)

## English

### Draft the last frame first

Write the answer a viewer should be able to give after one silent viewing. For the [cold can](../assets/soda/en.json), try “Water in the air formed drops on the outside.” Draw that frame. Then remove the answer and leave a clue in the opening shot, such as the intact pull tab. If a viewer thinks the drink leaked, fix the path of the water before adding more words.

| Time | What to draw | What the viewer can infer |
| --- | --- | --- |
| 0–7.5 s | Show a sealed wet can, then two identical cans in the same room. Change only the temperature. | Which one gets wet? |
| 7.5–14 s | Zoom into a nick in the paint. Keep the drink on the left and the air on the right. Use a key for invisible vapor. | The metal separates two regions. |
| 14–23 s | Track the surface temperature past the example dew point. Grow drops on the air side and let two merge. | The vapor supplies the water. |
| 23–30 s | Show cold lenses in warm, humid air. Cut back to the same nick and a bead rolling past it. | The same explanation works for a second object. |

**Check the claim.** Keep a note for each factual claim with a direct source, the conditions it covers, and the action it supports. The [USGS examples](https://www.usgs.gov/water-science-school/science/condensation-and-water-cycle) connect condensation to everyday objects. Use the [National Weather Service explanation](https://www.weather.gov/source/zhu/ZHU_Training_Page/definitions/dry_wet_bulb_definition/dry_wet_bulb.html) to check the distinction between surface temperature and dew point. Label 18°C as an example. Try a dry-air counterexample with the dew point below the surface temperature. The animation should then keep the can dry.

**Choose the right scale.** Follow one object across the cut. A stairwell echo needs a floor plan and a delayed return path. A towel absorbing a spill needs a close-up of gaps between fibers. For a product comparison, ask for a section drawing, test conditions and measured values before naming a model. If those are missing, demonstrate a generic mechanism and leave out performance numbers.

### Four prompts to adapt

Replace the bracketed fields. Each prompt can also run on its own.

**1 · Art direction**

> Use $pixel-explainer as a science animator for [audience]. Explain [question] in [style]. Give me a one-sentence answer, an opening clue, a recurring visual anchor and a key for any invisible quantities. Sketch the first, closest and final frames in words. Identify one visual choice that could teach the wrong mechanism and replace it.

**2 · Topic selection**

> Pitch six short experiments about [theme] using [available objects]. For each give a question, a variable to change, a condition to hold fixed and a visible result. Rank the two clearest silent demonstrations. For each finalist find a direct supporting source and describe a case where the expected result changes. Flag any missing evidence.

**3 · Script and timing**

> Turn [question and evidence] into a [duration]-second vertical animation. Draft a shot table with time, action, narration, labels and the fact each shot demonstrates. Keep the camera oriented during the close-up. Write English and Simplified Chinese versions with matching shot IDs and durations. Read both aloud, shorten crowded lines, check the total and save plan.json in Chinese and en.json in English.

**4 · Render and review**

> Use $pixel-explainer to produce [topic] in style [number or description] from [approved brief]. Create a new scene.py for the mechanism. Preview both languages, localize all on-screen text, check particle paths and leave room for two subtitle lines. Render separate English and Chinese MP4s with narration and SRT files. Inspect the opening, the crucial transition and the last frame, listen to both mixes and report any unresolved issues.

<a id="chinese"></a>

## 简体中文

### 先画观众看完能回答的那一帧

以[冰汽水](../assets/soda/plan.json)为例，观众静音看完，能说出「空气里的水蒸气在罐外凝成水珠」就够了。先画出这滴水从哪来，再把答案藏回开头，只留完好的拉环作线索。如果观众以为汽水漏了，先改水滴的运动方向。

| 时间 | 画面动作 | 观众能看出什么 |
| --- | --- | --- |
| 0–7.5 秒 | 先见密封罐上的水珠，再把两罐相同的汽水并排放在同一间屋里，只改变温度。 | 哪罐会湿？ |
| 7.5–14 秒 | 对准一处漆面缺口推进。左边始终是饮料，右边是空气。用图例说明粒子代表看不见的水蒸气。 | 金属壁把两侧隔开了。 |
| 14–23 秒 | 罐壁温度降到示例露点以下。空气一侧冒出小水滴，两滴合成一滴。 | 水来自罐外的水蒸气。 |
| 23–30 秒 | 冷镜片遇到暖湿空气，再切回开场的漆面缺口，一滴水从旁滑过。 | 换个物体也能用同一原理解释。 |

**逐条核对事实。** 每条结论记下直接来源、适用条件及对应的画面动作。可用[美国地质调查局的日常实例](https://www.usgs.gov/water-science-school/science/condensation-and-water-cycle)核对凝结场景，用[美国国家气象局的露点说明](https://www.weather.gov/source/zhu/ZHU_Training_Page/definitions/dry_wet_bulb_definition/dry_wet_bulb.html)区分罐壁温度和空气露点。画面上的 18°C 要标为示例。再试一个反例，空气干燥到露点低于罐壁温度时，原本干燥的罐壁应该保持干燥。

**选能看清机制的尺度。** 转场前后留住同一个参照物。讲楼梯间的回声，可以俯看楼层平面，画出声音折返的路径和延迟。讲毛巾吸水，可以跟着一滴水钻进纤维间隙。做具体产品对比前，先索取剖面图、测试条件和实测值。资料不足时画通用原理，省去型号和性能数字。

### 四条可直接改写的提示词

替换方括号内的内容即可，各条也可以单独使用。

**1 · 角色与美术设定**

> 请用 $pixel-explainer 担任面向[观众]的科普动画导演，以[画风]解释[问题]。写出一句话答案、开场线索、贯穿镜头的参照物，以及不可见物理量的图例。用文字描述首帧、最近的特写和尾帧。找出一个容易让人误会原理的画法，并给出改法。

**2 · 选题**

> 围绕[主题]，利用[手头物品]设计六个短实验。每个写明问题、改变的变量、保持不变的条件和看得见的结果。选出静音也最容易看懂的两个，按清晰度排序。分别找一条直接支持原理的来源，再举一个结果会改变的情形。标出尚未核实的部分。

**3 · 脚本与时间轴**

> 把[问题和证据]写成[时长]秒的竖屏动画。分镜表包含起止时间、动作、旁白、标注和该镜头能说明的事实。切入特写时保持画面方向一致。写出简体中文和英文两版，镜头编号与时长对齐。分别试读，精简说不完的句子，核对总时长。中文存为 plan.json，英文存为 en.json。

**4 · 制作与验收**

> 用 $pixel-explainer 按[确认过的方案]制作[选题]，画风选[编号或描述]。为这个原理新写 scene.py。中英文分别预览，翻译所有画内文字，检查粒子运动路径，预留两行字幕位置。分别输出含旁白的英文和中文 MP4，并附对应的 SRT。检查开头、关键转折与尾帧，抽听两版混音，列出还有哪些问题。
