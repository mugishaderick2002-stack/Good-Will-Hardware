"""Import real images from an attached folder and categorise them.

    python manage.py import_tgif "C:\\Users\\MUGISHA DERICK\\Desktop\\tgif"

Creates exactly five categories:
    Roofings, Construction, Plumbing, Handtools, Safety tools

Every real image (PNG/JPEG/WebP/GIF, top level of the folder only; junk like
.html, saved .css/.js, `_files`, `le`, duplicate subfolders and video are
skipped) is COPIED into shop/static/shop/img/products/<category>/<name>.<ext>,
given a clear NAME, and added as a named product under a category.

Classification uses image filename keywords (this environment cannot visually
inspect image pixels). Clearly-named items are matched; anything unclear is
placed under Construction and FLAGGED for re-categorising in /admin/. No image
is guessed as 'Safety tools' unless its name says so.
"""

import os
import re
import shutil

from django.core.management.base import BaseCommand

from shop.models import Category, Product

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}
OUT_ROOT = None  # set in handle

CATEGORIES = [
    ("roofings", "Roofings", "Roofing sheets, roofing nails & roofing supplies.", 0),
    ("construction", "Construction", "Cement, rebar, steel, wheelbarrows, hoes, spades, paints, jerrycans & building materials.", 1),
    ("plumbing", "Plumbing", "Pipes, taps, valves, PTFE tape, water tanks & plumbing supplies.", 2),
    ("handtools", "Handtools", "Hammers, wrenches, spanners, nuts, bolts, hoes, spades & hand tools.", 3),
    ("safety-tools", "Safety tools", "Safety gear & safety tools.", 4),
]

# keyword -> category slug (checked in order; first match wins)
KEYWORDS = [
    # roofings
    (r"iron\s*sheet|iron sheets|roofing|roof sheet|corrugated|roof", "roofings"),
    (r"roofing nail", "roofings"),
    # plumbing
    (r"water tap|tap catalog|water valve|\btap\b|\bvalve\b", "plumbing"),
    (r"pvc|pipe|pipes", "plumbing"),
    (r"ptfe|plumber|plumbing", "plumbing"),
    (r"water tank|jerrycan|jerry can", "plumbing"),
    # handtools
    (r"wrench|spanner|chrome", "handtools"),
    (r"hammer|claw hammer", "handtools"),
    (r"\bnut\b|nuts and bolts|\bbolt\b|\bbolts\b", "handtools"),
    (r"hand tool|handtools", "handtools"),
    # construction
    (r"cement", "construction"),
    (r"rebar|steel rebar|steel bar", "construction"),
    (r"wheelbarrow", "construction"),
    (r"hoe|digging|spade|shovel", "construction"),  # also handtools; construction preferred for site work
    (r"paint|varnish|vanish|thinner|thickener|roller|brush", "construction"),
    (r"nail types|nails", "construction"),
    # safety
    (r"safety|hard hat|helmet|glove|goggles|ppe|vest", "safety-tools"),
]

STOPWORDS = {"a", "an", "and", "the", "on", "of", "at", "in", "for", "with", "types", "type", "collection", "catalog", "display", "showcase", "guide", "product", "image", "photo"}


def classify(filename):
    name = filename.lower()
    for pattern, slug in KEYWORDS:
        if re.search(pattern, name):
            return slug
    return None


def nice_name(filename):
    stem = os.path.splitext(filename)[0]
    stem = re.sub(r"\(\d+\)", "", stem)          # remove (1)
    stem = stem.replace("_", " ").replace("-", " ")
    stem = re.sub(r"\s+", " ", stem).strip()
    # title-case but keep small words readable
    return stem.strip().title()


def slugify_name(text):
    text = re.sub(r"\(\d+\)", "", text)
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text or "image"


class Command(BaseCommand):
    help = "Import real images from a folder; create 5 categories; name + categorise."

    def add_arguments(self, parser):
        parser.add_argument("source", nargs="?", default=r"C:\Users\MUGISHA DERICK\Desktop\tgif")

    def handle(self, *args, **options):
        global OUT_ROOT
        source = options["source"]
        project = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        OUT_ROOT = os.path.join(project, "shop", "static", "shop", "img", "products")
        os.makedirs(OUT_ROOT, exist_ok=True)

        if not os.path.isdir(source):
            self.stderr.write(self.style.ERROR("Source folder not found: " + source))
            return

        # create exactly the five categories
        cats = {}
        for slug, name, desc, order in CATEGORIES:
            cat, _ = Category.objects.get_or_create(slug=slug, defaults={"name": name})
            cat.name = name
            cat.description = desc
            cat.order = order
            cat.is_active = True
            cat.save()
            cats[slug] = cat
            os.makedirs(os.path.join(OUT_ROOT, slug), exist_ok=True)

        # gather real top-level images only
        files = []
        for entry in sorted(os.listdir(source)):
            full = os.path.join(source, entry)
            if not os.path.isfile(full):
                continue  # skip le/, Roofing nails image_files/, etc.
            ext = os.path.splitext(entry)[1].lower()
            if ext not in IMAGE_EXTS:
                continue  # skip .html .css .js .mp4 ...
            files.append((entry, full))

        # prefer non-"(1)" originals first but keep both as named items
        files.sort(key=lambda t: (t[0].lower()))

        counts = {slug: 0 for slug, *_ in CATEGORIES}
        unclassified = []

        for entry, full in files:
            base_name = nice_name(entry)
            ext = os.path.splitext(entry)[1].lower()
            cls = classify(entry)
            flagged = cls is None
            category_slug = cls or "construction"  # safe default, flagged
            category = cats[category_slug]

            # de-duplicate name in output + slug
            img_slug = slugify_name(os.path.splitext(entry)[0])
            # keep "(1)" distinct
            if re.search(r"\(1\)", entry):
                img_slug = img_slug + "-1"

            dest_dir = os.path.join(OUT_ROOT, category_slug)
            dest = os.path.join(dest_dir, img_slug + ext)
            # avoid overwrite collisions
            n = 2
            while os.path.exists(dest):
                dest = os.path.join(dest_dir, f"{img_slug}-{n}{ext}")
                n += 1
            shutil.copy2(full, dest)

            rel_url = "/static/shop/img/products/%s/%s" % (category_slug, os.path.basename(dest))

            product_name = base_name
            # distinct name if "(1)" duplicate
            if re.search(r"\(1\)", entry):
                product_name = base_name + " (2)"

            product_slug = slugify_name(os.path.splitext(entry)[0])
            if re.search(r"\(1\)", entry):
                product_slug = product_slug + "-1"

            product, _ = Product.objects.get_or_create(slug=product_slug, defaults={"name": product_name, "category": category})
            product.name = product_name
            product.category = category
            product.description = product_name + " - " + category.name + ", Good Will Hardware, Mbarara."
            product.image_url = rel_url
            product.is_active = True
            if not product.price or product.price == 0:
                from decimal import Decimal
                product.price = Decimal("25000")
            if not product.stock:
                product.stock = 10
            product.save()

            counts[category_slug] += 1
            if flagged:
                unclassified.append((entry, rel_url))

        # Keep exactly these five categories active; deactivate anything else
        # (e.g. earlier provisional / Power Tools entries) - reversible in /admin/.
        keep_slugs = [slug for slug, *_ in CATEGORIES]
        Category.objects.exclude(slug__in=keep_slugs).update(is_active=False)
        Product.objects.exclude(category__slug__in=keep_slugs).update(is_active=False)

        self.stdout.write(self.style.SUCCESS("Imported %d named images." % len(files)))
        for slug, name, desc, order in CATEGORIES:
            self.stdout.write("  %s: %d" % (name, counts[slug]))
        self.stdout.write("Copied under shop/static/shop/img/products/<category>/<name>.<ext>")
        if unclassified:
            self.stdout.write(self.style.WARNING(
                "\n%d image(s) could not be auto-categorised from filename (placed under Construction, FLAGGED - re-categorise in /admin/):" % len(unclassified)))
            for entry, url in unclassified:
                self.stdout.write("  - %s" % entry)
        self.stdout.write(self.style.WARNING(
            "\nNote: this environment cannot visually inspect images; categorisation used filename keywords. "
            "Review in /admin/ (Products -> edit -> Category). 'Safety tools' has no clearly-named safety image; add safety images there."))
