"""Check that the highlighted cue lands on visible, changing artwork in every film."""
import sys
from pathlib import Path

import numpy as np
import skia

sys.path.insert(0, str(Path(sys.argv[1]) / "scripts"))
from screening import entries
from finish_cut import recipe
from cut_light import effect


def sample(shot, shift):
    key = shot["key"]
    width, height, fps, seconds, _ = recipe(key)
    assert fps == shot["fps"] and 0 <= min(shot["frames"]) <= max(shot["frames"]) < seconds*fps, key
    assert shot["detail"] in shot["frames"], key
    assert len(shot["notes"]) == 2 and all(shot["notes"]), key
    surface = skia.Surface(width, height)
    canvas = surface.getCanvas()
    scale = 5 if width < height else width / 960
    canvas.scale(scale, scale)
    canvas.clear(0)
    effect(canvas, key, (shot["detail"] + shift) / fps)
    return surface.makeImageSnapshot().toarray()[:, :, 3]


films = list(entries())
assert len({f["key"] for f in films}) == len(films) == 97
for film in films:
    mark = sample(film, 0)
    assert np.count_nonzero(mark) > 10, film["key"]
    assert not np.array_equal(mark, sample(film, -3)), film["key"]
print("Verified 97 timed finishing layers with bilingual notes.")
