# Authoring a film · 制作新短片

## Project layout

Copy assets/moon or assets/soda into a new workspace. A project contains a UTF-8 plan.json and a trusted Python scene.py. For English, add en.json and choose an en- voice string. For Chinese, use zh-. Each plan can have its own text, line breaks, sound effects and duration. The engine treats the voice prefix as the language selector even for silent renders.

复制 assets/moon 或 assets/soda 到工作目录。每个项目包括 plan.json 和可信的 scene.py。英文稿另存 en.json，voice 以 en- 开头。中文用 zh-。两版用独立的输出目录。若要同步对比，保持分镜起止时间一致。

```json
{
  "title": "Why does a shadow move?",
  "series": "LIGHT LAB",
  "voice": "en-US-JennyNeural",
  "sources": [],
  "shots": [
    {
      "id": "shadow",
      "seconds": 4,
      "poster": 0.7,
      "heading": "Watch the *shadow",
      "action": "Move a lamp left and project the tip of a pencil onto a wall.",
      "lines": ["Move the lamp to the left.", "The shadow moves right."],
      "sfx": [[0.2, "pop"]]
    }
  ]
}
```

- Each shot needs a unique id, seconds, a visual action, and a nonempty list of spoken lines. An asterisk switches heading colors. Optional poster is progress within the shot from 0 to 1. Each sound cue uses seconds relative to the shot and one of pop, sparkle, zoom, drop or chill. music_gain defaults to 0.24.
- 每个镜头包含编号、秒数、画面动作和旁白短句。标题用星号切换强调色。poster 指定抽帧位置。sfx 按镜头内的相对秒数触发。若语音需要超过 1.32 倍速，请缩短句子或延长分镜。
- Replace actions as well as narration for a new topic. Put direct sources in sources. The soda example uses an illustrative 18 °C dew point. It varies with humidity and other conditions.

## Drawing

```python
from PIL import Image, ImageDraw


def draw(shot, u, t):
    im = Image.new("RGB", (216, 384), "#102546")
    d = ImageDraw.Draw(im)
    # The lamp moves horizontally. The pencil is halfway to the screen.
    lamp_x = 162 - round(108 * u)
    tip_x = 108
    projected = 2 * tip_x - lamp_x
    d.line((lamp_x, 100, projected, 280), "#ffdf93", 2)
    d.ellipse((lamp_x - 7, 93, lamp_x + 7, 107), fill="#ffe964")
    d.rectangle((tip_x - 4, 190, tip_x + 4, 231), fill="#ee855a")
    d.line((15, 280, 201, 280), "#c5d9df", 4)
    d.ellipse((projected - 6, 275, projected + 6, 284), fill="#090d22")
    return im, []
```

u is normalized progress in this shot and t is absolute seconds. Derive positions from time, with deterministic seeds. The engine visits individual frames out of sequence when producing a storyboard. A 216 × 384 image is scaled by 5 with nearest-neighbor sampling. A 1080 × 1920 RGB image is used directly. Labels remain in 216 × 384 coordinates for either resolution. Return tuples (center_x, center_y, text, size, color, style, width). The last three fields are optional. Styles include tag, small and plain. The renderer centers the series, title and captions near y = 28, 54 and 321. Omit the series and headings if the scene draws its own. For alternate languages use labels and label_widths keyed by the original text, or choose translated in-scene text from PIXEL_LANG before drawing. See the soda plans.

u 是镜头进度，t 是全片秒数。抽帧会跳过中间帧，用绝对时间和固定随机种子定位。像素画布为 216 × 384，也可直接绘制 1080 × 1920。标签始终使用小画布坐标，依次是中心横纵坐标、文字、字号、颜色、样式和最大宽度。画面自带片名时省略 series 和 heading。为片内字幕保留主画面下方空间。

## Voice

| --speech | Purpose · 使用场景 |
| --- | --- |
| none | Default. Original music, effects and captions. 默认只输出配乐、音效和字幕。 |
| demo | Bundled audio for the three built-in bilingual stories. 仅支持三组内置稿件与对应的时间轴。 |
| files | One WAV per line in PROJECT/voice/001.wav, 002.wav, … in reading order. Use a separate project per language. 自备逐句录音，每种语言使用单独项目。 |
| local | Windows SAPI voice installed for en-US or zh-CN. 需要已安装对应的 Windows 语音。 |
| kokoro | Offline after local model setup. 本地模型，配置后可离线使用。 |
| edge | Optional network backend. Install edge-tts separately. Sends lines to the online service. Check terms before distribution. 需要单独安装 edge-tts，稿件会发给在线服务，发布前请自行核对条款。 |

For Kokoro, install scripts/requirements-voice.txt and extract [Kokoro multi-lang v1.0](https://k2-fsa.github.io/sherpa/onnx/tts/pretrained_models/kokoro.html) separately. Set PIXEL_KOKORO to the folder containing model.onnx, tokens.txt, voices.bin and the English and Chinese lexicons. Use speaker 3 for af_heart or 47 for zf_xiaoxiao in this model. The optional plan fields speaker, speed and pronunciation select a speaker ID, speech rate and exact line-to-spoken-text overrides. Inspect warnings about skipped words and listen to every sentence. For missing pronunciations add phonemes to scripts/words.txt or record a replacement. Use a fresh output directory after changing lexicons or model files. The soda demo narration can be rebuilt with `python scripts/narrate.py regenerated`.

本地合成需另装语音依赖和权重，把 PIXEL_KOKORO 设为解压的模型文件夹。模型和字体不随包分发。逐句抽听，发现漏词要补词典或替换录音。换词典或模型后请使用新的输出路径。新主题请移除示例里的 soda 字段，它仅用于区分汽水罐和英文助动词 can 的读音。

## Outputs

```sh
python scripts/studio.py assets/moon output/moon --speech none --draft
python scripts/studio.py assets/moon output/moon --speech demo
python scripts/studio.py assets/shadow output/light --plan en.json --speech demo
python scripts/studio.py assets/soda output/en --speech demo --plan en.json
```

A draft includes preview.jpg, cover.png, storyboard.md, mix.wav and captions.srt. A final render adds film.mp4 and checks.json. --fps accepts 12, 24 or 30. --clean omits burned-in spoken captions. Review the contact sheet, audio and final movie. The numerical checks cannot identify a mislabeled diagram.

预览包含分镜图、封面、文字脚本、音轨和 SRT。正式渲染另有 MP4 和检查记录。--clean 可去掉画面里的旁白字幕。自动检查无法判断图解内容是否正确，交付前请人工审片。

## Additional stories · 更多样片

A complete 9-second [lunar animation](../assets/moon/en.json) and a 10-second [optics exercise](../assets/shadow/en.json) illustrate the same interface. The latter imports the miniature factory primitives from art_j.py and uses new geometry to compute the shadow. To regenerate the WAV and subtitle assets for either extra project, set PIXEL_EXPORT_VOICE=1, run studio.py with --speech kokoro --draft in a fresh output directory, and review narration.wav and captions.srt before copying them to assets/audio under the corresponding topic-language name.

另有 9 秒的月相和 10 秒的灯影演示。灯影项目复用了等距工厂的绘图函数，按照灯、柱顶和地面的实际位置推算投影。设置 PIXEL_EXPORT_VOICE=1 后用 --speech kokoro --draft 可导出独立的旁白和字幕。
