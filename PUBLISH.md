# Publishing to GitHub · 发布到 GitHub

This directory is the repository root. The standalone installer is [docs/pixel-explainer.zip](docs/pixel-explainer.zip). Keep the [science gallery](docs/index.html), [Moonbound](docs/night/index.html) [Fantasy 3D](docs/fantasy/index.html) and [Moving Pictures](docs/atlas/index.html) in docs. Together they contain 194 videos across 92 styles, including both languages, reels and bonus films. Keep the [prompt library](docs/prompts/index.html) with its two Markdown editions and generated prompts.js. Keep the 1080p masters outside Git history for release downloads.

以下命令供仓库所有者决定公开时使用。请保留 docs 下的科普展厅、docs/night 下的奔月计划、docs/fantasy 下的魔幻 3D 展厅和 docs/atlas 下的流动画册。四个系列共 92 种画风，含中英文成片、混剪及番外共 194 支视频。保留 docs/prompts 里的提示词库及中英文文字版。安装包位于 docs/pixel-explainer.zip。1080p 母版单独打包，适合用作 Release 附件。

1. Review [LICENSE](LICENSE), [credits and notices](skills/pixel-explainer/NOTICES.md), author identity and the public examples. Confirm that the proposed license matches your intent. Run `python tools/audit.py`.
2. Create an empty repository under the intended owner, for example `ai-animation-studio`. Skip GitHub's README, license and ignore-file generators. Use your own signed-in GitHub account. Keep it private until you intend to publish.
3. Use the existing local main branch if present. For an extracted source ZIP with no .git directory, first run the following once.

```sh
git init -b main
git add .
git commit -m "Release AI Animation Studio with 92 bilingual animation styles"
```

4. In the repository root, replace OWNER and the repository name with the actual destination. If origin already exists, inspect it with `git remote -v` before pushing.

```sh
git remote add origin https://github.com/OWNER/ai-animation-studio.git
git push -u origin main
```

5. For the gallery, follow [GitHub’s branch publishing guide](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site). In Settings → Pages, select Deploy from a branch, main and /docs. Save. Confirm the published URL and add it to the repository's About section. Append `?lang=zh` or `?lang=en` for a direct language link. The gallery falls back to the browser language.
6. Test the widescreen player at `atlas/index.html?lang=en&id=202b` and switch the prompt tab to Motion. Test a single 3D film at `fantasy/index.html?lang=en&id=51` and the topic editor at `prompts/index.html?lang=en&series=fantasy&id=51&topic=1`. Test the Moonbound link in both languages. Direct links end in `night/index.html?lang=en` and `night/index.html?lang=zh`. Optionally attach the skill ZIP and master archives to a release. Review [Pages size and bandwidth limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) as traffic or the collection grows.

发布前核对 MIT 授权范围、贡献者署名和展示素材。用自己的 GitHub 账号创建一个空仓库，确认目标地址。只有下载的源码 ZIP 需要执行上面的初始化与首次提交步骤。在本地 Git 项目中确认 origin 后再推送。到仓库设置里的 Pages 选择 main 分支和 /docs 目录，保存后用页面给出的实际网址访问。加上 ?lang=zh 或 ?lang=en 可直接进入对应语言。需要分发母版时，将独立压缩包放在 Release 附件中。

用 `atlas/index.html?lang=zh&id=202b` 播放横屏影片并切换到动作提示词。用 `fantasy/index.html?lang=zh&id=51` 试播青花龙宫，核对换题和返回展厅的链接。分别从中英文首页进入《奔月计划》，确认语言选择一致。中文直达路径为 `night/index.html?lang=zh`，英文为 `night/index.html?lang=en`。

For troubleshooting see [GitHub's guide to importing a local repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/adding-locally-hosted-code-to-github).
