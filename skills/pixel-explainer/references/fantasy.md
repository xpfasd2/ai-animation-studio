# Fantasy Express · 幻境列车

Watch the bird land and the two doors of the [scarf clasp](../assets/fantasy/vol1/locket.js) open. Compare 1.96, 2.37 and 2.67 s. During the lift, the pin stays centered and the embroidery follows the fabric. Check that the hands, bird and face remain clear.

在 1.96、2.37、2.67 秒依次检查机械鸟落掌、双扇扣打开、微雕升起。看主轴是否偏移，围巾绣线是否跟着布面弯曲，双扇扣不能遮住手套、飞鸟和面部。

Inspect the wide shot at 3.62, 4.13 and 4.67 s. [airsails.js](../assets/fantasy/vol1/airsails.js) attaches articulated wings to the gondola. Check hinge contact, delayed motion toward the tips, cable clearance and the outline against the scenery as the camera pulls back.

在 3.62、4.13 和 4.67 秒看吊篮展翼。检查翼根铰链是否扣紧，翼尖是否稍后跟上，拉远时翼片是否穿过吊索或被背景吞没。用 `python scripts/brief.py 51 --mode shot --lang zh` 查看青花翼的检查要点。

Watch the side of the boiler at 0.3, 0.85 and 1.43 s. In [escapement.js](../assets/fantasy/vol1/escapement.js), the gears open an enamel iris to reveal one miniature per world. Check that the teeth turn in opposite directions, that the relief clears the rim and that the valve below follows the wheel crank.

在 0.3、0.85 和 1.43 秒观察锅炉侧面的机械窗。[escapement.js](../assets/fantasy/vol1/escapement.js) 控制齿轮、珐琅叶片与二十款微缩浮雕。检查齿轮反向转动、浮雕升起时避开窗沿，下方的滑阀跟着车轮曲柄往复运动。

**20 worlds · 5 seconds · 1080 × 1920 · 30 fps**

**20 种画风 · 3 个镜头 · 每片 150 帧**

![All twenty travelers · 20 款角色与画风](fantasy.jpg)

## Choose a world · 选择画风

At 0.60 s and 4.23 s, follow the same bird from the train into the wide shot. [Crosswind](../assets/fantasy/vol1/crosswind.js) sets wing profile, fan count, sweep and timing per world. At 2.15 s check the toes against the glove. At 2.6 s keep the image inside the lens as its blades spread. Lift the wrist before the bird takes off. When moving the train, move the wheel contact points with it.

对照 0.60 秒与 4.23 秒，找出列车上空和吊篮旁的同一只鸟。在 [crosswind.js](../assets/fantasy/vol1/crosswind.js) 里逐款调整翼形、羽数、后掠角和振翅节奏。2.15 秒检查鸟爪是否贴住手套。2.6 秒镜罩展开时，确认倒影没有越出镜面。手腕先抬起，飞鸟再离手。改动列车位置时，让碎光的起点跟随轮轨接触处。

| ID | 中文 | English | Source · 工程 |
| --- | --- | --- | --- |
| 40 | 星环夜航 | Orbit at Night | [vol1](../assets/fantasy/vol1/look.js) · 01 |
| 41 | 朱墨山水 | Vermilion Peaks | [vol1](../assets/fantasy/vol1/look.js) · 02 |
| 42 | 极光水晶 | Aurora Crystals | [vol1](../assets/fantasy/vol1/look.js) · 03 |
| 43 | 浮梦深海 | Dreaming Deep | [vol1](../assets/fantasy/vol1/look.js) · 04 |
| 44 | 几何奇境 | Geometric Worlds | [vol1](../assets/fantasy/vol1/look.js) · 05 |
| 45 | 鎏金时隙 | Gilded Hours | [vol2](../assets/fantasy/vol2/look.js) · 01 |
| 46 | 萤火菌森 | Firefly Grove | [vol2](../assets/fantasy/vol2/look.js) · 02 |
| 47 | 云鲸糖境 | Cloudwhale Candy | [vol2](../assets/fantasy/vol2/look.js) · 03 |
| 48 | 灰烬凤歌 | Phoenix Rising | [vol2](../assets/fantasy/vol2/look.js) · 04 |
| 49 | 彩窗圣域 | Stained Glass Sky | [vol2](../assets/fantasy/vol2/look.js) · 05 |
| 50 | 云端藏书阁 | Cloud Library | [vol3](../assets/fantasy/vol3/look.js) · 01 |
| 51 | 青花龙宫 | Porcelain Palace | [vol3](../assets/fantasy/vol3/look.js) · 02 |
| 52 | 霓虹电路 | Neon Circuits | [vol3](../assets/fantasy/vol3/look.js) · 03 |
| 53 | 沙海神殿 | Temple of Sands | [vol3](../assets/fantasy/vol3/look.js) · 04 |
| 54 | 折纸千鹤 | Paper Cranes | [vol3](../assets/fantasy/vol3/look.js) · 05 |
| 55 | 幽灵剧院 | Ghost Theatre | [vol3](../assets/fantasy/vol3/look.js) · 06 |
| 56 | 琥珀蜂巢 | Amber Hive | [vol3](../assets/fantasy/vol3/look.js) · 07 |
| 57 | 月下竹林 | Moonlit Bamboo | [vol3](../assets/fantasy/vol3/look.js) · 08 |
| 58 | 雷霆之巅 | Thunder Peak | [vol3](../assets/fantasy/vol3/look.js) · 09 |
| 59 | 孔雀花国 | Peacock Garden | [vol3](../assets/fantasy/vol3/look.js) · 10 |

## Render a preset · 渲染内置样片

From the installed Skill folder, use Python 3.12 with a WebGL 2 browser. The 3D requirements are independent of the 2D renderer. With Microsoft Edge already available, omit the browser installation step and pass `--browser edge`. The rendering commands below share an output tree relative to the current folder. Choose a fresh destination to keep an earlier render.

在安装后的 Skill 目录执行。3D 依赖可以单独安装。已有 Edge 时，跳过安装 Chromium 的命令，渲染时附加 `--browser edge`。为避免覆盖旧片，换一个新的输出目录。

```sh
python -m pip install -r assets/fantasy/requirements.txt
python -m playwright install chromium
python scripts/brief.py 51 --lang zh
python assets/fantasy/render.py output 40 45 51 --draft
python assets/fantasy/render.py output 51 --lang both
python assets/fantasy/render.py output 48 --scores-only
```

- `--draft` produces a three-view board at `output/boards/51.jpg`. Check silhouette, eye line and the complete flight path. Inspect a full movie for clipping and flicker. For driver problems try `--software`.
- `--lang both` keeps `output/clean/51.mp4` plus `zh/51.mp4` and `en/51.mp4`. The language affects the opening title and the final line. All three have the same original, dialogue-free score. Without --lang the renderer creates only the clean edition. Omit IDs to render all 20.
- `--scores-only` writes a WAV for each requested number without opening a browser. Keep all files in [assets/fantasy](../assets/fantasy) together. The modules are served to Playwright from the installed files. After installation, rendering needs no network connection.
- 分镜图保存在 boards，完整视频默认无字。指定 `--lang both` 会另外生成带中文或英文片名和片尾短句的版本，角色特写无字，配乐及拟音一致，无旁白。省略编号会渲染全部 20 款。只需音轨可用 `--scores-only`。WebGL 初始化异常时可试 `--software`。
- The titles use installed fonts. Set `PIXEL_FONT` to a CJK font path when needed. 中文无法显示时，设置 PIXEL_FONT 为已安装的中文字体文件路径。

## Adapt the scene · 换题与改画风

```sh
python scripts/brief.py 54 --topic "The journey of a seed" --lang en
python scripts/brief.py 54 --topic "种子的旅行" --lang zh
```

The command prints a transferable art brief. The renderer still plays the preset until the scene code is changed. Copy the skill into a project directory and edit the matching volume there. IDs 40–44 map to local slots 1–5 in vol1, 45–49 to 1–5 in vol2, 50–59 to 1–10 in vol3.

换题时先获取专属画风提示词，再复制 Skill 到工作目录。内置成片由几何模型、动画与镜头决定。改写提示词后，需按新题材修改实际的场景代码。编号对应的本地槽位见上表。

| Shot · 镜头 | Stage and edit · 修改要点 |
| --- | --- |
| 0–1.63 s | The train crosses the bridge. Match wheels to travel, and keep near props moving faster than distant landmarks. 在 loco.js 与 bridge.js 中改列车和桥面，检查轮轨接触。 |
| 1.63–3.20 s | Check the wrist and the reflection. 逐帧看第 65、74、80 帧，检查手套受力、鸟翼收拢、镜罩开合与眼神。 |
| 3.20–5 s | Pull back to the craft and surroundings. Place landmarks in depth. 在 balloon.js 与 valley.js 中设计飞行器和环境，前两辑另有 fauna.js，第三辑另有 scenery.js。 |

The selected volume’s look.js owns camera movement, lighting and blending. Keep both transitions centered near frames 49 and 96 unless retiming the score. For a new setting, build the geometry, foreground, background and a clear motion path. Check the silhouette with the sound off. Use [score.py](../assets/fantasy/score.py), the volume’s sound.py and [foley.py](../assets/fantasy/foley.py) for musical phrasing and effects. The [directions](../assets/directions.json) hold localized names, closing lines and accent colors. [fantasy_titles.py](../scripts/fantasy_titles.py) draws them.

在对应卷的 look.js 修改相机、光照与镜头融合，检查第 49、96 帧附近的衔接。若改动时长，也要调整音效与题字时间。新角色、新道具与新场景需同时检查空间遮挡和光照方向。在 directions.json 同步修改该编号的 zh、en、closing_zh、closing_en 和 accent。切换中英文，核对片名没有挡住主角。
