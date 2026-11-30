"""Seed the database with the admin, provisional catalog, promos and banners.

    python manage.py seed

Admin:  hillarytaremwa7@gmail.com / Admin123  (staff + superuser)

NOTE: the five PROVISIONAL categories below are placeholders so the shop
works out of the box. Replace them with your own five categories and product
images (via admin at /admin/ or by editing here). The user provides the five
categories and their product images.
"""

from decimal import Decimal

from django.core.management.base import BaseCommand

from shop.models import (
    ADMIN_EMAIL,
    Banner,
    Category,
    Product,
    PromoCode,
    User,
)

ADMIN_PASSWORD = "Admin123"

# 5 provisional hardware categories (placeholders until real ones are given).
CATEGORIES = [
    ("Building Materials", "Cement, steel, timber, blocks, roofing & more for construction.", "building-materials"),
    ("Tools & Hardware", "Hammers, spanners, drills, saws, fasteners & hand tools.", "tools-hardware"),
    ("Plumbing", "Pipes, taps, fittings, pumps & bathroom supplies.", "plumbing"),
    ("Electrical", "Cables, switches, sockets, bulbs & wiring accessories.", "electrical"),
    ("Paints & Finishes", "Paints, primers, sealants, adhesives & finishing supplies.", "paints-finishes"),
]

# (category_slug, name, description, price, old_price, stock, featured)
PRODUCTS = [
    ("building-materials", "Portland Cement 50kg", "High-strength Portland cement bag for concrete, mortar & plastering.", "32000", None, 100, True),
    ("building-materials", "Steel Reinforcement Bar 12mm", "High-yield TMT steel rod for reinforced concrete structures.", "8500", "9500", 200, False),
    ("building-materials", "Roofing Sheet (Corrugated)", "Durable galvanised corrugated iron roofing sheet.", "18000", None, 50, False),
    ("tools-hardware", "Hammer 500g", "Claw hammer with fibreglass handle for carpentry & general use.", "25000", None, 80, True),
    ("tools-hardware", "Adjustable Wrench 8\"", "Chrome vanadium adjustable spanner.", "18000", None, 60, False),
    ("tools-hardware", "Electric Drill", "Cordless electric drill with rechargeable battery.", "120000", "150000", 25, True),
    ("plumbing", "PVC Pipe 1 inch (3m)", "UV-stabilised PVC pipe for water supply.", "6000", None, 150, False),
    ("plumbing", "Kitchen Tap", "Chrome-plated single-lever kitchen tap.", "30000", None, 40, True),
    ("electrical", "Electrical Cable 2.5mm (per metre)", "Twin-core PVC insulated copper cable.", "2500", None, 500, False),
    ("electrical", "Wall Switch", "Single-pole rocker wall switch.", "3500", None, 300, False),
    ("electrical", "LED Bulb 12W", "Energy-saving LED bulb, warm white.", "6000", "8000", 200, True),
    ("paints-finishes", "Emulsion Paint 5L", "Washable interior emulsion paint.", "55000", None, 60, True),
    ("paints-finishes", "Sandpaper Assorted Pack", "Assorted grits sandpaper pack.", "5000", None, 100, False),
]


class Command(BaseCommand):
    help = "Seed admin user, provisional catalog (5 categories), promos & banners."

    def handle(self, *args, **options):
        # Admin (hillarytaremwa7@gmail.com / Admin123)
        admin, created = User.objects.get_or_create(
            email=ADMIN_EMAIL.lower(),
            defaults={"full_name": "Hillary Taremwa", "is_staff": True, "is_superuser": True, "is_customer": False},
        )
        admin.is_staff = True
        admin.is_superuser = True
        admin.is_active = True
        admin.is_customer = False
        if not admin.full_name:
            admin.full_name = "Hillary Taremwa"
        admin.set_password(ADMIN_PASSWORD)
        admin.save()
        self.stdout.write(self.style.SUCCESS(f"Admin {'created' if created else 'updated'}: {ADMIN_EMAIL} / {ADMIN_PASSWORD}"))

        # Categories
        for order, (name, description, slug) in enumerate(CATEGORIES):
            cat, _ = Category.objects.get_or_create(slug=slug, defaults={"name": name, "description": description, "order": order})
            cat.name = name
            cat.description = description
            cat.order = order
            cat.is_active = True
            if not cat.image:
                cat.image_url = ""  # static placeholder used in template
            cat.save()

        # Products
        for cat_slug, name, description, price, old_price, stock, featured in PRODUCTS:
            cat = Category.objects.filter(slug=cat_slug).first()
            if not cat:
                continue
            product, _ = Product.objects.get_or_create(
                name=name, category=cat, defaults={"description": description},
            )
            product.description = description
            product.price = Decimal(price)
            product.old_price = Decimal(old_price) if old_price else None
            product.stock = stock
            product.is_featured = featured
            product.is_active = True
            product.save()

        # Promo codes (marketing)
        for code, pct, desc in [
            ("WELCOME10", 10, "10% off your first order"),
            ("HARDWARE5", 5, "5% off all hardware"),
            ("MBARARA15", 15, "15% off for Mbarara customers"),
            ("GOODWILL20", 20, "20% off featured items"),
        ]:
            PromoCode.objects.get_or_create(code=code, defaults={"discount_percent": pct, "description": desc, "active": True})

        # Advertising banners
        banners = [
            ("top", "🎉 Welcome to Good Will Hardware!", "Quality hardware in Mbarara. Call 0764176632.", 0),
            ("hero", "Free delivery in Mbarara on orders above UGX 100,000!", "Rwebikona, Mbarara-Bushenyi Road.", 0),
            ("mid", "Promo: WELCOME10 - 10% off your first order!", "Apply at checkout. Good Will Hardware.", 0),
        ]
        for slot, title, subtitle, order in banners:
            Banner.objects.get_or_create(title=title, slot=slot, defaults={"subtitle": subtitle, "order": order, "active": True})

        self.stdout.write(self.style.SUCCESS("Seeded provisional 5 categories, sample products, promos & banners."))
        self.stdout.write("Replace provisional categories/products with your five categories + images at /admin/.")
