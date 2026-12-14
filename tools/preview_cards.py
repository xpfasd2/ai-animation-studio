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
    "00": (1.25, 608, 0),
    "01": (1.1, 560, 20),
    "02": (1.6, 560, 0),
    "03": (7.7, 576, -12),
    "04": (8.1, 656, 0),
    "05": (1.05, 640, 0),
    "06": (10.9, 456, -66),
    "07": (1.45, 648, 0),
    "08": (24.75, 576, 0),
    "09": (1.15, 656, 0),
    "10": (7.58, 600, 0),
    "11": (1.35, 568, 44),
    "12": (23.58, 568, -40),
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
    "31": (30.05, 720, -60),
    "32": (14.0, 704, -142),
    "33": (30.55, 720, -16),
    "34": (14.0, 720, -145),
    "35": (30.1, 720, 20),
    "36": (14.0, 720, -146),
    "37": (14.0, 720, -112),
    "38": (30.0, 720, -48),
    "39": (31.12, 720, -40),
    "R2": (13.95, 720, -70),
    "R1": (10.65, 608, 0),
    "moon": (0.46, 720, -5),
    "shadow": (6.8, 720, 0),
}
SHOTS.update({str(n): (1.68, 720, 77) for n in range(40, 60)})

SIZE = (200, 250)
FRAMES = 12


def render(item):
    key = item["id"]
    start, width, offset = SHOTS[key]
    height = width * 5 // 4
    left = (720 - width) // 2
    top = (1280 - height) // 2 + offset
    clip = WATCH / item["enPath"]
    w, h = SIZE
    buf = subprocess.check_output([
        imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-v", "error",
        "-ss", str(start), "-threads", "1", "-filter_threads", "1", "-i", str(clip),
        "-an", "-vf", f"fps=8,crop={width}:{height}:{left}:{top},scale={w}:{h}:flags=lanczos",
        "-frames:v", str(FRAMES), "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
    ])
    step = w * h * 3
    if len(buf) != step * FRAMES:
        raise ValueError(f"Missing preview frames for {key}")
    frames = [Image.frombytes("RGB", SIZE, buf[i:i + step]) for i in range(0, len(buf), step)]
    # Hold the key poses briefly so moving artwork is legible at thumbnail size.
    path = WATCH / "previews" / (key + ".webp")
    frames[0].save(
        path, save_all=True, append_images=frames[1:], loop=0, quality=72,
        duration=[245] + [125] * (FRAMES - 2) + [260], method=4,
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
