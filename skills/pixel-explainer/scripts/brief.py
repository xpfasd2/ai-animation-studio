"""Print an editable direction prompt for any film. Standard library only."""

import argparse
import json
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "assets/directions.json"
DIRECTIONS = json.loads(SOURCE.read_text(encoding="utf8"))
INDEX = {item["id"]: item for item in DIRECTIONS}
CUT_NOTES = json.loads((SOURCE.parent / "cut_notes.json").read_text("utf8"))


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
    return opening, look, finish + delivery


def generate(key, lang, topic=None):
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
                "高光跟随曲面变化。水珠始终留在罐外，避免画成从罐内渗出。"
                if zh
                else "Let reflections follow the curved surface. Keep the beads outside so the sealed can never appears to leak. "
            )
        )
        finish = test + (
            "缩到手机宽度检查关键帧和字幕。输出 1080×1920、每秒 24 帧的中英文两版 MP4，各配对应旁白和字幕，附 SRT 和源码。"
            if zh
            else "Check the key poses and captions at phone width. Deliver separate Mandarin and English 1080×1920 MP4s "
            "at 24 fps with matching narration and captions, SRT files and source."
        )
    return start, look, finish


def timing(key, lang, topic):
    """Keep the beat map separate from the imagery when changing subjects."""
    zh = lang == "zh"
    # Only a preset uses the prop names, materials and timecodes in its cue.
    cue = "" if topic else INDEX[key]["motion_" + lang]
    beat = "" if topic else INDEX[key]["detail_" + lang]
    action = "" if topic else INDEX[key]["action_" + lang]
    shot = "" if topic else INDEX[key]["shot_" + lang]
    previous = "" if topic else INDEX[key]["previous_" + lang]
    if key.isdigit() and int(key) >= 40:
        if topic:
            return (
                "让线索从首镜边缘进入，第二镜用视线找到它，末镜揭示它改变了什么。跨切点保持运动方向和受光面一致。"
                if zh
                else "Bring one clue in at the edge of the first shot. Find it with a glance in the second. "
                "In the wide shot reveal what it changed. Match travel direction and the lit side across cuts."
            )
        return (
            "车灯旁的小物引导旅人的视线。约 0.6 秒让机械鸟掠过列车，轮轨接触处带出碎光。"
            + action
            + cue
            + "约 2.15 秒飞鸟落到手套上，旅人低头，手腕略沉。"
            + beat
            + shot + "抬腕送飞，4.2 秒从吊篮旁压翼转弯，片尾抬头爬升。" + previous
            if zh
            else "Lead the traveler’s gaze with the small object by the headlamp. Fly the mechanical bird over the train "
            "around 0.6 s and shed sparks where the wheels meet the rails. "
            + action + " " + cue
            + " As the bird lands near 2.15 s, dip the wrist and glance down. "
            + beat
            + " " + shot
            + " Lift the wrist for takeoff. Bank beside the gondola at 4.2 s and climb into the final shot. " + previous
        )
    if key.isdigit() and int(key) >= 31:
        if topic:
            return (
                "0–6 秒让观众看见目标，6–23 秒演出一次可辨认的失败和调整，23–34.5 秒完成关键动作，最后 1.5 秒留给结果。"
                if zh
                else "Establish the goal in seconds 0–6. Show a readable failure and adjustment from 6–23. "
                "Complete the decisive move from 23–34.5. Hold the outcome for the last 1.5 seconds."
            )
        return (
            previous + cue + "每次起飞让绕月的小物加速，经过月背时按月缘遮挡。离地时接触影变宽变淡，水圈随后扩散。"
            + beat
            + "15.18 秒屈膝着地，拉绳松弛，伞面卸力飘开。" + shot
            + action
            + "33.9 秒离座，34.5 秒落到月缘，站稳再举手。"
            if zh
            else previous + " " + cue
            + " Speed up the orbiting companion at each launch. Mask its far pass with the lunar disk. "
            "Soften the shadow before spreading the rings. "
            + beat
            + " Flex the knees at 15.18 s. Slack the lines and let the canopy drift. "
            + shot + " "
            + action
            + " Leave the seat at 33.9 s, touch down at 34.5 s, "
            "then raise a hand once balanced."
        )
    if topic:
        return (
            "先用一句话写明因果，再选一个能看见的证据。全片前四分之一提出疑问，中段沿同一物件展示变化，末段换一个条件检验答案。"
            if zh
            else "Write the cause and result in one sentence. Pick a visible piece of evidence. Pose the question "
            "in the first quarter, track one object through the change, then vary one condition to test the answer."
        )
    gap = "" if zh else " "
    if key == "moon":
        return (
            "把上方的月球位置和下方可见的亮面连到同一个角度变量。" + cue
            if zh
            else "Drive orbital position and the visible lit fraction with the same angle. " + cue
        ) + gap + beat + gap + previous + gap + action + gap + shot
    if key == "shadow":
        return (
            cue + "灯经过柱顶正上方时影长最短，随后影子向另一侧伸出。"
            if zh
            else cue
            + " Minimize the shadow length as the lamp passes overhead, then extend the shadow to the opposite side."
        ) + gap + beat + gap + action + gap + previous + gap + shot
    if key == "00":
        return action + gap + cue + gap + shot + gap + previous + gap + beat
    return (
        action
        + "10 秒沿画风的轮廓打开特写。跟住右上方的一颗分子，约 11 秒放大回稳，13.4 秒向左下方收回。"
        + cue
        + shot + "19–23 秒让两滴贴壁相触，合并回弹。" + previous
        + "再切到起雾的镜片。保留左侧薄雾，右侧小滴并合后再下滑。"
        + beat
        if zh
        else action
        + " At 10 s open a window shaped by the artwork. Follow a molecule from the upper right, "
        "settle at full scale near 11 s and retreat down and left at 13.4 s. "
        + cue
        + " " + shot + " At 19–23 s let two beads "
        "meet on the wall, merge and recoil. " + previous
        + " Keep the left lens misty. Merge two beads on the right before they slide. "
        + beat
    )


def prompt(key, lang, topic=None, mode="create"):
    """Generate a new scene or revise an existing one, preserving the chosen subject."""
    if mode not in ("create", "polish"):
        raise ValueError(mode)
    item = INDEX[key]
    opening, look, finish = generate(key, lang, topic)
    if mode == "create":
        return "\n\n".join((opening, look, timing(key, lang, topic), finish))

    zh = lang == "zh"
    name = item[lang]
    subject = (f"《{topic}》" if zh else f"“{topic}”") if topic else ("这支样片" if zh else "this film")
    revise = (
        f"用 $pixel-explainer 的 {key}「{name}」画风精修{subject}。保留原片和时间线，在工程副本中修改。"
        "标记最难看懂的一帧，记录时间码。保持构图、镜长、配乐和语种，先修动作，再处理材质。"
        if zh
        else f"Use $pixel-explainer style {key} ({name}) to polish {subject}. Save the original and work in a project copy. "
        "Mark the timecode of the least readable moment. Preserve the framing intent, shot lengths, soundtrack and languages. "
        "Correct motion before adjusting materials."
    )
    if topic:
        match = (
            "从原片里选一个能持续追踪的细节。沿原有动作找出它首次出现、变化最明显和回稳的时刻。"
            "在这三个时刻检查主体是否都能和背景分开，保留原有的因果关系。"
            if zh
            else "Pick one detail already present in the footage. Track it from its first appearance through its "
            "largest change to its settled pose. Separate it from the background at all three points and preserve "
            "the original cause and effect."
        )
        direction = look + (" " if not zh else "") + match
    else:
        direction = item["polish_" + lang] + "\n\n" + timing(key, lang, topic)
        direction += "\n\n" + CUT_NOTES[key][int(lang == "en")]
    if topic:
        check = (
            "沿原片的切点或动作转折核对运动方向、遮挡和声画同步。有人物时检查视线。保留原片已有的语言和版本。"
            if zh
            else "Check motion direction, overlap and sound at the original cuts or turning points. "
            "Check eyelines when a character appears. Keep the existing languages and editions. "
        )
    elif key.isdigit() and int(key) >= 40:
        check = (
            "在两个切点前后各看三帧，核对视线、遮挡、道具穿模与拟音。近景不压字。保留无字版和中英文题字版。"
            if zh
            else "Check gaze, intersections, occlusion and Foley three frames either side of both cuts. "
            "Leave faces clear and keep a clean cut plus both title editions. "
        )
    elif key.isdigit() and int(key) >= 31:
        check = (
            "逐帧检查重心、脚底和投影的接触关系。名牌跟随角色，镜头停下后检查余动是否自然减弱。"
            if zh
            else "Step through weight shifts, foot contact and shadows. Keep labels attached to their characters. "
            "Check that follow-through decays as the camera settles. "
        )
    else:
        check = (
            "静音观看，先确认因果清楚。再开声核对两版旁白的关键词与动作是否同拍，字幕避开证据和指示线。"
            if zh
            else "Check the explanation on mute, then match the key words of each narration to the action. "
            "Keep captions off the evidence and leader lines. "
        )
    proof = (
        "从新旧版本各取动作前、接触时和回稳后的画面，对齐时间码，再按原速回看。交付精修 MP4、可编辑源码和前后对照，指出仍未解决的问题。"
        if zh
        else "Compare the same three frames in both versions, just before the action, at contact and after settling. Replay at normal speed. "
        "Return the refined MP4s, editable source and a before/after comparison. Note any remaining issues."
    )
    return "\n\n".join((revise, direction, check + proof))


def catalog():
    return [
        {
            **{k: item[k] for k in ("id", "zh", "en")},
            **{"topic_" + lg: prompt(item["id"], lg, "__TOPIC__") for lg in ("zh", "en")},
            **{"prompt_" + lg: prompt(item["id"], lg) for lg in ("zh", "en")},
            **{"polish_" + lg: prompt(item["id"], lg, mode="polish") for lg in ("zh", "en")},
            **{"polish_topic_" + lg: prompt(item["id"], lg, "__TOPIC__", "polish") for lg in ("zh", "en")},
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
    p.add_argument(
        "--mode",
        choices=("create", "polish", "shot"),
        default="create",
        help="Create, polish, or print one timecoded check for the preset",
    )
    args = p.parse_args()
    if not args.id:
        if args.topic is not None or args.mode != "create":
            p.error("choose a style ID before using --topic, --mode polish or --mode shot")
        for item in DIRECTIONS:
            print(item["id"], item["zh"], "/", item["en"])
        return
    value = args.id.strip().lower().removeprefix("#")
    if not value:
        p.error("use a film number, moon or shadow")
    key = {"a": "moon", "b": "shadow"}.get(value, value.zfill(2))
    if args.topic is not None:
        if args.mode == "shot":
            p.error("shot uses the preset timeline. Choose create or polish with --topic.")
        args.topic = args.topic.strip()
        if not args.topic:
            p.error("supply a topic")
    if key not in INDEX:
        p.error("use 00–59, moon or shadow")
    for lang in ("zh", "en") if args.lang == "both" else (args.lang,):
        if args.mode == "shot":
            print(f"{key} · {INDEX[key][lang]}\n{INDEX[key]['shot_' + lang]}")
        else:
            print(prompt(key, lang, args.topic, args.mode))


if __name__ == "__main__":
    main()
