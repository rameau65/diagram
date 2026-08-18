"""Generate the downscaled README preview images.

README.md renders 30 screenshots. The originals in `docs/screenshots/` are
2400-2800px wide because they are the artifacts people download and inspect,
but the README grid paints them at 252 CSS px and the three inline figures at
838 CSS px. Serving the originals means ~3.7 MB and ~580 MB of decoded bitmap
for one page of thumbnails, and a burst of 30 oversized requests loses races:
individual previews stall in flight and paint blank with no broken-image icon.

This script writes right-sized copies to `docs/screenshots/thumbs/`, which is
what README.md points at. The originals stay in place and every preview links
to its own, so full detail is one click away.

  - grid previews   ->  600px wide, WebP q82  (252 CSS px at 2x)
  - inline figures  -> 1400px wide, WebP q90  (838 CSS px, listed in WIDE below)

WebP rather than PNG: at these sizes it is a third of the palette-PNG bytes,
and the higher quality on the wide figures keeps the dot grid and the small
caps legible. Together that is ~3.7 MB of previews down to ~270 KB.

Run:    python scripts/build-readme-thumbs.py
        python scripts/build-readme-thumbs.py --check   # verify, write nothing
Reqs:   Pillow

The generated files are committed; users of the skill never need to run this.
Re-run it whenever a screenshot in `docs/screenshots/` changes.
"""

from __future__ import annotations

import io
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
SOURCE_DIR = REPO / "docs" / "screenshots"
THUMB_DIR = SOURCE_DIR / "thumbs"

GRID_WIDTH, GRID_QUALITY = 600, 82
WIDE_WIDTH, WIDE_QUALITY = 1400, 90

# Mean per-channel difference (0-255) two encodes of the same source may drift
# by. Across libwebp versions this stays well under 1.0; a thumb built from a
# different screenshot is orders of magnitude above it.
PIXEL_TOLERANCE = 2.0

# Screenshots README renders as full-width figures rather than grid cells.
WIDE = {"architecture.png", "loop.png", "import-drawio.png"}


def target(name: str) -> tuple[int, int]:
    """Return the (width, WebP quality) for a screenshot, by how README uses it."""
    if name in WIDE:
        return WIDE_WIDTH, WIDE_QUALITY
    return GRID_WIDTH, GRID_QUALITY


def render(source: pathlib.Path, width: int, quality: int) -> bytes:
    """Return the WebP bytes of `source` downscaled to `width`."""
    from PIL import Image

    with Image.open(source) as handle:
        image = handle.convert("RGB")
        height = round(image.height * width / image.width)
        image = image.resize((width, height), Image.LANCZOS)

        buffer = io.BytesIO()
        image.save(buffer, "WEBP", quality=quality, method=6)
        return buffer.getvalue()


def matches(existing: bytes, fresh: bytes) -> bool:
    """Whether a committed thumb still depicts the same screenshot as `fresh`.

    Compares decoded pixels rather than bytes: libwebp emits different byte
    streams across encoder versions for identical input, so a byte-exact test
    calls equivalent thumbs stale and is unusable as a CI gate.
    """
    from PIL import Image, ImageChops, ImageStat

    with Image.open(io.BytesIO(existing)) as a, Image.open(io.BytesIO(fresh)) as b:
        left, right = a.convert("RGB"), b.convert("RGB")
        if left.size != right.size:
            return False
        channels = ImageStat.Stat(ImageChops.difference(left, right)).mean
        return sum(channels) / len(channels) <= PIXEL_TOLERANCE


def main(argv: list[str]) -> int:
    check_only = "--check" in argv

    try:
        import PIL  # noqa: F401
    except ImportError:
        print("build-readme-thumbs: Pillow is required (pip install Pillow)")
        return 1

    sources = sorted(p for p in SOURCE_DIR.glob("*.png"))
    if not sources:
        print(f"build-readme-thumbs: no screenshots found in {SOURCE_DIR}")
        return 1

    THUMB_DIR.mkdir(parents=True, exist_ok=True)

    stale: list[str] = []
    generated: set[str] = set()
    before = after = 0
    for source in sources:
        payload = render(source, *target(source.name))
        destination = THUMB_DIR / f"{source.stem}.webp"
        generated.add(destination.name)
        before += source.stat().st_size
        after += len(payload)

        if destination.exists() and matches(destination.read_bytes(), payload):
            continue
        if check_only:
            stale.append(destination.name)
            continue
        destination.write_bytes(payload)

    orphans = sorted(
        p.name for p in THUMB_DIR.iterdir() if p.is_file() and p.name not in generated
    )
    for name in orphans:
        if check_only:
            stale.append(f"{name} (not generated from a screenshot)")
            continue
        (THUMB_DIR / name).unlink()

    if check_only and stale:
        print("build-readme-thumbs: thumbs are stale, re-run the script:")
        for name in stale:
            print(f"  {name}")
        return 1

    print(
        f"OK readme thumbs: {len(sources)} images, "
        f"{before // 1024} KB -> {after // 1024} KB"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
