# Building the collection · 重建作品集

Use Python 3.12 from the repository root. The scripts assume the Python files and models you provide are trusted. Keep the master videos outside docs. A virtual environment is convenient. A full rebuild can take a while on CPU. Preview one ID before starting the batch.

在仓库根目录运行命令，建议使用 Python 3.12 虚拟环境。请仅运行可信项目。先检查一支预览，再批量渲染。母版保存在 masters 目录，展示页使用 docs 下的压缩副本。

```sh
python -m pip install -r skills/pixel-explainer/scripts/requirements.txt
python skills/pixel-explainer/scripts/demo.py masters 26 --lang both --draft
python skills/pixel-explainer/scripts/demo.py masters 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 --lang both --jobs 3
python tools/stories.py masters
python tools/reel.py masters
python tools/web.py build --masters masters
python tools/web.py check-hd --masters masters --report masters/checks.json
python tools/web.py check --report checks.json
python tools/teaser.py
python tools/package.py --chart
python tools/readmes.py
python tools/audit.py
python tools/masters.py masters masters/checks.json masters/Pixel-Explainer-HD.zip
```

For one style, pass its numeric ID to demo.py and a **two-digit ID** to tools/web.py with --ids, for example `python tools/web.py build --masters masters --ids 04`. The command replaces the selected assets. Rebuild the reel and the animated README headers if the changed art appears there. Keep the two language folders parallel. Run tools/package.py whenever you change skill files.

只重做某一支时，demo.py 用整数编号，web.py 使用 --ids 和两位编号，可再加 --lang zh 或 --lang en。文件将写入对应语言目录。修改技能后运行 tools/package.py。需要更换主题时，参考[创作指南](skills/pixel-explainer/references/field-guide.md)和[脚本接口](skills/pixel-explainer/references/project.md)。

## Review

- Use deterministic seeds. Verify that text fits in both languages and that the picture explains the claim without relying on the subtitles. Check terms such as dew point with the sources listed in the plan.
- Run the offline gallery in a browser. Open a clip, seek to 19 seconds, compare two styles, switch the voice, change languages, and check the downloads. A local web server is optional. Run `python -m http.server 8000 --directory docs --bind 127.0.0.1` and visit [the local gallery](http://127.0.0.1:8000/).
- The video checks decode every frame and the full audio, compare speech with the correct local narration, test motion in each shot and record SHA-256 checksums. Rendered bytes may vary with the font set, encoder, OS and dependencies. The manifest identifies the bundled edition.
- Submit only original or properly licensed material. Keep private customer information, credentials, generated caches, font files and model weights out of contributions.

检查中英文标题和细小标注，核对解说与画面。在浏览器中测试切换画风、跳转时间、切换语言、两侧声音和下载。自动检查读取全部音视频，比较旁白、镜头变化与校验值。编码器或字体变化可能造成文件哈希不同。提交前请检查作品授权和隐私。
