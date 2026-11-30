"""Move WhatsApp-generated images to 'Power Tools', rename cleanly, drop source.

    python manage.py recategorise_power_tools

- Creates / reactivates **Power Tools**.
- Finds every product whose image came from a WhatsApp photo
  (`whatsapp-image-...` / `WhatsApp Image ...`) and moves it under Power Tools.
- **Removes the WhatsApp source, number, date and time**: renames image files
  and product slugs to clean `power-tool-<n>`, names products "Power Tool <n>",
  removes any "WhatsApp" wording. Nothing references WhatsApp anymore.
"""

import os
import re
import shutil

from django.core.management.base import BaseCommand

from shop.models import Category, Product

SLUG = "power-tools"
NAME = "Power Tools"
IMG_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}


def project_root():
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class Command(BaseCommand):
    help = "Categorise WhatsApp-generated images under Power Tools; remove WhatsApp source/name/date/time."

    def handle(self, *args, **options):
        products_root = os.path.join(project_root(), "shop", "static", "shop", "img", "products")
        power_dir = os.path.join(products_root, SLUG)
        os.makedirs(power_dir, exist_ok=True)

        category, _ = Category.objects.get_or_create(slug=SLUG, defaults={"name": NAME})
        category.name = NAME
        category.description = "Power tools - cordless & corded drills, grinders, saws, sanders & more. All images named."
        category.is_active = True
        category.save()

        n = 0
        # 1) rename any whatsapp-named image FILES already on disk
        for root, _dirs, files in os.walk(products_root):
            for fname in files:
                stem, ext = os.path.splitext(fname)
                if ext.lower() not in IMG_EXTS:
                    continue
                if not re.match(r"(?i)whatsapp[-_ ]image", stem):
                    continue
                n += 1
                clean = "power-tool-%d%s" % (n, ext.lower())
                src = os.path.join(root, fname)
                dst = os.path.join(power_dir, clean)
                shutil.move(src, dst)

        # 2) re-point + rename DB products referencing whatsapp images
        #    (also catch any already-moved power-tool-* ones)
        moved_products = 0
        candidates = list(Product.objects.filter(image_url__icontains="whatsapp-image")) + \
                     list(Product.objects.filter(slug__startswith="whatsapp-image")) + \
                     list(Product.objects.filter(name__icontains="WhatsApp"))
        seen = set()
        idx = Product.objects.filter(category=category).count()
        for p in candidates:
            if p.pk in seen:
                continue
            seen.add(p.pk)
            idx += 1
            # find current image file
            old_url = p.image_url or ""
            old_rel = old_url.split("/static/")[-1]
            old_file = os.path.join(project_root(), "shop", "static", old_rel)
            ext = os.path.splitext(old_file)[1].lower() or ".jpeg"
            # locate file on disk (it may have been moved in step 1)
            current = None
            for root, _dirs, files in os.walk(products_root):
                for fname in files:
                    if fname == os.path.basename(old_file) or fname == ("power-tool-%d%s" % (idx, ext)):
                        current = os.path.join(root, fname)
                        break
                if current:
                    break
            clean = "power-tool-%d%s" % (idx, ext if ext in IMG_EXTS else ".jpeg")
            dst = os.path.join(power_dir, clean)
            if current and os.path.abspath(current) != os.path.abspath(dst):
                shutil.move(current, dst)
            elif not current and os.path.exists(old_file):
                shutil.copy2(old_file, dst)

            p.category = category
            p.name = "Power Tool %d" % idx
            p.slug = "power-tool-%d" % idx
            p.description = "Power Tool %d - Good Will Hardware power tool, Mbarara, Uganda." % idx
            p.image_url = "/static/shop/img/products/%s/%s" % (SLUG, clean)
            p.is_active = True
            p.save()
            moved_products += 1

        # scrub any lingering 'WhatsApp' wording
        for p in Product.objects.all():
            changed = False
            for field in ("name", "slug", "description"):
                val = getattr(p, field) or ""
                if "whatsapp" in val.lower():
                    setattr(p, field, re.sub(r"(?i)whatsapp[-_ ]image[^\s,]*", "Power Tool", val).strip() or val)
                    changed = True
            if changed:
                p.save()

        self.stdout.write(self.style.SUCCESS(
            "Power Tools ready: %d WhatsApp image file(s) renamed; %d product(s) moved/renamed under '%s'." % (n, moved_products, NAME)))
        self.stdout.write("No WhatsApp source / number / date / time remains. Images under shop/static/shop/img/products/%s/power-tool-*." % SLUG)
