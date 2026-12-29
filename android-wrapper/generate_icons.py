"""Generate Android launcher & adaptive icons from ../icon-512.png."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / "icon-512.png"
RES = ROOT / "android" / "app" / "src" / "main" / "res"

LEGACY_SIZES = {
    "mipmap-mdpi": 48,
    "mipmap-hdpi": 72,
    "mipmap-xhdpi": 96,
    "mipmap-xxhdpi": 144,
    "mipmap-xxxhdpi": 192,
}

FOREGROUND_SIZES = {
    "mipmap-mdpi": 108,
    "mipmap-hdpi": 162,
    "mipmap-xhdpi": 216,
    "mipmap-xxhdpi": 324,
    "mipmap-xxxhdpi": 432,
}

def make_round(img: Image.Image) -> Image.Image:
    size = img.size[0]
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size, size), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out

def main() -> None:
    if not SRC.exists():
        raise FileNotFoundError(f"Source icon missing: {SRC}")
    if not RES.exists():
        raise FileNotFoundError(f"Android res folder missing: {RES}")

    src = Image.open(SRC).convert("RGBA")

    for folder, px in LEGACY_SIZES.items():
        target_dir = RES / folder
        target_dir.mkdir(parents=True, exist_ok=True)
        resized = src.resize((px, px), Image.Resampling.LANCZOS)
        resized.save(target_dir / "ic_launcher.png")
        make_round(resized).save(target_dir / "ic_launcher_round.png")

    for folder, px in FOREGROUND_SIZES.items():
        target_dir = RES / folder
        target_dir.mkdir(parents=True, exist_ok=True)
        # Keep artwork comfortably inside the 66% adaptive icon safe zone
        inner_px = int(round(px * 0.68))
        inner = src.resize((inner_px, inner_px), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (px, px), (0, 0, 0, 0))
        offset = (px - inner_px) // 2
        canvas.paste(inner, (offset, offset), inner)
        canvas.save(target_dir / "ic_launcher_foreground.png")

    bg_xml = RES / "values" / "ic_launcher_background.xml"
    bg_xml.parent.mkdir(parents=True, exist_ok=True)
    bg_xml.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<resources>\n"
        '    <color name="ic_launcher_background">#b91c1c</color>\n'
        "</resources>\n",
        encoding="utf-8",
    )

    print("ICONS_GENERATED_OK")

if __name__ == "__main__":
    main()
