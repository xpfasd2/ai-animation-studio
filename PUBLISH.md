# Publishing to GitHub · 发布到 GitHub

This directory is the repository root. The small standalone installer is [docs/pixel-explainer.zip](docs/pixel-explainer.zip). The gallery, including all playable films, lives in docs. The separate 1080p masters are intended for release downloads, outside the Git history.

以下命令供仓库所有者决定公开时使用。仓库根目录已经包含源码和可播放的完整展厅。小安装包位于 docs/pixel-explainer.zip。1080p 母版单独打包，适合用作 Release 附件。

1. Review [LICENSE](LICENSE), [credits and notices](skills/pixel-explainer/NOTICES.md), author identity and the public examples. Confirm that the proposed license matches your intent. Run `python tools/audit.py`.
2. Create an empty repository under the intended owner, for example `pixel-explainer`. Skip GitHub's README, license and ignore-file generators. Use your own signed-in GitHub account. Keep it private until you intend to publish.
3. Use the existing local main branch if present. For an extracted source ZIP with no .git directory, first run the following once.

```sh
git init -b main
git add .
git commit -m "Release Pixel Explainer with 31 bilingual styles"
```

4. In the repository root, replace OWNER and the repository name with the actual destination. If origin already exists, inspect it with `git remote -v` before pushing.

```sh
git remote add origin https://github.com/OWNER/pixel-explainer.git
git push -u origin main
```

5. For the gallery, follow [GitHub’s branch publishing guide](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site). In Settings → Pages, select Deploy from a branch, main and /docs. Save. Confirm the published URL and add it to the repository's About section. Append `?lang=zh` or `?lang=en` for a direct language link. The gallery falls back to the browser language.
6. Optionally attach the skill ZIP and the master archive to a release. The checked-in gallery uses ordinary Git files. Review [Pages size and bandwidth limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) as traffic or the collection grows.

发布前核对 MIT 授权范围、贡献者署名和展示素材。用自己的 GitHub 账号创建一个空仓库，确认目标地址。只有下载的源码 ZIP 需要执行上面的初始化与首次提交步骤。在本地 Git 项目中确认 origin 后再推送。到仓库设置里的 Pages 选择 main 分支和 /docs 目录，保存后用页面给出的实际网址访问。加上 ?lang=zh 或 ?lang=en 可直接进入对应语言。需要分发母版时，将独立压缩包放在 Release 附件中。

For troubleshooting see [GitHub's guide to importing a local repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/adding-locally-hosted-code-to-github).
