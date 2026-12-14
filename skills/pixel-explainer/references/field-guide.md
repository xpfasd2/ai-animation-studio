# Science animation field guide · 科普动画创作指南

[English](#english) · [简体中文](#chinese)

For styles 01–30, inspect 10.13 s for the [aperture](../scripts/finishing.py), then 10.39, 11.58 and 13.75 s for the [molecule](../assets/stylebook/vapor.py) entering, settling and leaving the close-up. Check both languages. Leave space for longer labels when scaling the subject. In style 00, inspect the liquid bridge on the outside wall at 21.4 s.

01–30 号先看 10.13 秒的[转场轮廓](../scripts/finishing.py)，再对照 10.39、11.58、13.75 秒[分子特写](../assets/stylebook/vapor.py)的进场、回稳与退出。中英文都要看，放大主体时给较长的标签留出空间。00 号重点检查 21.4 秒罐外的液桥。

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

### Direct a five-second 3D study

> Use $pixel-explainer to reinterpret [new subject] in the visual language of [40–59]. Identify one feature of its silhouette, one light response and one secondary motion. Follow a moving object, cut to a reaction, then pull back to reveal something that changes the reading of the first shot. Rebuild the models and score. Keep foreground movement faster than distant landmarks, preserve eye contact through the close-up and clear both text overlays from the face. Make the clean and two titled edits.

Use [the fantasy guide](fantasy.md) to find the scene files. For topic transfer, try `python scripts/brief.py 54 --lang en --topic "The journey of a seed"`.

### Six prompts to adapt

Pick a visual treatment with `python scripts/brief.py 22 --lang en`. The brief includes art direction, timing and delivery. Run commands from the skill folder. Add `--topic "How windows fog up"` for a subject-independent art brief focused on the new question. A different subject needs its own scene code.

**1 · Art direction**

> Use $pixel-explainer for [audience] and [question]. Draw one situation that contains a clue. Give the main subject a clear silhouette, a fixed contact point, a light source and one material detail that changes with motion. Plan a phone-size crop. Explain what to simplify if the clue becomes hard to see.

**2 · Topic selection**

> Suggest six short experiments about [theme] using [objects]. For each, name the one change, the constant conditions and a visible result. Choose the two clearest with sound off. Give a reliable source for each claim and flag conditions that could reverse the result.

**3 · Shot timing**

> Turn [question and evidence] into a [duration]-second film. Write shot IDs, time spans, framing, actions, narration and labels in plan.json and en.json. Match each cut on a shape or motion. Give the audience one beat to see the result before naming it. Fit both recordings to the same cuts by shortening crowded lines.

**4 · Render and review**

> Use $pixel-explainer to build [subject] in style [ID]. Draw the mechanism in a new scene.py. Render both storyboards, then two vertical MP4s with local narration and SRT. Check the first frame, scale change, contact and final frame at phone width. Read every label and listen for music masking a word. Return both films and the editable source.

**5 · Refine a shot**

> Polish [scene and time] while preserving the cut and soundtrack. Keep the old render. Track one point on the object through its approach, contact and recovery. Stabilize outlines and texture, separate highlights from geometry, and time any trailing motion to the impact. Show a matched before and after crop and state which defect the edit fixes.

**6 · Dialogue-free performance**

> Use $pixel-explainer to develop [character and goal] in style [31–39]. Show intent with the eyes before moving the body. Anticipate the leap, keep the rider on the seat through the turn and delay loose fabric by a beat. Keep the observer’s gaze connected. Use original musical accents. Render Chinese and English nameplates and endings. Review the jump and arrival one frame at a time.

### How to check the finish

Run `python scripts/brief.py 51 --mode polish --lang en` to start with the porcelain dragon. Around 2.5 s, check the turning flower at its steepest angle. Look for blue inlay outside the rim or a petal crossing the eye. Correct the mesh placement or motion path in scene coordinates, then compare the approach, closest point and release at the same frame numbers. Try `--topic "The journey of a seed"` to carry the composition to a different subject.

For a set of films, pair each output with its original by collection, ID and language. Check the transitions and the point of contact before reviewing the reel. A new file hash alone cannot tell you that the motion improved.

Compare the same times and framing at full size and at 360 pixels wide. Check a still for readability and a short loop for jitter. Record each issue with a time, visible cause and remedy.

- On the can, lock the artwork to the metal while reflections move. A bead stays outside, makes contact, merges and only then slides. Use a drop by the gauge to distinguish dew from freezing.
- Match the detail at 9.9–10.3 seconds and the lenses at 22.9–23.3 seconds. Look for broken paths, flashes and overlapping labels. Inspect the English line wraps separately.
- In Moonbound, inspect the leap at 11.68 seconds, the fifth launch at 19.5 and the landing near 34.5. Watch the seat, feet, headwear and nameplates. In the bonus films, check the illuminated hemisphere or the shadow tip against its construction line.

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

### 设计五秒魔幻 3D 试片

> 用 $pixel-explainer 的[40 至 59 号画风]为[新主题]创作短片。选出这款画风最有辨识度的剪影、材质受光和次级动作各一处。跟拍一个移动物体，切近看反应，拉远时揭示一件能让观众重新理解开场的事。重做三维模型和配乐。近景移动快于远处地标，特写时视线要连贯，题字避开角色脸部。交付无字版与中英文题字版。

参考[魔幻 3D 指南](fantasy.md)定位源文件。换题示例为 `python scripts/brief.py 54 --lang zh --topic "种子的旅行"`。

### 六条可直接改写的提示词

在 Skill 根目录运行 `python scripts/brief.py 22 --lang zh`，可以得到青花瓷境的构图、动作、节奏和交付要求。加上 `--topic "玻璃窗为什么起雾"` 即可换题，保留青花的笔触、光感和留白。再为新题材另画场景。

**1 · 角色与美术设定**

> 请用 $pixel-explainer 为[观众]解释[问题]。先画一个藏着线索的生活场景。写清主角的剪影、接触点、主光方向，以及一处会随动作变化的材质细节。缩到手机宽度，若看不清线索，指出先减掉哪一层背景。

**2 · 选题**

> 围绕[主题]，用[手头物品]设计六个短实验。逐项说明只改变什么、哪些条件不变、观众能看见什么。选出静音时最清楚的两个，给出能支撑结论的来源和可能改变结果的条件。

**3 · 脚本与时间轴**

> 把[问题和证据]写成[时长]秒的动画。分镜列出镜头编号、时间、景别、动作、旁白和标注。沿同一形状或动作切入近景，先让观众看到变化，再说出名称。压缩读不完的句子，两种语言共用切点，分别写入 plan.json 和 en.json。

**4 · 制作与验收**

> 用 $pixel-explainer 按[画风编号]制作[主题]。在新的 scene.py 中画出原理。先看双语分镜，再输出有对应旁白、字幕和 SRT 的中英文竖屏成片。缩到手机宽度核对首帧、转场、接触瞬间与片尾。逐一读出标注，听配乐是否盖住人声。交付两版视频和源码。

**5 · 精修现有镜头**

> 请精修[片段和秒数]，保留原版、切点与配乐。选一个接触点，逐帧跟踪靠近、接触、回弹。固定轮廓和纹理，让材质高光独立移动，挂件和衣角延迟跟随。用相同时间、相同裁切展示修改前后，指出具体修复的问题。

**6 · 无对白角色表演**

> 用 $pixel-explainer 的[31 至 39 号画风]表现[角色和目标]。视线先动，身体再跟上。起跳前压低重心，转弯时乘客稳坐，衣摆晚一拍收住。让旁观者的眼神追随主角，原创配乐在落点回应。分别绘制中英文名牌与片尾，逐帧核对离地和抵达。

### 精修时怎样验收

用 `python scripts/brief.py 51 --mode polish --lang zh` 取出「青花龙宫」的精修提示词。在约 2.5 秒处找到花朵倾斜角度最大的一帧。若蓝色内瓣越过瓷边，检查网格位置。若花瓣挡眼，调整轨迹。取接近、最近、离开三个时刻，按相同帧号比对。换成自己的主题时可以加 `--topic "种子的旅行"`。

批量修改时，按系列、编号和语种匹配前后版本。逐片检查转场和接触点，再看混剪。文件哈希只说明版本有变化，判断动作是否自然仍要按原速回放。

在同一时刻、同一景别对比原版与新版。原尺寸看接缝，缩到 360 像素宽看信息层次。静帧检查文字，连续播放检查抖动。记录问题出现的时间、原因和改法。

- 罐身图案贴住金属面，高光可独立移动。罐外水珠先接触，再合并、下滑。温标旁用水滴表达凝结，避免误读为结冰。
- 比较 9.9 至 10.3 秒的微观切换和 22.9 至 23.3 秒的镜片转场。检查轨迹是否中断、画面是否闪白、字幕是否挡住关键动作，另查英文换行。
- 奔月短片查看 11.68 秒起跳、19.5 秒第五次试飞和 34.5 秒附近的抵达。核对座位、脚底、帽饰和名牌。番外分别核对月球受光面与影尖落点。

## Condensation on glass · 镜片水痕

For the can examples, compare 24.9, 25.4 and 26.4 seconds. In styles 01–30 the right lens has a clear trail. Sample the actual image below the fog through a lens mask in [condensate.py](../assets/stylebook/condensate.py). The pixel beach version staggers both lenses in [scene.py](../assets/soda/scene.py).

对照第 24.9、25.4 和 26.4 秒。01–30 号右侧水滴划出一条清晰水痕。把镜框、雾珠和露出的底图分层核对，检查镜框边缘是否断裂。00 号先看左侧，再看右侧的海面。换主题时，选取原片中能说明变化的三个时刻。
