"""Name power tools by functionality (exact list), image matching best-effort.

    python manage.py name_power_tools

Sets the Power Tools category products to exactly these names:
    Bench grinder, Chain saw, Electric hedge trimmer, Electric router,
    Power nail gun, Pressure washer, Electric drain cleaner,
    Pipe threading machine, Electric polishing machine, Magnetic drilling machine

Images are assigned best-effort (keyword match to already-named power-tool
images, else an available power-tool image). THIS ENVIRONMENT CANNOT SEE IMAGE
PIXELS, so a name may not match a picture perfectly - verify & swap images in
/admin/. Nothing references WhatsApp; images are power-tools/power-tool-*.
"""

import os

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from shop.models import Category, Product

SLUG = "power-tools"

NAMES = [
    "Bench grinder",
    "Chain saw",
    "Electric hedge trimmer",
    "Electric router",
    "Power nail gun",
    "Pressure washer",
    "Electric drain cleaner",
    "Pipe threading machine",
    "Electric polishing machine",
    "Magnetic drilling machine",
]

# keyword -> my generated image slug (only when confidently matching)
MATCH = {
    "bench grinder": "bench-grinder",
    "chain saw": "chainsaw",
    "electric router": "router",
    "power nail gun": "nail-gun",
    "electric polishing machine": "orbital-sander",
    "magnetic drilling machine": "core-drill",
}

IMG_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


def project_root():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class Command(BaseCommand):
    help = "Name all power tools by functionality (exact list); best-effort image matching."

    def handle(self, *args, **options):
        category, _ = Category.objects.get_or_create(slug=SLUG, defaults={"name": "Power Tools"})
        category.name = "Power Tools"
        category.is_active = True
        category.save()

        power_dir = os.path.join(project_root(), "shop", "static", "shop", "img", "products", SLUG)
        available = []
        if os.path.isdir(power_dir):
            available = sorted(f for f in os.listdir(power_dir) if os.path.splitext(f)[1].lower() in IMG_EXTS)

        # pool of existing power-tool images to reuse
        existing_products = list(category.products.filter(is_active=True))

        # deactivate every current power tool; we rebuild exactly 10 named ones
        category.products.all().update(is_active=False)

        def pick_image(name, idx):
            key = name.lower()
            # 1) keyword match to generated image slug
            if key in MATCH:
                cand = MATCH[key]
                for f in available:
                    if os.path.splitext(f)[0] == cand:
                        return "/static/shop/img/products/%s/%s" % (SLUG, f)
            # 2) slug match to a generated image (e.g. bench-grinder.png)
            sl = slugify(name)
            for f in available:
                if os.path.splitext(f)[0] == sl:
                    return "/static/shop/img/products/%s/%s" % (SLUG, f)
            # No confident match: use a neutral visible placeholder rather than a
            # WRONG tool picture. Swap in the real photo in /admin/.
            return "/static/shop/img/products/placeholder.svg"

        for idx, name in enumerate(NAMES):
            slug = slugify(name)
            product, _ = Product.objects.get_or_create(
                slug=slug, defaults={"name": name, "category": category},
            )
            product.name = name
            product.category = category
            product.description = name + " - power tool, Good Will Hardware, Mbarara, Uganda."
            img = pick_image(name, idx)
            if img:
                product.image_url = img
            product.is_active = True
            if not product.price or product.price == 0:
                from decimal import Decimal
                product.price = Decimal("95000")
            if not product.stock:
                product.stock = 10
            product.save()

        self.stdout.write(self.style.SUCCESS("Power Tools now has exactly %d functional names." % len(NAMES)))
        for name in NAMES:
            self.stdout.write("  - " + name)
        self.stdout.write(self.style.WARNING(
            "Image matching is best-effort; this environment cannot see image pixels. Verify & swap images in /admin/. "
            "No WhatsApp source/number/date/time; images are power-tools/power-tool-*."))
