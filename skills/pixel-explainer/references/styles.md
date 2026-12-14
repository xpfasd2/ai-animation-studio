# Soda 00–30 · 汽水系列 31 种画风

Track one molecule through [cooling.py](../assets/stylebook/cooling.py). On styles 01–30, step through the rebound at 15.42 s, the return around 16.8 s and the first line of beads at 17.62 s. Keep the trail on the air side of the wall. Style 00 has a glass column and brass marker in [scene.py](../assets/soda/scene.py).

01–30 号在 15.42 秒看暖壁回弹，16.8 秒前后看冷壁附着，17.62 秒看第一排细珠。注意墙面的实际朝向，分子轨迹要留在空气一侧。00 号改看液柱越过示例露点后舷窗内出现的水滴。

At 20.9, 21.3 and 21.65 s, follow the neck that forms between two drops. In 01–30, [meniscus.py](../assets/stylebook/meniscus.py) joins the contours, preserves the projected area during recoil and uses the palette of the shot. Keep the diagram leader on the merged drop. In 00, check the two reflected horizons as the bead slides.

对照 20.9、21.3 和 21.65 秒。01–30 号检查两颗小水珠怎样接触、连成一体再回弹。看水珠轮廓有没有跳变，标签引线有没有指偏。00 号另看两道海面倒影如何汇到一起。

For 01–30, inspect the left side of the can at 1.4 s and 2.9 s. [can_optics.py](../assets/stylebook/can_optics.py) works in local can coordinates. Match the highlight and contact shadow to the curved wall, checking the water against the paint while the can moves. In 00 follow the right bead to the tabletop at 2.52 s.

01–30 号先看 1.4 秒和 2.9 秒罐身左侧的水珠。[can_optics.py](../assets/stylebook/can_optics.py) 使用罐身局部坐标。罐子移动时，水珠的亮边和投影要紧贴弧面，检查珠内图案与罐标能否对应。00 号改看右侧水珠，在 2.52 秒跟到桌面。

Use `python scripts/brief.py 00 --lang en` from the skill root for a shot brief. [finishing.py](../scripts/finishing.py) controls the camera, optical transitions and caption accents in the stylebook. [refine_first.py](../assets/stylebook/refine_first.py) adds surfaces and local action to the early styles.

运行 `python scripts/brief.py 00 --lang zh` 获取分镜提示词。改编号查看其他画风。00 号的水珠、反光、波纹在 [scene.py](../assets/soda/scene.py) 内绘制。

[Moonbound 31–39 · 奔月计划新增九种画风](moonbound.md)

The storyboard and narration are shared. The art, camera motion, labels and music vary. Numbers are stable across languages. To compare two styles render both IDs with the same language and seek to the same time.

同一套解说与分镜，不同的画面、运镜、标注和配乐。中英文共用编号。修改仓库里的对应绘图函数可改变动作，换题时请重画与主题有关的部分。

![Style contact sheet · 画风总览](styles.jpg)

| ID | English | 中文 | Art source · 绘图源码 |
| --- | --- | --- | --- |
| 00 | Pixel Beach | 海滩像素 | [soda/scene.py](../assets/soda/scene.py) |
| 01 | Pop Art | 波普漫画 | [stylebook/art_a.py](../assets/stylebook/art_a.py) |
| 02 | Ink Wash | 水墨山水 | [stylebook/art_a.py](../assets/stylebook/art_a.py) |
| 03 | Chalkboard | 粉笔黑板 | [stylebook/art_a.py](../assets/stylebook/art_a.py) |
| 04 | Blueprint | 工程蓝图 | [stylebook/art_b.py](../assets/stylebook/art_b.py) |
| 05 | Neon City | 赛博霓虹 | [stylebook/art_b.py](../assets/stylebook/art_b.py) |
| 06 | Swiss Grid | 瑞士平面 | [stylebook/art_b.py](../assets/stylebook/art_b.py) |
| 07 | Cut Paper | 立体剪纸 | [stylebook/art_c.py](../assets/stylebook/art_c.py) |
| 08 | Cel Animation | 日系赛璐璐 | [stylebook/art_c.py](../assets/stylebook/art_c.py) |
| 09 | Liquid Metal | 金属光影 | [stylebook/art_d.py](../assets/stylebook/art_d.py) |
| 10 | Field Guide | 博物图鉴 | [stylebook/art_d.py](../assets/stylebook/art_d.py) |
| 11 | Film Noir | 雨巷侦探 | [stylebook/art_e.py](../assets/stylebook/art_e.py) |
| 12 | Deep Dive | 深海夜潜 | [stylebook/art_e.py](../assets/stylebook/art_e.py) |
| 13 | Western Sunset | 西部日落 | [stylebook/art_e.py](../assets/stylebook/art_e.py) |
| 14 | Stained Glass | 彩绘玻璃 | [stylebook/art_f.py](../assets/stylebook/art_f.py) |
| 15 | Indigo Stitch | 蓝染刺绣 | [stylebook/art_f.py](../assets/stylebook/art_f.py) |
| 16 | Woodblock Waves | 浮世绘浪 | [stylebook/art_f.py](../assets/stylebook/art_f.py) |
| 17 | Rubber Hose | 橡皮管乐队 | [stylebook/art_g.py](../assets/stylebook/art_g.py) |
| 18 | Clockwork Stage | 齿轮剧院 | [stylebook/art_g.py](../assets/stylebook/art_g.py) |
| 19 | Clay Cat | 黏土猫屋 | [stylebook/art_h.py](../assets/stylebook/art_h.py) |
| 20 | Surreal Dream | 超现实梦游 | [stylebook/art_h.py](../assets/stylebook/art_h.py) |
| 21 | Shadow Play | 灯影奇谈 | [stylebook/art_i.py](../assets/stylebook/art_i.py) |
| 22 | Blue Porcelain | 青花瓷境 | [stylebook/art_i.py](../assets/stylebook/art_i.py) |
| 23 | Dunhuang | 敦煌飞天 | [stylebook/art_i.py](../assets/stylebook/art_i.py) |
| 24 | Pocket Arcade | 掌机对战 | [stylebook/art_j.py](../assets/stylebook/art_j.py) |
| 25 | Analog TV | 故障电视 | [stylebook/art_j.py](../assets/stylebook/art_j.py) |
| 26 | Isometric Factory | 等距工厂 | [stylebook/art_j.py](../assets/stylebook/art_j.py) |
| 27 | Polar Origami | 折纸极地 | [stylebook/art_k.py](../assets/stylebook/art_k.py) |
| 28 | Monster Graffiti | 怪兽涂鸦 | [stylebook/art_k.py](../assets/stylebook/art_k.py) |
| 29 | Sand Art | 流沙幻境 | [stylebook/art_l.py](../assets/stylebook/art_l.py) |
| 30 | Luminous Forest | 夜光菌林 | [stylebook/art_l.py](../assets/stylebook/art_l.py) |

## Timing · 时间轴

| Time | Shot | 动作 |
| --- | --- | --- |
| 0 | Cold can | 未开封的冰罐 |
| 3.5 | Two temperatures | 常温与冰镇对照 |
| 7.5 | Zoom in | 放大一滴水 |
| 10 | Vapor molecules | 空气中的水分子 |
| 14 | Dew point | 罐壁降温穿过示例露点 |
| 19 | Condensation | 水珠在外壁长大 |
| 23 | Fogged glasses | 眼镜起雾 |
| 27–30 | Return | 水来自空气 |

Styles 01–30 expose draw(n, idx, u, t). n is the numeric style, idx is the zero-based shot, u is the fraction through the shot and t is global seconds. Return a 1080 × 1920 PIL image. Set PIXEL_LANG to en or zh before importing the module. These scenes cache glyphs and textures. Use a new process for a different language.

00 的项目直接使用 scene.py。01–30 每个模块的 draw(n, idx, u, t) 依次接收画风编号、从零开始的镜头序号、镜头内进度和全片秒数。导入模块之前设置 PIXEL_LANG，每种语言使用独立进程。
