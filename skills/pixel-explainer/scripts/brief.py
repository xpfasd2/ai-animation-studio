"""Print an editable direction prompt for any film. Standard library only."""

import argparse
import json
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "assets/directions.json"
DIRECTIONS = json.loads(SOURCE.read_text(encoding="utf8"))
INDEX = {item["id"]: item for item in DIRECTIONS}


def fantasy_prompt(item, lang, topic):
    """Separate reproducing a three-shot preset from creating a new 3D scene."""
    zh = lang == "zh"
    key, name = item["id"], item[lang]
    if topic:
        opening = (
            f"用 $pixel-explainer 的 {key}「{name}」为《{topic}》制作原创 5 秒无对白 3D 竖片。"
            "在项目副本中用 Three.js 重建主角、道具和空间。围绕新主题设计三个相连的动作，"
            "前 1.63 秒跟拍引出线索，接着推近看关键反应，3.20 秒开始拉远揭示结果。"
            if zh
            else f"Use $pixel-explainer style {key} {name} to make an original, dialogue-free five-second 3D portrait film "
            f"about “{topic}”. Build new characters, props and scenery in a working copy with Three.js. "
            "Follow a clue for 1.63 seconds, move in on a reaction, then pull back at 3.20 seconds to reveal the outcome."
        )
        finish = (
            "围绕新主题重写片名、末镜短句和配乐。先检查三张分镜，核对近景穿模、遮挡与远近视差。"
            if zh
            else "Compose a fresh score and rewrite the title and closing line. Inspect three storyboard frames "
            "for clipping, occlusion and depth parallax. "
        )
    else:
        opening = (
            f"用 $pixel-explainer 复现 {key}「{name}」的 5 秒魔幻 3D 竖片。使用内置 Three.js 工程，"
            "让相机先跟拍列车，约 1.63 秒切到旅人放下望远镜，约 3.20 秒拉远，让飞行器与列车同框。"
            if zh
            else f"Use $pixel-explainer to render {key} {name}, a five-second fantasy short in the bundled Three.js scene. "
            "Track the train, cut to the traveler lowering the telescope at 1.63 seconds, then pull back at 3.20 seconds "
            "to frame the train and the flying craft together."
        )
        tail = item["closing_" + lang]
        finish = (
            f"近景留给角色表情。末镜短句用「{tail}」。检查剪辑点的光线、视差与音效同步，保持无对白。"
            if zh
            else f"Leave the close-up clear. End on “{tail}” Check light, parallax and sound across both cuts. "
            "Keep the film dialogue-free. "
        )
    delivery = (
        "用程序合成音乐和拟音，交付 1080×1920、每秒 30 帧的无字版、中英文题字版 MP4 及源码。"
        if zh
        else "Synthesize the music and Foley. Deliver 1080×1920 MP4s at 30 fps with a text-free cut, Chinese and "
        "English title editions and editable source."
    )
    look = item[("transfer_" if topic else "art_") + lang]
    return "\n\n".join((opening, look, finish + delivery))


def prompt(key, lang, topic=None):
    """Language selects the briefing text. Both deliverables stay in the brief."""
    item = INDEX[key]
    zh = lang == "zh"
    title = item[lang]
    look = item["art_" + lang]
    if key.isdigit() and 40 <= int(key) <= 59:
        return fantasy_prompt(item, lang, topic)
    night = key.isdigit() and 31 <= int(key) <= 39
    if topic:
        look = item["transfer_" + lang]
        if night:
            start = (
                f"用 $pixel-explainer 的 {key}「{title}」为《{topic}》制作 36 秒原创竖屏无对白动画。"
                "另画角色和道具。用目光交代愿望，用一次受挫和一次改变推动故事，片尾回到开场的构图。"
                if zh
                else f"Use $pixel-explainer for a new 36-second vertical, dialogue-free story about “{topic}” in {key} {title}. "
                "Design original characters and props. Show a wish through a glance. Stage a setback and a change of approach, "
                "then return to the opening composition."
            )
        else:
            start = (
                f"用 $pixel-explainer 的 {key}「{title}」为《{topic}》制作 30 秒原创竖屏科普。"
                "先写出静音观看后观众能说出的答案。重画主体、场景和举例，开场留下线索，"
                "用三个连续动作讲清因果，再用第二个例子验证，最后回到开场。"
                if zh
                else f"Use $pixel-explainer to create an original 30-second vertical explainer about “{topic}” in {key} {title}. "
                "Write the takeaway for a muted viewing. Draw the new subject and setting. Plant a clue, stage three "
                "linked actions that show why it happens, test a second example and return to the opening."
            )
    elif night:
        start = (
            f"用 $pixel-explainer 的 {key}「{title}」拍一部 36 秒竖屏无对白奔月短片。"
            "左边的实践派反复试飞，右边的完美派留在地面。第 2、5、8、12.5、19.5、30 秒起飞。"
            "每次试飞突出一次动作改进，第六次冲向月亮。"
            if zh
            else f"Use $pixel-explainer to animate a 36-second vertical, dialogue-free Moonbound story in {key} {title}. "
            "The Doer on the left tests each ride. The Perfectionist stays on the ground. Launch at 2, 5, 8, 12.5, "
            "19.5 and 30 seconds. Show an improvement at each attempt and reach the Moon on the sixth."
        )
    elif key == "moon":
        start = (
            "用 $pixel-explainer 制作 9 秒像素天文短片《月亮怎么像香蕉？》。前 2.25 秒并排展示两条弧线，"
            "接着用 2.25 秒展示阳光照亮的半球，最后 4.5 秒同时展示绕行和地面视角。标明示意比例。"
            if zh
            else "Use $pixel-explainer to make a nine-second pixel astronomy short. Why does the Moon look like a banana? "
            "Show the two arcs for 2.25 seconds, reveal the sunlit hemisphere for 2.25 seconds and spend 4.5 seconds "
            "comparing the orbit with the view from Earth. Mark the scale as illustrative."
        )
    elif key == "shadow":
        start = (
            "用 $pixel-explainer 制作 10 秒等距动画《影子会往哪边走？》。示意点光源高度取立柱的两倍。"
            "前 3 秒灯向左移，中间 3 秒指出挡光位置，后 4 秒向右反向验证。"
            if zh
            else "Use $pixel-explainer to animate a ten-second isometric short about which way a shadow moves. "
            "Place the point source twice as high as the post in this example. Move it left for three seconds, "
            "show where light is blocked for three and reverse the experiment in the last four."
        )
    else:
        start = (
            f"用 $pixel-explainer 的 {key}「{title}」制作 30 秒竖屏科普《冰汽水为什么会冒汗？》。"
            "前 7.5 秒对照同环境的两罐密封汽水，随后推进罐壁。14–23 秒演示外壁降至露点以下、"
            "空气中的水蒸气凝结。用眼镜起雾呼应，最后回到开场的水珠。"
            if zh
            else f"Use $pixel-explainer to make a 30-second vertical short in {key} {title}. Why does a cold can sweat? "
            "Compare two sealed cans in the same air for 7.5 seconds, then push toward the metal. From 14 to 23 seconds "
            "show water vapor condensing outside as the surface cools below the dew point. Match to fogging glasses "
            "and return to the opening drop."
        )
    if night and topic:
        finish = (
            "动作分为蓄势、接触和回弹。逐帧核对重心与视线，用原创配乐和音效回应关键动作。"
            "输出 1080×1920、每秒 30 帧的两版 MP4，分别绘制中英文名牌和片尾，附分镜与源码。"
            if zh
            else "Separate anticipation, contact and recovery. Step through changes in balance and gaze. Score the key "
            "movements with original music and effects. Deliver two 1080×1920 MP4s at 30 fps with English and "
            "Chinese labels and endings, plus storyboards and source."
        )
    elif night:
        finish = (
            "给动作留出蓄势、接触和回弹。逐帧检查登乘和落地，确认坐稳、视线连贯。用原创配乐和音效标出撞击。"
            "输出 1080×1920、每秒 30 帧的两版 MP4，分别使用中英文名牌与片尾，附分镜与源码。"
            if zh
            else "Separate anticipation, contact and recovery. Step through boarding and landing to check the seat and gaze. "
            "Score the impacts with original music and effects. Deliver two 1080×1920 MP4s at 30 fps with Chinese and "
            "English labels and endings, plus boards and source."
        )
    else:
        test = (
            ("核实关键说法，注明示例条件。" if zh else "Verify claims and qualify the example. ")
            if topic or not key.isdigit()
            else (
                "检查罐体与高光独立，温标用水滴表示凝结，水珠始终在罐外。"
                if zh
                else "Keep reflections independent of the can, use a drop on the gauge and keep all beads outside. "
            )
        )
        finish = test + (
            "缩到手机宽度检查关键帧和字幕。输出 1080×1920、每秒 24 帧的中英文两版 MP4，各配对应旁白和字幕，附 SRT 和源码。"
            if zh
            else "Check the key poses and captions at phone width. Deliver separate Mandarin and English 1080×1920 MP4s "
            "at 24 fps with matching narration and captions, SRT files and source."
        )
    return "\n\n".join((start, look, finish))


def catalog():
    return [
        {
            **{k: item[k] for k in ("id", "zh", "en")},
            **{"topic_" + lg: prompt(item["id"], lg, "__TOPIC__") for lg in ("zh", "en")},
            **{"prompt_" + lg: prompt(item["id"], lg) for lg in ("zh", "en")},
        }
        for item in DIRECTIONS
    ]


def main():
    # Keep prompts portable when the Windows console is redirected to a pipe or file.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("id", nargs="?", help="00–59, moon (A) or shadow (B). Omit for the catalog.")
    p.add_argument("--lang", choices=("zh", "en", "both"), default="both")
    p.add_argument("--topic", help="Transfer the visual direction to a new subject")
    args = p.parse_args()
    if not args.id:
        if args.topic:
            p.error("choose a style ID before using --topic")
        for item in DIRECTIONS:
            print(item["id"], item["zh"], "/", item["en"])
        return
    value = args.id.strip().lower().removeprefix("#")
    if not value:
        p.error("use a film number, moon or shadow")
    key = {"a": "moon", "b": "shadow"}.get(value, value.zfill(2))
    if args.topic is not None:
        args.topic = args.topic.strip()
        if not args.topic:
            p.error("supply a topic")
    if key not in INDEX:
        p.error("use 00–59, moon or shadow")
    for lang in ("zh", "en") if args.lang == "both" else (args.lang,):
        print(prompt(key, lang, args.topic))


if __name__ == "__main__":
    main()
