# Moonbound · 奔月计划

Follow the spring plunger in [ratchet.py](../assets/nightshift/ratchet.py) at 25.2, 26.2 and 27.2 s. Check the hammer contact before the gear turns. The crank pin should remain on the connecting rod as the camera moves.

在 25.2、26.2、27.2 秒看锤头和弹簧压头接触，再看棘轮转动。镜头推近时检查偏心销和连杆是否扣紧，反向齿轮是否按锤击节奏停稳。

In [salvage.py](../assets/nightshift/salvage.py) the loose part breaks free at 5.52 s. Track it through the catch (6.56 s), release (7.18 s) and fit (7.60 s). Verify that the elbow yields under its weight and that the part follows the vehicle once attached.

从 5.52 秒零件脱落开始，跟到 6.56 秒接住、7.18 秒抛回、7.60 秒装好。逐帧看手肘有没有随重量下沉，掌心和零件有没有错位，装好后零件有没有跟着飞行器移动。

Follow the final departure in [sendoff.py](../assets/nightshift/sendoff.py). Step through 29.9, 30.45 and 31.2 s. Check the hinge on each support before the sheets lift. Keep the rider balanced as the person on the right shields their face and reaches for the drawings.

在 [sendoff.py](../assets/nightshift/sendoff.py) 检查第六次起飞。对照 29.9、30.45 和 31.2 秒，先看支臂是否绕固定铰点打开，再看图纸是否随气流逐张飞起。旅人要稳住身体，右侧角色先护脸再伸手追纸。

In [courier.py](../assets/nightshift/courier.py), the companion speeds up with each launch. Check the far pass against the lunar mask at full resolution. It clears the scene by 33.56 s. Step through 33.9–34.5 s to check seat release, foot contact and the final balance before the wave.

[courier.py](../assets/nightshift/courier.py) 让绕月的小物随起飞加速。按原尺寸检查月缘对远侧轮廓的遮挡。小物在 33.56 秒前退出。逐帧回看 33.9–34.5 秒的离座和落脚，确认站稳再举手。

Use `python scripts/brief.py 33 --lang en` from the skill root to print the Gilded Koi brief. [flourish.py](../assets/nightshift/flourish.py) draws the takeoff accents and arrival motifs. Review character contact before adding these details.

可用 `python scripts/brief.py 33 --lang zh` 获取朱金漆鲤的分镜提示词。调试登乘和落地时先看接触点，再单独调整起飞、抵达时的装饰动作。

Nine 36-second vertical films follow two characters through six attempts. The Doer builds, tests and tries again. The Perfectionist keeps working on a single design. Match cuts, synchronized sound effects and a common clock make it possible to compare styles at the same instant.

一边做、一边改的实践派，在第六次试飞时终于抵达。完美派还在修改第一份设计。九支影片沿用同一时间轴，分别重绘角色、载具、景别、运动轨迹和环境。中文版与英文版分别使用跟随角色的名牌和收尾文字。两种语言共用每部短片自己的原创器乐与音效，全程无对白。

![Moonbound contact sheet · 九种新画风](moonbound.jpg)

| ID | 画风 | Style | Motion cue · 动作设计 |
|---|---|---|---|
| 31 | 月夜火柴人 | Moonlit Sticks | A white figure rides a red-tipped rocket over the harbor · 坐上火箭，越过港口 |
| 32 | 磷光雷达 | Phosphor Radar | A wireframe pilot steers a rotorcraft through the radar sweep · 线框机器人在雷达扫线间穿梭 |
| 33 | 朱金漆鲤 | Gilded Koi | A jade rabbit rides a gilded lantern fish over a festival · 玉兔骑上金线勾勒的鲤鱼灯 |
| 34 | 粉雪绘本 | Pastel Ascent | Snow explorers steer a balloon past a rainbow · 雪地小人乘气球越过彩虹 |
| 35 | 铜版飞艇 | Etched Airship | A top-hatted pilot rises through crosshatched clouds · 礼帽飞行员穿过排线刻出的云层 |
| 36 | 航空海报 | Air Rally | A biplane banks into diagonal bands of color · 双翼机沿着斜向色块盘旋 |
| 37 | 透视飞鲼 | X-Ray Manta | A skeleton diver and translucent ray trace a ribbon of bubbles · 透明飞鲼带着潜水员穿过气泡 |
| 38 | 新艺术花庭 | Art Nouveau | A winged rider follows flowering vines through a gilded arch · 花精灵乘花藤穿过金色拱门 |
| 39 | 星盘列车 | Astral Express | A conductor lays a bent track across a rotating astrolabe · 列车长沿旋转星盘铺轨向上 |

## Render · 渲染

Run from the installed skill directory. Choose a new output folder. These commands use local fonts and synthesize sound offline. Use Python 3.12 with a CJK-capable font such as Noto Sans CJK SC for Chinese.

从安装后的 Skill 根目录执行。下面依次为安装依赖、导出两种风格的十格分镜、渲染单片、渲染全部九款。使用新的输出目录。省略编号会输出全套。中文字体可通过环境变量 PIXEL_FONT 指定。

```sh
python -m pip install -r scripts/requirements.txt
python assets/nightshift/render.py boards 31 38 --lang both --draft
python assets/nightshift/render.py out 33 --lang zh
python assets/nightshift/render.py collection --lang both --jobs 2
```

- Each MP4 is 1080 × 1920, 30 fps, H.264 with AAC stereo. Files go to `collection/zh/31.mp4` through `39.mp4` and their English counterparts in `collection/en`. Both languages share the same moving scene and score. Increase jobs only if the machine has enough memory and CPU time.
- 每支 1080 帧，竖屏 9∶16。加 `--covers` 只输出封面。加 `--music PATH` 可复用该目录中同编号的 36 秒 WAV 文件，缺少的曲目会重新合成。默认音乐写入输出目录下的 scores 文件夹。
- Review the leap at 11.68 s, the fifth trial at 19.50 s, the last takeoff at 30 s and the arrival at 34.50 s. Check the eyes, hat, moving label and trajectory at the same instant in both languages. The right-hand character stays on the ground.
- 双语展厅和混剪在完整仓库中生成。所有高清母版就绪后，回到仓库根目录运行 `python tools/night.py collection --jobs 2`，把 collection 替换为母版目录的实际路径。该命令会更新仓库展示视频与校验记录。

## Create another visual language · 创作新画风

Start with a copy in a project directory. Keep the entry point and its adjacent modules together. Use [story.py](../assets/nightshift/story.py) for shot timing, trajectories and staging. [actors.py](../assets/nightshift/actors.py) controls poses, joints, costumes and heads. [flyers.py](../assets/nightshift/flyers.py) and [detailing.py](../assets/nightshift/detailing.py) draw the craft and moving fittings. The coordinate space is 540 by 960, with deck level at y = 672. Preserve the rider's seat and the head position returned by the pose function.

换题时，先画出人物、道具和核心动作，再检查静帧能否辨认画风。可在工作副本中替换一套编号的绘制逻辑。[world.py](../assets/nightshift/world.py) 绘制场景与目标，[dock.py](../assets/nightshift/dock.py) 绘制平台和天气，[arts.py](../assets/nightshift/arts.py) 处理装饰、纹理与构图，[ink.py](../assets/nightshift/ink.py) 提供画笔与颜色。最后在 [render.py](../assets/nightshift/render.py) 修改两种语言的片名、名牌及片尾，检查缩小后仍然可读。自定义角色若有很高的耳朵或帽子，给名牌预留空间。

[beats.py](../assets/nightshift/beats.py) synthesizes all the music and effects with NumPy. If the timing changes, keep the launch and impact cues in sync with the story. The built-in six launches occur at 2, 5, 8, 12.5, 19.5 and 30 seconds. No external samples or reference movie are needed.

## Fourth flight · 第四次试飞

Inspect [canopy.py](../assets/nightshift/canopy.py) at 14.50, 14.80 and 15.18 seconds. Track both hands to the handles and the canopy seams to the fabric. On touchdown, the knees bend before the lines go slack.

在第 14.50、14.80 和 15.18 秒查看抓绳、张伞和落地。把吊环和手掌放在同一坐标系里，确认徽章随伞面转动，双脚触地后再松绳。
