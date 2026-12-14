# AI Animation Studio

**English** · [简体中文](README.zh-CN.md)　|　[Download the skill](https://raw.githubusercontent.com/xpfasd2/ai-animation-studio/main/docs/pixel-explainer.zip) · [Fantasy 3D](#fantasy) · [62 prompt pairs](docs/prompts/en.md) · [Moonbound](#moonbound) · [Science gallery](#gallery) · [MIT](LICENSE)

Generate vertical animations with the **Pixel Explainer** AI skill for Codex, powered by Python and Three.js. Explore **60 styles** across 31 science explainers, 9 Moonbound shorts and 20 fantasy worlds. The English and Chinese editions include **128 videos** with reels and bonus films.

[Watch the 3D films](https://xpfasd2.github.io/ai-animation-studio/fantasy/?lang=en) · [Play Moonbound](https://xpfasd2.github.io/ai-animation-studio/night/?lang=en) · [Compare science styles](https://xpfasd2.github.io/ai-animation-studio/?lang=en) · [Edit a prompt](https://xpfasd2.github.io/ai-animation-studio/prompts/?lang=en&id=51&mode=polish)

<a id="fantasy"></a>
## Fantasy Express · 20 Three.js worlds

[![Twenty travelers in four groups of five](docs/fantasy/preview.webp)](docs/fantasy/styles.jpg)

[Open the 3D gallery locally](docs/fantasy/index.html) · [All 20 styles](docs/fantasy/styles.jpg) · [Scene and sound guide](skills/pixel-explainer/references/fantasy.md) · [Edit a prompt](docs/prompts/index.html)

Follow the mechanical bird from the train to the traveler’s glove. At 2.6 seconds, look inside the telescope for a tiny reflection. The bird banks past the gondola at 4.2 seconds. Each five-second film has its own 3D characters, architecture, materials, score and synthesized effects. Switch between the train, portrait and wide shots in the gallery. The English and Chinese editions localize the opening title and closing line. The close-up stays clear and the score has no dialogue.

<details>
<summary>Watch the 20 films in either language and copy a brief</summary>

| ID | Style | English | 中文 | Prompt |
| --- | --- | --- | --- | --- |
| 40 | Orbit at Night | [EN](docs/fantasy/en/40.mp4) | [中文](docs/fantasy/zh/40.mp4) | [Brief](docs/prompts/en.md#p-40) |
| 41 | Vermilion Peaks | [EN](docs/fantasy/en/41.mp4) | [中文](docs/fantasy/zh/41.mp4) | [Brief](docs/prompts/en.md#p-41) |
| 42 | Aurora Crystals | [EN](docs/fantasy/en/42.mp4) | [中文](docs/fantasy/zh/42.mp4) | [Brief](docs/prompts/en.md#p-42) |
| 43 | Dreaming Deep | [EN](docs/fantasy/en/43.mp4) | [中文](docs/fantasy/zh/43.mp4) | [Brief](docs/prompts/en.md#p-43) |
| 44 | Geometric Worlds | [EN](docs/fantasy/en/44.mp4) | [中文](docs/fantasy/zh/44.mp4) | [Brief](docs/prompts/en.md#p-44) |
| 45 | Gilded Hours | [EN](docs/fantasy/en/45.mp4) | [中文](docs/fantasy/zh/45.mp4) | [Brief](docs/prompts/en.md#p-45) |
| 46 | Firefly Grove | [EN](docs/fantasy/en/46.mp4) | [中文](docs/fantasy/zh/46.mp4) | [Brief](docs/prompts/en.md#p-46) |
| 47 | Cloudwhale Candy | [EN](docs/fantasy/en/47.mp4) | [中文](docs/fantasy/zh/47.mp4) | [Brief](docs/prompts/en.md#p-47) |
| 48 | Phoenix Rising | [EN](docs/fantasy/en/48.mp4) | [中文](docs/fantasy/zh/48.mp4) | [Brief](docs/prompts/en.md#p-48) |
| 49 | Stained Glass Sky | [EN](docs/fantasy/en/49.mp4) | [中文](docs/fantasy/zh/49.mp4) | [Brief](docs/prompts/en.md#p-49) |
| 50 | Cloud Library | [EN](docs/fantasy/en/50.mp4) | [中文](docs/fantasy/zh/50.mp4) | [Brief](docs/prompts/en.md#p-50) |
| 51 | Porcelain Palace | [EN](docs/fantasy/en/51.mp4) | [中文](docs/fantasy/zh/51.mp4) | [Brief](docs/prompts/en.md#p-51) |
| 52 | Neon Circuits | [EN](docs/fantasy/en/52.mp4) | [中文](docs/fantasy/zh/52.mp4) | [Brief](docs/prompts/en.md#p-52) |
| 53 | Temple of Sands | [EN](docs/fantasy/en/53.mp4) | [中文](docs/fantasy/zh/53.mp4) | [Brief](docs/prompts/en.md#p-53) |
| 54 | Paper Cranes | [EN](docs/fantasy/en/54.mp4) | [中文](docs/fantasy/zh/54.mp4) | [Brief](docs/prompts/en.md#p-54) |
| 55 | Ghost Theatre | [EN](docs/fantasy/en/55.mp4) | [中文](docs/fantasy/zh/55.mp4) | [Brief](docs/prompts/en.md#p-55) |
| 56 | Amber Hive | [EN](docs/fantasy/en/56.mp4) | [中文](docs/fantasy/zh/56.mp4) | [Brief](docs/prompts/en.md#p-56) |
| 57 | Moonlit Bamboo | [EN](docs/fantasy/en/57.mp4) | [中文](docs/fantasy/zh/57.mp4) | [Brief](docs/prompts/en.md#p-57) |
| 58 | Thunder Peak | [EN](docs/fantasy/en/58.mp4) | [中文](docs/fantasy/zh/58.mp4) | [Brief](docs/prompts/en.md#p-58) |
| 59 | Peacock Garden | [EN](docs/fantasy/en/59.mp4) | [中文](docs/fantasy/zh/59.mp4) | [Brief](docs/prompts/en.md#p-59) |

</details>

After unpacking the skill, run these commands from the pixel-explainer folder. If you have Microsoft Edge, you can skip the Chromium installation and pass `--browser edge` when rendering.

```sh
python -m pip install -r assets/fantasy/requirements.txt
python -m playwright install chromium
python scripts/brief.py 54 --lang en --topic "The journey of a seed"
python assets/fantasy/render.py output 40 45 54 --draft
python assets/fantasy/render.py output 54 --lang both
```

The last command renders the built-in Paper Cranes scene into clean, zh and en. For a new subject, use the printed brief to redesign the actual models and motion in a working copy. The [3D guide](skills/pixel-explainer/references/fantasy.md) maps each ID to the scene files. The supplied Three.js modules carry their [MIT license](skills/pixel-explainer/assets/fantasy/three/LICENSE).

<a id="moonbound"></a>
## Moonbound · Nine ways to reach the Moon

The Doer starts building. The Perfectionist keeps refining the plans. Who gets there first? Each 36-second film follows six attempts through movement, original music and Foley. Watch the fourth flight at 14.8 seconds. A different canopy catches the rider in each world. Compare the landing with the leap to the Moon at 33.9 seconds. The characters never speak. Their moving name tags and the closing message change with the language.

[![All nine Moonbound styles, from Moonlit Sticks to Astral Express](docs/night/en.webp)](docs/night/en/reel.mp4)

**[Play the English reel](docs/night/en/reel.mp4)** · [中文混剪](docs/night/zh/reel.mp4) · [Style chart](docs/night/styles.jpg) · [Compare films locally](docs/night/index.html) · [Animation guide](skills/pixel-explainer/references/moonbound.md)

| ID | Style | English | 中文 |
| --- | --- | --- | --- |
| 31 | Moonlit Sticks | [EN](docs/night/en/31.mp4) | [中文](docs/night/zh/31.mp4) |
| 32 | Phosphor Radar | [EN](docs/night/en/32.mp4) | [中文](docs/night/zh/32.mp4) |
| 33 | Gilded Koi | [EN](docs/night/en/33.mp4) | [中文](docs/night/zh/33.mp4) |
| 34 | Pastel Ascent | [EN](docs/night/en/34.mp4) | [中文](docs/night/zh/34.mp4) |
| 35 | Etched Airship | [EN](docs/night/en/35.mp4) | [中文](docs/night/zh/35.mp4) |
| 36 | Air Rally | [EN](docs/night/en/36.mp4) | [中文](docs/night/zh/36.mp4) |
| 37 | X-Ray Manta | [EN](docs/night/en/37.mp4) | [中文](docs/night/zh/37.mp4) |
| 38 | Art Nouveau | [EN](docs/night/en/38.mp4) | [中文](docs/night/zh/38.mp4) |
| 39 | Astral Express | [EN](docs/night/en/39.mp4) | [中文](docs/night/zh/39.mp4) |

## The soda collection · Science in motion

**One can. 31 worlds.** Why do water droplets form on a cold soda can? Follow the same explanation in 31 visual styles, each with its own score and narration in English and Mandarin.

[![Five short excerpts from Shadow Play, Clay Cat, Pixel Beach, Monster Graffiti and Luminous Forest](docs/en.webp)](docs/en/reel.mp4)

**[Play the English reel](docs/en/reel.mp4)** · [中文混剪](docs/zh/reel.mp4) · [Style sheet](skills/pixel-explainer/references/styles.jpg) · [English subtitles](docs/en/captions.srt)

**Interactive gallery.** Open [docs/index.html](docs/index.html) in a local browser after downloading the repository. You can switch languages mid-shot, compare two styles at the same time and download any film. The table below links directly to the MP4 files. If GitHub displays a file preview, use its download button.

## Direct the next shot

[Browse the prompts](docs/prompts/en.md) · [中文提示词](docs/prompts/zh.md) · [Open the offline prompt library](docs/prompts/index.html)

Each of the 62 films has two prompts in each language. Choose **Create** for a new animation or **Polish** to revise an existing shot. In **New topic**, enter a different subject to keep the visual treatment while rewriting the action. Copy the result into Codex with the skill installed. For a revision, include your film or editable project.

[Try polishing the porcelain dragon shot](https://xpfasd2.github.io/ai-animation-studio/prompts/?lang=en&mode=polish&id=51). At 2.5 seconds the traveler follows a porcelain flower. Check that the blue inlay stays inside the petals and the flower clears the eyes. Compare matching frames before and after the adjustment.

From the skill directory, print a brief with the following commands. The rendering commands below produce videos.

```sh
python scripts/brief.py 33 --lang en
python scripts/brief.py 51 --mode polish --lang en
python scripts/brief.py 04 --topic "How a bicycle pump works" --lang en
python scripts/brief.py 04 --topic "How a bicycle pump works" --mode polish --lang en
```

## Try it

1. Download [pixel-explainer.zip](https://raw.githubusercontent.com/xpfasd2/ai-animation-studio/main/docs/pixel-explainer.zip). Unzip the enclosed pixel-explainer folder into `~/.agents/skills/` or the [skill location for your Codex client](https://developers.openai.com/codex/skills/). Check for `pixel-explainer/SKILL.md`. If the folder already exists, back it up first.
2. In the installed folder, use Python 3.12 and the same environment for dependency installation and rendering. A virtual environment is recommended. Install a local CJK font such as Noto Sans CJK SC for Chinese. On Ubuntu, install fonts-noto-cjk, libgl1 and libegl1 for the Skia renderer.
3. Open a fresh Codex session. Try a prompt below, or run the commands yourself.

```sh
python -m pip install -r scripts/requirements.txt
python assets/nightshift/render.py output 31 32 --lang both --jobs 2
python scripts/demo.py output 21 30 --lang both --draft
python scripts/demo.py output 21 30 --lang both --jobs 2
```

The first render creates Moonlit Sticks and Phosphor Radar (36 s, 30 fps). The two demo commands preview and render Shadow Play and Luminous Forest (30 s, 24 fps). Both collections export 1080 × 1920 masters to output/en and output/zh. Use one worker if memory is limited. Local rendering requires no API key.

> $pixel-explainer Compare frames at 23 and 25 seconds in Shadow Play and Luminous Forest. Refine the fog on both lenses. Keep a clear rim and let fine beads form before they join. Render both films with the bundled English narration.

> $pixel-explainer Make a 20-second explainer about why a pencil looks bent in water. Draw the rays crossing the waterline in blueprint style 04. Render English and Mandarin versions with captions and music.

### Make a new subject

Science presets 00–30 reproduce the soda story. For another subject, the skill writes a fresh plan.json and scene.py. Reuse the drawing primitives, then illustrate the mechanism specific to the new question. See the [project interface](skills/pixel-explainer/references/project.md), [field guide](skills/pixel-explainer/references/field-guide.md), [moon phases example](skills/pixel-explainer/assets/moon) and [31 science style sources](skills/pixel-explainer/references/styles.md).

```sh
python scripts/studio.py assets/moon output/moon --speech none
```

Voice options include your own WAV files, installed Windows voices and optional local Kokoro. The online speech backend requires explicit selection. The built-in soda voice tracks work offline once dependencies are installed. For other topics, the studio starts with music, effects and captions unless you choose narration. Run only trusted Python scene files.

## Gallery

31 styles × 2 languages. Every linked film has on-screen labels, a matching voice-over and subtitles. Watch a burst, porcelain petals and pixel steps frame a single molecule at 10 seconds. Compare the dew point diagrams at 14 seconds. At 26 seconds, watch what the sliding drop uncovers in each pair of glasses.

| ID | Style | English | 中文 |
| --- | --- | --- | --- |
| 00 | Pixel Beach | [EN](docs/en/00.mp4) | [中文](docs/zh/00.mp4) |
| 01 | Pop Art | [EN](docs/en/01.mp4) | [中文](docs/zh/01.mp4) |
| 02 | Ink Wash | [EN](docs/en/02.mp4) | [中文](docs/zh/02.mp4) |
| 03 | Chalkboard | [EN](docs/en/03.mp4) | [中文](docs/zh/03.mp4) |
| 04 | Blueprint | [EN](docs/en/04.mp4) | [中文](docs/zh/04.mp4) |
| 05 | Neon City | [EN](docs/en/05.mp4) | [中文](docs/zh/05.mp4) |
| 06 | Swiss Grid | [EN](docs/en/06.mp4) | [中文](docs/zh/06.mp4) |
| 07 | Cut Paper | [EN](docs/en/07.mp4) | [中文](docs/zh/07.mp4) |
| 08 | Cel Animation | [EN](docs/en/08.mp4) | [中文](docs/zh/08.mp4) |
| 09 | Liquid Metal | [EN](docs/en/09.mp4) | [中文](docs/zh/09.mp4) |
| 10 | Field Guide | [EN](docs/en/10.mp4) | [中文](docs/zh/10.mp4) |
| 11 | Film Noir | [EN](docs/en/11.mp4) | [中文](docs/zh/11.mp4) |
| 12 | Deep Dive | [EN](docs/en/12.mp4) | [中文](docs/zh/12.mp4) |
| 13 | Western Sunset | [EN](docs/en/13.mp4) | [中文](docs/zh/13.mp4) |
| 14 | Stained Glass | [EN](docs/en/14.mp4) | [中文](docs/zh/14.mp4) |
| 15 | Indigo Stitch | [EN](docs/en/15.mp4) | [中文](docs/zh/15.mp4) |
| 16 | Woodblock Waves | [EN](docs/en/16.mp4) | [中文](docs/zh/16.mp4) |
| 17 | Rubber Hose | [EN](docs/en/17.mp4) | [中文](docs/zh/17.mp4) |
| 18 | Clockwork Stage | [EN](docs/en/18.mp4) | [中文](docs/zh/18.mp4) |
| 19 | Clay Cat | [EN](docs/en/19.mp4) | [中文](docs/zh/19.mp4) |
| 20 | Surreal Dream | [EN](docs/en/20.mp4) | [中文](docs/zh/20.mp4) |
| 21 | Shadow Play | [EN](docs/en/21.mp4) | [中文](docs/zh/21.mp4) |
| 22 | Blue Porcelain | [EN](docs/en/22.mp4) | [中文](docs/zh/22.mp4) |
| 23 | Dunhuang | [EN](docs/en/23.mp4) | [中文](docs/zh/23.mp4) |
| 24 | Pocket Arcade | [EN](docs/en/24.mp4) | [中文](docs/zh/24.mp4) |
| 25 | Analog TV | [EN](docs/en/25.mp4) | [中文](docs/zh/25.mp4) |
| 26 | Isometric Factory | [EN](docs/en/26.mp4) | [中文](docs/zh/26.mp4) |
| 27 | Polar Origami | [EN](docs/en/27.mp4) | [中文](docs/zh/27.mp4) |
| 28 | Monster Graffiti | [EN](docs/en/28.mp4) | [中文](docs/zh/28.mp4) |
| 29 | Sand Art | [EN](docs/en/29.mp4) | [中文](docs/zh/29.mp4) |
| 30 | Luminous Forest | [EN](docs/en/30.mp4) | [中文](docs/zh/30.mp4) |

## Two more subjects

| Study | English | 中文 | Project |
| --- | --- | --- | --- |
| Lunar phases · 9 s | [Watch](docs/en/moon.mp4) | [观看](docs/zh/moon.mp4) | [Pixel sky](skills/pixel-explainer/assets/moon) |
| Moving shadows · 10 s | [Watch](docs/en/shadow.mp4) | [观看](docs/zh/shadow.mp4) | [Reuse style 26](skills/pixel-explainer/assets/shadow) |

## Build and contribute

[Rebuild the gallery and run checks](CONTRIBUTING.md) · [Prepare a GitHub release](PUBLISH.md) · [Credits and usage notes](skills/pixel-explainer/NOTICES.md)

Tested on Windows with Python 3.12. The portable font resolver also looks for Linux and macOS fonts. Different fonts may change text spacing. The artwork simulates materials such as clay, sand and cut paper in 2D. Narration uses offline Kokoro inference. Models, third-party binaries and fonts are separate from this repository. See the [MIT license](LICENSE) and the usage notes before distributing your own versions.
