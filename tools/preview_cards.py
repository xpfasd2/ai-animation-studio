"""Extract short silent loops for the two READMEs from the published videos."""

import argparse
import subprocess
from concurrent.futures import ThreadPoolExecutor

import imageio_ffmpeg
from PIL import Image

from showcase import WATCH, films

# Start in seconds, crop width, vertical offset from centre. Keep the action
# inside a 4:5 window, above the captions and below the shot headings.
SHOTS = {
    "00": (1.64, 616, 20),
    "01": (1.1, 560, 20),
    "02": (1.6, 560, 0),
    "03": (7.7, 576, -12),
    "04": (8.1, 656, 0),
    "05": (1.05, 640, 0),
    "06": (1.23, 520, 24),
    "07": (1.45, 648, 0),
    "08": (1.34, 600, 32),
    "09": (1.15, 656, 0),
    "10": (7.58, 600, 0),
    "11": (1.35, 568, 44),
    "12": (1.29, 560, -10),
    "13": (1.2, 576, 2),
    "14": (1.3, 632, 0),
    "15": (1.55, 648, 0),
    "16": (1.75, 616, 0),
    "17": (0.95, 600, 12),
    "18": (0.65, 576, 0),
    "19": (1.15, 616, 0),
    "20": (1.5, 664, 0),
    "21": (1.1, 600, 0),
    "22": (1.15, 624, 0),
    "23": (23.7, 648, 0),
    "24": (1.5, 504, -42),
    "25": (24.72, 464, -80),
    "26": (0.6, 648, 0),
    "27": (23.45, 552, -28),
    "28": (0.9, 656, 0),
    "29": (24.1, 472, -112),
    "30": (1.55, 632, 0),
    "31": (29.57, 720, 100),
    "32": (14.0, 704, -142),
    "33": (29.60, 720, 112),
    "34": (14.0, 720, -145),
    "35": (29.64, 720, 106),
    "36": (14.0, 720, -146),
    "37": (29.63, 720, 108),
    "38": (29.46, 720, 98),
    "39": (29.58, 720, 100),
    "R2": (25.45, 688, 148),
    "R1": (15.86, 638, 0),
    "moon": (5.96, 666, -7),
    "shadow": (7.44, 718, 24),
}
SHOTS.update({str(n): (1.74, 720, 36) for n in range(40, 60)})

SIZE = (200, 250)
FRAMES = 12


def extract(item, shot, count):
    start, width, offset = shot
    height = width * 5 // 4
    left = (720 - width) // 2
    top = (1280 - height) // 2 + offset
    clip = WATCH / item["enPath"]
    w, h = SIZE
    buf = subprocess.check_output([
        imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-v", "error",
        "-ss", str(start), "-threads", "1", "-filter_threads", "1", "-i", str(clip),
        "-an", "-vf", f"fps=8,crop={width}:{height}:{left}:{top},scale={w}:{h}:flags=lanczos",
        "-frames:v", str(count), "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
    ])
    step = w * h * 3
    if len(buf) != step * count:
        raise ValueError(f"Missing preview frames for {item['id']}")
    return [Image.frombytes("RGB", SIZE, buf[i:i + step]) for i in range(0, len(buf), step)]


def render(item):
    key = item["id"]
    if item["seconds"] == 5:
        # Hold the portrait before the cut to the wings. The clasp opens during the hold.
        frames = extract(item, SHOTS[key], 11) + extract(item, (3.78, 662, -24), 6)
        durations = [240] + [125] * 9 + [240] + [125] * 5 + [330]
    elif key.isdecimal():
        # Establish the style before cutting in to the workbench or dew point.
        detail = (25.63, 672, 165) if int(key) >= 31 else (16.63, 650, 0)
        if key == "00":
            detail = (16.63, 640, -24)
        frames = extract(item, SHOTS[key], 7) + extract(item, detail, 8)
        durations = [290] + [125] * 5 + [210] + [125] * 7 + [340]
    else:
        frames = extract(item, SHOTS[key], FRAMES)
        durations = [245] + [125] * (FRAMES - 2) + [260]
    # Hold the key poses briefly so moving artwork is legible at thumbnail size.
    path = WATCH / "previews" / (key + ".webp")
    frames[0].save(
        path, save_all=True, append_images=frames[1:], loop=0, quality=72,
        duration=durations, method=4,
    )
    return path.stat().st_size


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ids", nargs="*", help="Optional IDs, e.g. 22 39 51 R1 moon")
    ap.add_argument("--jobs", type=int, default=3)
    args = ap.parse_args()
    if set(args.ids) - SHOTS.keys() or args.jobs < 1:
        ap.error("Choose existing IDs and at least one job")
    (WATCH / "previews").mkdir(parents=True, exist_ok=True)
    items = [r for r in films() if not args.ids or r["id"] in args.ids]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        sizes = list(pool.map(render, items))
    print(f"{len(items)} loops, {sum(sizes) / 1e6:.2f} MB, largest {max(sizes) // 1000} kB")
