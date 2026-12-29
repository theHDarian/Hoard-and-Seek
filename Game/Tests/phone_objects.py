"""Optional private, creator-approved phone controls for the local vision run."""
import hashlib
import io
import os
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageOps

APPROVED = "33770148dca0faec5d3b26c75d7c73afe88223b56473a8c1c8be83436ca4a080"
# Observed 2026-12-28, NOT ideal answers. Compare by title, not array offsets.
# Order follows sorted ZIP members. Never print filenames, EXIF or pixels.
REQUESTS = ("Knight's shield", "Fairy's wand", "Mouse's boat",
            "Frog's crown", "Ants' bridge", "Hamster's bed")
BASELINE = {
    "black-rectangle": (40,80,40,40,80,0),
    "book": (80,40,40,40,80,40),
    "blue-pouch": (80,40,0,40,40,40),
    "scissors": (80,80,40,40,40,40),
    "lavender-case": (80,40,40,40,80,40),
    "yellow-bottle": (80,80,40,40,40,40),
    "red-cap": (40,40,40,80,40,40),
    "gold-tin": (80,0,40,40,40,40),
    "tool-case": (80,80,40,40,40,40),
    "sponge": (80,0,40,40,0,80),
}
CASES = tuple(BASELINE)


def changes(label, titles, marks):
    reference = dict(zip(REQUESTS, BASELINE[label], strict=True))
    current = dict(zip(titles, marks, strict=True))
    return [f"{title} {old} -> {current.get(title)}"
            for title, old in reference.items() if current.get(title) != old]


def archive():
    override = os.getenv("HOARD_OBJECTS_ZIP")
    if override:
        return Path(override)
    path = Path.home() / "Downloads" / "example_irl_objects.zip"
    return path if path.is_file() else None


def squares(path):
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != APPROVED:
            raise ValueError("Unapproved phone archive. No images decoded.")
        source.seek(0)
        with ZipFile(source) as bundle:
            for label, item in zip(CASES, sorted(bundle.namelist()), strict=True):
                with Image.open(io.BytesIO(bundle.read(item)), formats=["JPEG"]) as photo:
                    # Rectangular phone photos can contain edge-to-edge objects.
                    # Preserve the whole view and its proportions in the judge's square.
                    upright = ImageOps.exif_transpose(photo).convert("RGB")
                    square = ImageOps.pad(upright, (384,384), Image.Resampling.LANCZOS,
                                          color=(128,128,128))
                    yield label, square.tobytes()


def run(judge):
    from uses import compare, TITLES
    path = archive()
    if path is None:
        print("SKIP private phone controls (optional archive absent)")
        return
    count = 0
    unique = set()
    for label, pixels in squares(path):
        seen, results = compare(judge, pixels)
        marks = tuple(r.points for r in results)
        if len(marks) != len(TITLES) or any(m not in (0,40,80,None) for m in marks):
            raise AssertionError(f"{label}: invalid ruling")
        print(label, seen.summary() if seen else "retry", marks, flush=True)
        for change in changes(label,TITLES,marks):
            print("REVIEW",label,change)
        unique.add(marks)
        count += 1
    if len(unique) < 2:
        raise AssertionError("Every phone example received identical rulings")
    print(f"Phone controls: {count} objects, {count * len(TITLES)} rulings.")
