"""Rebuild the 20 camera tracks after editing Fantasy Express geometry or lens timing."""
import argparse
import json
from pathlib import Path
import sys

ASSETS = Path(__file__).resolve().parents[1] / "assets"
sys.path.insert(0, str(ASSETS / "fantasy"))
import render

# The original scene updates its camera, skeleton and props inside view().
# Capture world points in the scene's own coordinate system before rasterisation.
PROJECTION = """
  cam.updateMatrixWorld(true)
  const xy = (node,x,y,z) => {
    const p = node.localToWorld(V(x,y,z)).project(cam)
    return [72*(p.x+1),128*(1-p.y)].map(a=>Math.round(a*100)/100)
  }
  const trainLamp = z => xy(window.lampRoot,-.371,1.694,z)
  window.anchor = i===1
    ? [...xy(window.scopeRoot,0,0,.542), ...xy(window.scopeRoot,.044,0,.542),
       ...xy(window.scopeRoot,0,.044,.542)]
    : [...trainLamp(.925), ...trainLamp(-.925), ...xy(window.lampRoot,1.5,1.694,.925)]
"""
SAMPLE = """() => Array.from({length:150},(_,f)=>{
  const t=f/30;
  view(t,t<1.634?0:t<3.201?1:2,0);
  return window.anchor;
})"""
PATCHES = {
    "pilot.js": ("let scope = group(body)", "let scope = globalThis.scopeRoot = group(body)"),
    "loco.js": ("const enamel = assembly(shell)", "globalThis.lampRoot = shell\n  const enamel = assembly(shell)"),
    "look.js": ("renderer.render(scene, cam)", PROJECTION),
}


def instrument(route):
    path = render.urlsplit(route.request.url).path.lstrip("/")
    source = (render.ROOT / path).resolve()
    if (not route.request.url.startswith(render.ORIGIN) or source.parent not in
            [render.ROOT / f"vol{i}" for i in (1, 2, 3)] or source.name not in PATCHES):
        return route.fallback()
    old, new = PATCHES[source.name]
    code = source.read_text("utf8")
    if code.count(old) != 1:
        raise ValueError(f"Check the tracking hook for {path}")
    code = code.replace(old, new).replace("renderer.render(fx, ortho)", "")
    if source.name == "look.js":
        code += "\nwindow.sampleTrack = " + SAMPLE
    route.fulfill(body=code, content_type="text/javascript")


def capture(context, key):
    volume, style = render.volume(key)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    try:
        page.route("**/*.js", instrument)
        page.goto(f"{render.ORIGIN}{volume}/index.html?w=144&style={style}", timeout=120000)
        if errors:
            raise RuntimeError(errors)
        data = page.evaluate("window.sampleTrack()")
        if len(data) != 150 or any(len(row) != 6 or None in row for row in data):
            raise ValueError(f"Invalid screen coordinates in {key}")
        return data
    finally:
        page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", choices=["edge", "chromium", "auto"], default="auto")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    tracks = {}
    with render.webgl(args.browser, False) as ctx:
        for key in render.IDS:
            tracks[str(key)] = capture(ctx, key)
            print("Projected", key, flush=True)
    args.out.parent.mkdir(exist_ok=True, parents=True)
    args.out.write_text(json.dumps(tracks, separators=(",", ":"))+"\n", encoding="utf8")
