"""Template tags. No JavaScript."""

from django import template
from django.templatetags.static import static

register = template.Library()


@register.simple_tag
def img_src(url):
    """Return a correct image URL.

    - http(s)/data/protocol-relative URLs -> unchanged
    - raw `/static/...` -> piped through Django static (WhiteNoise + hashed names)
    - other absolute paths (e.g. /media/...) -> unchanged
    - bare `shop/img/...` -> static()
    """
    if not url:
        return ""
    if url.startswith(("http://", "https://", "//", "data:")):
        return url
    if url.startswith("/static/"):
        return static(url[len("/static/"):])
    if url.startswith("/"):
        return url
    return static(url)
