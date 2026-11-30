"""Site-wide template context."""

from .cart import cart_count
from .models import (
    Banner,
    ADMIN_EMAIL,
    PHONE_PRIMARY,
    PHONE_PRIMARY_INTL,
    PHONE_SECONDARY,
    PHONE_SECONDARY_INTL,
    SITE_ADDRESS,
    SITE_CITY,
    SITE_COUNTRY,
    SITE_NAME,
    SITE_TAGLINE,
    SOCIAL_PLATFORMS,
    WHATSAPP_PRIMARY,
    WHATSAPP_SECONDARY,
    Category,
)


def site(request):
    try:
        categories = list(Category.objects.filter(is_active=True))
    except Exception:
        categories = []
    try:
        count = cart_count(request)
    except Exception:
        count = 0
    try:
        top_ads = list(Banner.objects.filter(active=True, slot="top"))
    except Exception:
        top_ads = []
    return {
        "site_name": SITE_NAME,
        "site_tagline": SITE_TAGLINE,
        "site_address": SITE_ADDRESS,
        "site_city": SITE_CITY,
        "site_country": SITE_COUNTRY,
        "phone_primary": PHONE_PRIMARY,
        "phone_secondary": PHONE_SECONDARY,
        "phone_primary_intl": PHONE_PRIMARY_INTL,
        "phone_secondary_intl": PHONE_SECONDARY_INTL,
        "whatsapp_primary": WHATSAPP_PRIMARY,
        "whatsapp_secondary": WHATSAPP_SECONDARY,
        "admin_email": ADMIN_EMAIL,
        "social_platforms": SOCIAL_PLATFORMS,
        "categories": categories,
        "cart_count": count,
        "top_ads": top_ads,
    }
