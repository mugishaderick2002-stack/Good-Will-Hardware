"""Create a 'Power Tools' category with ALL named images + named products.

    python manage.py seed_power_tools

Every image is named and placed under shop/static/shop/img/products/power-tools/
and referenced under the 'Power Tools' category. Replace any generated image
with a real photo keeping the same filename; no code change needed.
"""

from decimal import Decimal

from django.core.management.base import BaseCommand

from shop.models import Category, Product

POWER_TOOLS_SLUG = "power-tools"
IMAGE_DIR = "shop/img/products/power-tools"  # under shop/static/

# (slug, display name, description, price UGX, old_price or None)
POWER_TOOLS = [
    ("cordless-drill", "Cordless Drill", "Cordless electric drill with rechargeable battery, for drilling and driving screws.", "120000", "150000"),
    ("impact-driver", "Impact Driver", "High-torque cordless impact driver for fastening screws and lag bolts.", "130000", None),
    ("hammer-drill", "Hammer Drill", "Combination drill + hammer for masonry, concrete and wood.", "110000", None),
    ("rotary-hammer", "Rotary Hammer", "Heavy-duty rotary hammer drill for drilling into concrete and stone.", "180000", "210000"),
    ("demolition-hammer", "Demolition Hammer", "Breaker / demolition hammer for chipping and breaking concrete.", "190000", None),
    ("angle-grinder", "Angle Grinder", "Angle grinder for cutting, grinding and polishing metal and stone.", "75000", None),
    ("circular-saw", "Circular Saw", "Cordless / corded circular saw for straight cuts in wood and sheet materials.", "95000", None),
    ("jigsaw", "Jigsaw", "Jigsaw for curved and straight cuts in wood, metal and tile.", "65000", None),
    ("reciprocating-saw", "Reciprocating Saw", "Sabre saw for demolition and pruning; cuts wood, metal, PVC.", "85000", None),
    ("chainsaw", "Chainsaw", "Electric / petrol chainsaw for cutting timber and logs.", "140000", None),
    ("belt-sander", "Belt Sander", "Belt sander for fast material removal and smoothing.", "90000", None),
    ("orbital-sander", "Orbital Sander", "Orbital sander for smooth finishing on wood and surfaces.", "70000", None),
    ("random-orbital-sander", "Random Orbital Sander", "Random-orbital sander for swirl-free smoothing.", "85000", None),
    ("vibration-sander", "Vibration Sander", "Vibration sander for fine sanding and detail work.", "60000", None),
    ("power-sander", "Power Sander", "Power sander for efficient sanding.", "75000", None),
    ("bench-grinder", "Bench Grinder", "Bench grinder for sharpening and shaping tools.", "55000", None),
    ("angle-drill", "Angle Drill", "Right-angle drill for tight spaces.", "100000", None),
    ("wall-chaser", "Wall Chaser", "Electric wall chaser for cutting grooves for cables and pipes.", "150000", None),
    ("core-drill", "Core Drill", "Core drill for clean circular holes in concrete and tile.", "160000", None),
    ("router", "Router", "Router for shaping, edging and joinery.", "110000", None),
    ("planer", "Planer", "Power planer for smoothing and thicknessing timber.", "120000", None),
    ("multi-tool", "Multi-Tool (Oscillating)", "Oscillating multi-tool for sanding, cutting, scraping and grout removal.", "115000", None),
    ("rotary-tool", "Rotary Tool", "Versatile rotary tool (Dremel-style) with accessories.", "60000", None),
    ("electric-screwdriver", "Electric Screwdriver", "Cordless electric screwdriver for fast driving.", "55000", None),
    ("nail-gun", "Nail Gun", "Nail gun / nailer for fast fastening.", "130000", None),
    ("heat-gun", "Heat Gun", "Heat gun for stripping paint, shrink-wrapping and thawing.", "45000", None),
    ("cut-off-saw", "Cut-Off Saw", "Cut-off saw for clean cuts in metal, tile and concrete.", "95000", None),
    ("concrete-saw", "Concrete Saw", "Concrete saw for cutting slabs, paving and concrete.", "170000", None),
    ("cordless-impact-wrench", "Cordless Impact Wrench", "Cordless impact wrench for loosening and tightening nuts and bolts.", "140000", None),
    ("power-drill", "Power Drill", "General-purpose power drill.", "90000", None),
]


class Command(BaseCommand):
    help = "Create 'Power Tools' category with all named images + named products."

    def handle(self, *args, **options):
        category, _ = Category.objects.get_or_create(
            slug=POWER_TOOLS_SLUG,
            defaults={"name": "Power Tools", "order": 0, "is_active": True,
                      "description": "All power tools - every image named. Cordless & corded drills, grinders, saws, sanders and more."},
        )
        category.name = "Power Tools"
        category.is_active = True
        category.description = "All power tools - every image named. Cordless & corded drills, grinders, saws, sanders and more."
        category.save()

        created = 0
        for slug, name, description, price, old_price in POWER_TOOLS:
            product, was_created = Product.objects.get_or_create(
                slug=slug, defaults={"name": name, "category": category},
            )
            product.name = name
            product.category = category
            product.description = description
            product.price = Decimal(price)
            product.old_price = Decimal(old_price) if old_price else None
            product.stock = 25
            product.is_active = True
            # named image, placed under Power Tools
            product.image_url = "/static/%s/%s.png" % (IMAGE_DIR, slug)
            product.save()
            created += int(was_created)

        self.stdout.write(self.style.SUCCESS(
            "Power Tools ready: %d named images/products (all under 'Power Tools')." % len(POWER_TOOLS)
        ))
        self.stdout.write("Images at shop/static/shop/img/products/power-tools/<name>.png; replace with real photos keeping filenames.")
