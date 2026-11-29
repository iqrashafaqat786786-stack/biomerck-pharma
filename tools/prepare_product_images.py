"""Turns the original product photos (product-photos-original/) into same-size
4:3 web images in src/assets/img/products/<slug>.jpg.

Products with two pack sizes get both photos side by side.
Run:  python tools/prepare_product_images.py   (then python build.py)
To add or replace a photo: put it in product-photos-original/ and edit IMAGES below.
"""
from pathlib import Path
from PIL import Image, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "product-photos-original"
OUT = ROOT / "src" / "assets" / "img" / "products"
W, H = 1200, 900

IMAGES = {  # slug -> one or two source photos (left to right)
    "ceflina": ["ceflina"],
    "gosoft": ["gosoft"],
    "h-corita": ["h-corita-100", "h-corita-250"],
    "ronsuc": ["ronsuc"],
    "kalgiene": ["kalgiene-tablets", "kalgiene-syrup"],
    "k3-d": ["k3-d"],
    "cran-mark": ["cran-mark"],
    "mepnum": ["mepnum"],
    "tabozip": ["tabozip"],
    "vancotech": ["vancotech-500", "vancotech-1g"],
    "zonactam": ["zonactam-1g", "zonactam-2g"],
    "linzovent": ["linzovent"],
    "akxi": ["akxi"],
}


def edge_color(im):
    """Average colour of the photo's outer border, used to pad without a visible seam."""
    w, h = im.size
    strips = [im.crop((0, 0, w, 6)), im.crop((0, h - 6, w, h)), im.crop((0, 0, 6, h)), im.crop((w - 6, 0, w, h))]
    vals = [ImageStat.Stat(s).mean for s in strips]
    return tuple(int(sum(v[i] for v in vals) / len(vals)) for i in range(3))


def fit(im, w, h):
    im = ImageOps.exif_transpose(im).convert("RGB")
    bg = Image.new("RGB", (w, h), edge_color(im))
    im = ImageOps.contain(im, (w, h), Image.LANCZOS)
    bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return bg


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    for slug, parts in IMAGES.items():
        if len(parts) == 1:
            canvas = fit(Image.open(SRC / f"{parts[0]}.jpg"), W, H)
        else:
            canvas = Image.new("RGB", (W, H), "white")
            for i, name in enumerate(parts):
                canvas.paste(fit(Image.open(SRC / f"{name}.jpg"), W // 2, H), (i * W // 2, 0))
        canvas.save(OUT / f"{slug}.jpg", "JPEG", quality=82, optimize=True, progressive=True)
        print("  ", slug)
    print(f"Wrote {len(IMAGES)} images to {OUT}")


if __name__ == "__main__":
    main()
