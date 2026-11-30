"""Server-side shopping cart stored in the Django session. No JavaScript."""

from decimal import Decimal

from .models import Product

CART_SESSION_KEY = "gw_cart"


def get_cart(request):
    return request.session.setdefault(CART_SESSION_KEY, {})


def save_cart(request, cart):
    request.session[CART_SESSION_KEY] = cart
    request.session.modified = True


def cart_add(request, product_id, quantity=1):
    cart = get_cart(request)
    key = str(product_id)
    cart[key] = cart.get(key, 0) + max(1, int(quantity))
    save_cart(request, cart)


def cart_set(request, product_id, quantity):
    cart = get_cart(request)
    key = str(product_id)
    if int(quantity) <= 0:
        cart.pop(key, None)
    else:
        cart[key] = int(quantity)
    save_cart(request, cart)


def cart_remove(request, product_id):
    cart = get_cart(request)
    cart.pop(str(product_id), None)
    save_cart(request, cart)


def cart_clear(request):
    request.session[CART_SESSION_KEY] = {}
    request.session.modified = True


def cart_items(request):
    """Return list of {product, quantity, line_total} and grand total."""
    cart = get_cart(request)
    items = []
    total = Decimal("0.00")
    count = 0
    for pid, qty in cart.items():
        try:
            product = Product.objects.get(pk=int(pid), is_active=True)
        except (Product.DoesNotExist, ValueError):
            continue
        qty = max(1, int(qty))
        line_total = product.price * qty
        total += line_total
        count += qty
        items.append({"product": product, "quantity": qty, "line_total": line_total})
    return items, total, count


def cart_count(request):
    try:
        return cart_items(request)[2]
    except Exception:
        return 0
