# Credits and scope · 授权与来源

The [MIT license](LICENSE) covers the contributors’ original code, documentation, graphics, music and example media to the extent the contributors can license them. Third-party components retain their own terms. The example can designs and characters were drawn programmatically. The soundtrack is synthesized with Python. The videos include synthetic narration. No user screenshots, web videos, commercial recordings, font binaries, model weights or third-party executables are included.

[MIT 许可](LICENSE)适用于贡献者有权授权的原创程序、文档、图形、配乐和示例媒体。第三方组件遵循各自许可。角色与包装由程序绘制，音乐和音效由程序合成，视频包含合成旁白。分发内容不含用户截图、外部视频、商业录音、字体文件、模型权重或第三方可执行文件。

- The demo WAV files are inferences from [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) via [sherpa-onnx Kokoro v1.0](https://k2-fsa.github.io/sherpa/onnx/tts/pretrained_models/kokoro.html), speakers af_heart and zf_xiaoxiao. The published weights are identified as Apache-2.0 by the model author. Only generated audio is shipped. The English dictionary supplement in scripts/words.txt is specific to the demo.
- [Pillow](https://python-pillow.org/), [NumPy](https://numpy.org/), [Skia Python](https://github.com/kyamagu/skia-python) and [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) are separate runtime dependencies. The latter can install an FFmpeg binary. Inspect its build and [FFmpeg licensing](https://ffmpeg.org/legal.html) before redistributing any binaries.
- Fonts are resolved at runtime. Windows previews used system fonts including Microsoft YaHei, KaiTi, DengXian, Arial, Georgia, Impact, Consolas and Comic Sans. No fonts are embedded as font files. If substituting a typeface, confirm its usage terms and review the result.
- Optional local and online voice engines are independent of the bundled samples. Check permissions for your own audio, voices, product artwork and publishing use. The online speech option sends input text to a third party. The bundled examples run offline once dependencies are installed.
- Science references for soda are linked in the [English plan](assets/soda/en.json) and [Chinese plan](assets/soda/plan.json). The [moon plan](assets/moon/plan.json) links its astronomy source. The [shadow plan](assets/shadow/en.json) explains the geometry and links a light experiment. The example temperatures and simplified particle diagrams are illustrative.

内置旁白由 Kokoro 离线生成，中文使用 zf_xiaoxiao，英文使用 af_heart。模型、字体、FFmpeg 和 Python 库均需另行准备或由依赖安装。商业投放前请核实所用声音、商标、外部素材和发行地区的相关要求。不要把用户的私密文稿提交到在线语音服务。
