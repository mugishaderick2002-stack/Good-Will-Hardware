"""One-off asset generator (Pillow + imageio-ffmpeg).

Creates, in shop/static/shop/:
  - img/logo.svg, img/logo.png, img/favicon.svg
  - img/products/placeholder.svg, img/categories/placeholder.svg
  - img/ads/advert-poster.png
  - video/goodwill-advert.mp4   (ONE video advert for every social platform)
  - video/goodwill-advert.gif   (animated fallback / share copy)

Run once; generated assets are committed. No JavaScript involved.
Requires: pip install pillow imageio-ffmpeg
"""

import os
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "shop", "static", "shop")

# Strict 3-colour scheme: pale blue + green + black
BRAND = (30, 142, 62)        # green
BRAND_DARK = (0, 0, 0)       # black
ACCENT = (207, 224, 242)     # pale blue
DARK = (0, 0, 0)             # black
WHITE = (207, 224, 242)      # pale blue (text on black)

SITE = "Good Will Hardware"
TAGLINE = "quality hardware materials for you live better!!!, live longer"
ADDRESS = "Rwebikona, along Mbarara-Bushenyi Road"
CITY = "Mbarara City, Uganda"
PHONE1 = "0764176632"
PHONE2 = "0743646057"


def font(size, bold=False):
    candidates = []
    if bold:
        candidates += ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf",
                       "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    candidates += ["C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


# ---------------------------------------------------------------- logo
LOGO_SVG = f"""<svg xmlns="http://www.w3.org/2000/svg" width="320" height="120" viewBox="0 0 320 120" role="img" aria-label="{SITE} logo">
  <rect width="320" height="120" rx="14" fill="#000000"/>
  <!-- hammer -->
  <g transform="translate(18,30)">
    <rect x="28" y="6" width="10" height="52" rx="3" fill="#cfe0f2" transform="rotate(25 33 32)"/>
    <rect x="14" y="2" width="34" height="14" rx="3" fill="#1e8e3e" transform="rotate(25 33 32)"/>
    <circle cx="33" cy="58" r="4" fill="#cfe0f2"/>
  </g>
  <!-- safety stripe -->
  <rect x="14" y="96" width="292" height="6" fill="#1e8e3e"/>
  <text x="78" y="52" font-family="Arial,Helvetica,sans-serif" font-size="26" font-weight="800" fill="#cfe0f2">GOOD WILL</text>
  <text x="78" y="82" font-family="Arial,Helvetica,sans-serif" font-size="26" font-weight="800" fill="#1e8e3e">HARDWARE</text>
</svg>"""

FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="12" fill="#000000"/>
  <rect x="14" y="10" width="9" height="34" rx="2" fill="#cfe0f2" transform="rotate(25 18 27)"/>
  <rect x="8" y="8" width="22" height="9" rx="2" fill="#1e8e3e" transform="rotate(25 18 27)"/>
  <rect x="8" y="50" width="48" height="5" fill="#1e8e3e"/>
</svg>"""


def make_logo_png(path, width=640, height=240):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2, 2, width - 3, height - 3], radius=24, fill=(0, 0, 0, 255))
    # hammer
    d.polygon([(70, 40), (90, 24), (110, 44), (90, 60)], fill=BRAND)
    d.rounded_rectangle([78, 56, 96, 150], radius=4, fill=BRAND)
    # stripe
    d.rectangle([24, height - 18, width - 24, height - 10], fill=BRAND)
    d.text((150, 55), "GOOD WILL", font=font(44, bold=True), fill=WHITE)
    d.text((150, 110), "HARDWARE", font=font(44, bold=True), fill=ACCENT)
    img.save(path)


def placeholder_svg(kind, label):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400">
  <rect width="400" height="400" fill="#cfe0f2"/>
  <rect x="8" y="8" width="384" height="384" rx="12" fill="none" stroke="#1e8e3e" stroke-width="3" stroke-dasharray="10 8"/>
  <text x="200" y="195" text-anchor="middle" font-family="Arial" font-size="30" font-weight="800" fill="#000000">{label}</text>
  <text x="200" y="235" text-anchor="middle" font-family="Arial" font-size="18" fill="#000000">{kind} image</text>
  <text x="200" y="270" text-anchor="middle" font-family="Arial" font-size="16" fill="#1e8e3e">Good Will Hardware</text>
</svg>"""


# ---------------------------------------------------------------- video
def draw_frame(idx, total, size=(960, 540)):
    w, h = size
    img = Image.new("RGB", size, DARK)
    d = ImageDraw.Draw(img)
    # moving safety-stripe background accents
    stripe = int((idx / total) * (w + 200)) - 200
    for x in range(stripe, w + 200, 90):
        d.polygon([(x, h), (x + 45, h), (x + 200, 0), (x + 155, 0)], fill=(0, 0, 0))
    d.rectangle([0, 0, w, 8], fill=ACCENT)
    d.rectangle([0, h - 8, w, h], fill=ACCENT)

    phase = idx % (total // 5)  # 5 scenes
    scene_len = max(1, total // 5)
    scene = idx // scene_len

    def center_text(text, y, size_, color=WHITE, bold=True):
        f = font(size_, bold)
        tw = d.textlength(text, font=f)
        d.text(((w - tw) / 2, y), text, font=f, fill=color)

    if scene == 0:
        center_text("GOOD WILL HARDWARE", h // 2 - 70, 52)
        center_text(TAGLINE, h // 2 + 5, 26, ACCENT, bold=False)
        center_text("Mbarara, Uganda", h // 2 + 55, 22, ACCENT, bold=False)
    elif scene == 1:
        center_text("quality hardware materials for you live better!!!, live longer", h // 2 - 60, 30)
        center_text("Building materials - Tools - Plumbing", h // 2 + 5, 24, ACCENT, bold=False)
        center_text("Electrical - Paints & Finishes", h // 2 + 45, 24, ACCENT, bold=False)
    elif scene == 2:
        center_text("VISIT US", h // 2 - 75, 40)
        center_text(ADDRESS, h // 2 - 5, 24, WHITE, bold=False)
        center_text(CITY, h // 2 + 35, 24, WHITE, bold=False)
        center_text("Rwebikona - Mbarara-Bushenyi Road", h // 2 + 80, 20, ACCENT, bold=False)
    elif scene == 3:
        center_text("CALL OR WHATSAPP", h // 2 - 70, 40)
        center_text(PHONE1, h // 2 + 0, 48, ACCENT)
        center_text(PHONE2, h // 2 + 60, 48, ACCENT)
    else:
        center_text("FOLLOW GOOD WILL HARDWARE", h // 2 - 75, 34)
        center_text("WhatsApp - Telegram - Instagram", h // 2 + 5, 24, WHITE, bold=False)
        center_text("TikTok - YouTube - Facebook - X", h // 2 + 45, 24, WHITE, bold=False)
        center_text(PHONE1 + "  /  " + PHONE2, h // 2 + 95, 22, ACCENT, bold=False)
    return img


def make_video(mp4_path, gif_path, poster_path):
    try:
        import imageio_ffmpeg
    except ImportError:
        print("imageio-ffmpeg not installed; skipping MP4. pip install imageio-ffmpeg")
        imageio_ffmpeg = None

    fps = 12
    seconds = 15
    total = fps * seconds
    tmp = tempfile.mkdtemp(prefix="gw_frames_")
    frames = []
    try:
        for i in range(total):
            frame = draw_frame(i, total)
            frames.append(frame)
            frame.save(os.path.join(tmp, f"frame_{i:04d}.png"))
        # poster = scene 0 frame
        draw_frame(0, total).save(poster_path)

        # animated GIF (Pillow, no external tool)
        gif_frames = [f.resize((480, 270)) for f in frames[::2]]
        gif_frames[0].save(gif_path, save_all=True, append_images=gif_frames[1:],
                           duration=int(1000 / (fps / 2)), loop=0, optimize=False)

        if imageio_ffmpeg is not None:
            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
            cmd = [
                ffmpeg, "-y",
                "-framerate", str(fps),
                "-i", os.path.join(tmp, "frame_%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart",
                mp4_path,
            ]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("Wrote", mp4_path)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    img = os.path.join(STATIC, "img")
    os.makedirs(os.path.join(img, "ads"), exist_ok=True)
    os.makedirs(os.path.join(img, "products"), exist_ok=True)
    os.makedirs(os.path.join(img, "categories"), exist_ok=True)
    os.makedirs(os.path.join(STATIC, "video"), exist_ok=True)

    # logo + favicon
    with open(os.path.join(img, "logo.svg"), "w", encoding="utf-8") as f:
        f.write(LOGO_SVG)
    with open(os.path.join(img, "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(FAVICON_SVG)
    make_logo_png(os.path.join(img, "logo.png"))
    print("Wrote logo.svg / logo.png / favicon.svg")

    # placeholders
    with open(os.path.join(img, "products", "placeholder.svg"), "w", encoding="utf-8") as f:
        f.write(placeholder_svg("Product", "GOOD WILL"))
    with open(os.path.join(img, "categories", "placeholder.svg"), "w", encoding="utf-8") as f:
        f.write(placeholder_svg("Category", "HARDWARE"))
    print("Wrote placeholder images")

    # video advert
    make_video(
        os.path.join(STATIC, "video", "goodwill-advert.mp4"),
        os.path.join(STATIC, "video", "goodwill-advert.gif"),
        os.path.join(img, "ads", "advert-poster.png"),
    )
    print("Wrote video advert + GIF + poster")


if __name__ == "__main__":
    main()
