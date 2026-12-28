"""Synthetic outline calibration for the local judge. Use Shield Lab Python, no camera."""
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "Host"))
from colour_cutouts import cap
from duel import gem
from judges import Judge
import outlines


def examples():
    yield "marked cap", cap(), "circle"
    yield "square", gem(1), "rectangle"
    for name, expected in (("ring", "circle"), ("oval", "near_circle"), ("card", "rectangle"),
                           ("rounded box", "near_rectangle"), ("triangle", "other"),
                           ("rotated square", "rectangle"), ("off edge", "unclear"),
                           ("clipped", "unclear"), ("empty", "unclear")):
        bg = "#8997a3"
        image = Image.new("RGB", (384, 384), bg)
        draw = ImageDraw.Draw(image)
        if name == "ring":
            draw.ellipse((51, 51, 333, 333), fill="#efc432")
            draw.ellipse((131, 131, 253, 253), fill=bg)
        elif name == "oval":
            draw.ellipse((43, 98, 341, 286), fill="#28a758")
        elif name == "card":
            draw.rectangle((46, 108, 338, 276), fill="#fafaef")
            draw.ellipse((132, 132, 252, 252), fill="#d82835")
        elif name == "rounded box":
            draw.rounded_rectangle((44, 91, 340, 293), 60, fill="#2868a9")
        elif name == "triangle":
            draw.polygon([(45, 314), (192, 45), (339, 314)], fill="#ffce33")
        elif name == "rotated square":
            draw.polygon([(192, 32), (352, 192), (192, 352), (32, 192)], fill="#31a161")
        elif name == "off edge":
            draw.rectangle((64, 90, 510, 294), fill="#1869a6")
        elif name == "clipped":
            draw.ellipse((-121, -80, 316, 449), fill="#d82835")
        yield name, image.tobytes(), expected


def run(judge):
    hits = count = 0
    for name, rgb, expected in examples():
        result = outlines.evaluate(judge, rgb, "ROUND")
        hits += result.detail == expected
        count += 1
        print(name, "expected", expected, "observed", result.detail,
              round(result.seconds, 2), "s", flush=True)
    print(hits, "of", count, "outline labels as expected", flush=True)


if __name__ == "__main__":
    judge = Judge("Qwen")
    try:
        judge.start()
        run(judge)
    finally:
        judge.close()
