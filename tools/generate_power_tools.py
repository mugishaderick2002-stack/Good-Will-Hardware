"""Generate NAMED power-tool images into shop/static/shop/img/products/power-tools/.

Each image is a clearly named, labeled placeholder. Replace any file with a
real photo keeping the SAME filename to use your own picture.
Requires Pillow. Run: python tools/generate_power_tools.py
"""

import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "shop", "static", "shop", "img", "products", "power-tools")

BRAND = (200, 16, 46)
BRAND_DARK = (143, 10, 32)
ACCENT = (245, 166, 35)
DARK = (31, 36, 48)
WHITE = (255, 255, 255)

# (filename slug, display name)
POWER_TOOLS = [
    ("cordless-drill", "Cordless Drill"),
    ("impact-driver", "Impact Driver"),
    ("hammer-drill", "Hammer Drill"),
    ("rotary-hammer", "Rotary Hammer"),
    ("demolition-hammer", "Demolition Hammer"),
    ("angle-grinder", "Angle Grinder"),
    ("circular-saw", "Circular Saw"),
    ("jigsaw", "Jigsaw"),
    ("reciprocating-saw", "Reciprocating Saw"),
    ("chainsaw", "Chainsaw"),
    ("belt-sander", "Belt Sander"),
    ("orbital-sander", "Orbital Sander"),
    ("random-orbital-sander", "Random Orbital Sander"),
    ("vibration-sander", "Vibration Sander"),
    ("bench-grinder", "Bench Grinder"),
    ("angle-drill", "Angle Drill"),
    ("wall-chaser", "Wall Chaser"),
    ("core-drill", "Core Drill"),
    ("router", "Router"),
    ("planer", "Planer"),
    ("multi-tool", "Multi-Tool (Oscillating)"),
    ("rotary-tool", "Rotary Tool"),
    ("electric-screwdriver", "Electric Screwdriver"),
    ("nail-gun", "Nail Gun"),
    ("heat-gun", "Heat Gun"),
    ("power-sander", "Power Sander"),
    ("cut-off-saw", "Cut-Off Saw"),
    ("concrete-saw", "Concrete Saw"),
    ("cordless-impact-wrench", "Cordless Impact Wrench"),
    ("power-drill", "Power Drill"),
]


def font(size, bold=False):
    candidates = []
    if bold:
        candidates += ["C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    candidates += ["C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def make_image(path, label, slug, size=(600, 600)):
    w, h = size
    img = Image.new("RGB", size, (245, 246, 248))
    d = ImageDraw.Draw(img)
    # header band
    d.rectangle([0, 0, w, 90], fill=DARK)
    d.rectangle([0, 90, w, 96], fill=BRAND)
    d.text((24, 28), "GOOD WILL HARDWARE", font=font(28, bold=True), fill=WHITE)
    d.text((w - 210, 32), "POWER TOOLS", font=font(22, bold=True), fill=ACCENT)
    # placeholder tool glyph box
    d.rounded_rectangle([w // 2 - 130, 170, w // 2 + 130, 430], radius=24, outline=BRAND, width=6, fill=(235, 236, 240))
    d.text((w // 2, 290), "[ image ]", font=font(34, bold=True), fill=BRAND_DARK, anchor="mm")
    d.text((w // 2, 350), slug + ".png", font=font(20), fill=(110, 110, 110), anchor="mm")
    # name
    d.text((w // 2, 500), label, font=font(36, bold=True), fill=DARK, anchor="mm")
    d.rectangle([0, h - 54, w, h], fill=BRAND)
    d.text((w // 2, h - 27), "Rwebikona - Mbarara-Bushenyi Road - Mbarara, Uganda  |  0764176632 / 0743646057",
           font=font(17), fill=WHITE, anchor="mm")
    img.save(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    for slug, label in POWER_TOOLS:
        make_image(os.path.join(OUT, slug + ".png"), label, slug)
    print(f"Wrote {len(POWER_TOOLS)} named power-tool images to {OUT}")
    for slug, label in POWER_TOOLS:
        print(f"  {slug}.png  ->  {label}")


if __name__ == "__main__":
    main()
