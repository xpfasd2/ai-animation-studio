# Shot finishing · 双语成片精修

## Check the cut first

Use the built-in film ID only when the source matches the original layout, camera and edit. The renderer checks aspect, rate, duration and sound, but it cannot recognize the subject. Start from the original full-quality render with AAC audio. Never stack this pass on a published MP4. The download contains code and art assets. Generate the masters separately.

按片号匹配原始母片，先检查镜头和时间线。换题材或修改运镜后，先在工程副本里重新定位动作和光效。不要拿网页成片反复压制。中英文使用同一组时间点，各自保留原音轨。

| ID | Path under a collection root | Timing | Inspect |
| --- | --- | --- | --- |
| 40–59 | fantasy/zh/51.mp4 | 5 s, 30 fps | Rail reflections at 0.8 s, near and far motifs, eyes and final lettering |
| 101–113, 201–219, 202b | atlas/zh/217.mp4 | 6 s, 24 fps | Three scene-specific frames and the settling motion |
| 31–39, night-reel | night/zh/31.mp4, night/zh/reel.mp4 | 36 s, 30 fps | Launch rings, wake and arrival arc during the zoom |
| 00–30, reel | zh/00.mp4, zh/reel.mp4 | 30 s, 24 fps | Beads within the rim at 24.8 s and the return to the can at 28.5 s |
| moon, shadow | zh/moon.mp4, zh/shadow.mp4 | 9 or 10 s, 24 fps | Orbital highlight or moving light tip |

Replace `zh` with `en` for English. The short prompts use the original ID and language. For new subjects use `--topic` so that the source coordinates and motifs stay out of the new brief.

```sh
python scripts/brief.py 51 --mode polish --lang zh
python scripts/atlas.py prompt 217 --part polish --lang en
python -m pip install -r scripts/requirements.txt
python scripts/finish_cut.py 51 masters/fantasy/zh/51.mp4 --out revised/fantasy/zh/51.mp4
python scripts/finish_cut.py 217 masters/atlas/en/217.mp4 --out revised/atlas/en/217.mp4
python scripts/screening.py revised --before previous --out review.html
python scripts/screening.py revised --out revised/index.html
```

## Review and deliver

Open the HTML beside the media folders. The page links to local files, so keep the relative paths intact. It works with a subset. Every included edition must have a matching path under `--before` when comparing. The left player is muted. The gold Detail button locates the finishing accent. Use the cue buttons, ±1 frame and half speed to compare the same action. A browser can drift during playback. Pause on a cue to realign. For a hosted page, append `?id=51&lang=en&cue=detail` to open the marked frame.

在本地打开 review.html。左侧为旧版，右侧为新版。点金色「精修细节」跳到本片的重点画面，再逐帧查看反光是否越界、切点是否跳变、字幕是否被挡。回到正常速度检查节奏与声音。若只看新版，省略 `--before`。移交时保留视频和网页的相对位置。

The output is H.264 with copied audio, 720×1280 portrait or 1280×720 landscape. The command checks the decoded frame count before replacing the destination. `--replace` permits replacing a previous output only. Preserve masters and keep a copy of the preceding release. Compare the list of paths and frame counts against that release and verify copied audio before publishing.

For changes to the finishing pass, edit the matching module in a working copy. Use `cut_light.py` for condensation, `cut_stage.py` for flight, optics and edit lists, `cut_worlds.py` for train motifs and `cut_wide.py` for landscape effects. Update both languages in `assets/cut_notes.json` with a visible action and a check on placement. Verify both languages against the same frames. The screen-space layer cannot correct geometry or occlusion behind a 3D object.
