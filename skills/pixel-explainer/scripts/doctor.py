"""Offline preflight for the selected film renderers. Never install or download anything."""

import importlib.util
import subprocess
import sys
from importlib import import_module
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def _load(folder, name):
    """Load the bundled helper by filename, avoiding the two render.py modules."""
    path = ASSETS / folder / (name + ".py")
    spec = importlib.util.spec_from_file_location("_film_" + name, path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module


def _encode(ff):
    # Test both required encoders, including MP4 muxing, entirely in memory.
    check = subprocess.run(
        [ff.get_ffmpeg_exe(), "-nostdin", "-v", "error", "-f", "lavfi",
         "-i", "color=s=32x32:r=24:d=0.125", "-f", "lavfi",
         "-i", "anullsrc=r=48000:cl=stereo:d=0.125", "-c:v", "libx264",
         "-threads", "1", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-movflags", "frag_keyframe+empty_moov", "-f", "mp4", "pipe:1"],
        capture_output=True, timeout=25,
    )
    if check.returncode or not all(tag in check.stdout for tag in (b"avc1", b"mp4a", b"mdat")):
        raise RuntimeError(check.stderr.decode("utf8", "replace").strip() or "Invalid MP4")


def _webgl(browser, software):
    # Use exactly the renderer's launch flags, fallback order and offline routes.
    with _load("fantasy", "render").webgl(browser, software) as context:
        page = context.new_page()
        drawn = page.evaluate("""() => {
            const c = document.createElement('canvas');
            c.width = c.height = 1;
            const gl = c.getContext('webgl2');
            if (!gl) return false;
            gl.clearColor(0, 1, 0, 1);
            gl.clear(gl.COLOR_BUFFER_BIT);
            const p = new Uint8Array(4);
            gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, p);
            return p[0] === 0 && p[1] === 255 && p[2] === 0 && p[3] === 255;
        }""")
        if not drawn:
            raise RuntimeError("WebGL 2 framebuffer test failed")


def run(keys, browser="auto", software=False):
    """Print a scoped capability report and return False on blocking failures."""
    selected = set(keys)
    need_skia = any("01" <= k <= "39" or k == "shadow" for k in selected)
    fantasy = any("40" <= k <= "59" for k in selected)
    ready = sys.version_info >= (3, 11)  # hashlib.file_digest in films.py
    print(f"[{'OK' if ready else 'FAIL'}] Python {sys.version.split()[0]} · {sys.executable}")
    if not ready:
        print("  请使用 Python 3.12 / Use Python 3.12 (3.11 minimum).")

    def probe(label, test, fix, optional=False):
        nonlocal ready
        try:
            value = test()
        except Exception as error:
            if not optional:
                ready = False
            reason = str(error).strip().splitlines()
            print(f"[{'WARN' if optional else 'FAIL'}] {label} · {(reason or [type(error).__name__])[0][:180]}")
            print(f"  {fix}")
            return None
        print(f"[OK] {label}" + (f" · {value}" if isinstance(value, str) else ""))
        return value

    pip = "python -m pip install -r "
    basic = pip + ("scripts/requirements.txt" if need_skia or not fantasy else "assets/fantasy/requirements.txt")
    pil = probe("Pillow", lambda: import_module("PIL.ImageFont"), basic)
    numpy = probe("NumPy", lambda: import_module("numpy"), basic)
    ff = probe("imageio-ffmpeg", lambda: import_module("imageio_ffmpeg"), basic)
    if need_skia:
        probe("Skia", lambda: import_module("skia"), basic + " · Ubuntu: sudo apt install libgl1 libegl1")
    if pil:
        def font(name, a, b):
            path = _load("stylebook", "font_paths").font_path(name)
            face = pil.truetype(path, 20)
            if bytes(face.getmask(a)) == bytes(face.getmask(b)):
                raise RuntimeError("Missing glyphs")
            return Path(path).name

        latin = "georgiab.ttf" if fantasy and all("40" <= k <= "59" for k in selected) else "arialbd.ttf"
        probe("英文字体 / Latin", lambda: font(latin, "A", "B"),
              "安装字体 / Install DejaVu Sans or set PIXEL_FONT to a local TTF/OTF.")
        probe("中文字体 / Chinese", lambda: font("msyhbd.ttc", "月", "光"),
              "中文渲染前安装 / Install Noto Sans CJK SC for Chinese or set PIXEL_FONT.", optional=True)
    if ff:
        probe("视频编码 / H.264 + AAC MP4", lambda: _encode(ff),
              "检查 / Check IMAGEIO_FFMPEG_EXE or run python -m pip install --upgrade imageio-ffmpeg")
    if fantasy:
        pw = probe("Playwright", lambda: import_module("playwright.sync_api"),
                   pip + "assets/fantasy/requirements.txt")
        if pw and pil and numpy is not None and ff:
            label = f"WebGL 2 · {browser}" + (" · software" if software else "")
            probe(label, lambda: _webgl(browser, software),
                  "浏览器 / Browser: python -m playwright install chromium · --browser edge · --software")
        else:
            print("[SKIP] WebGL 2 · 先修复缺失依赖 / Resolve missing dependencies first.")
    print("可继续 / Ready" if ready else "请修复后重试 / Fix failures and retry")
    return ready
