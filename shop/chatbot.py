"""Server-side chat bot for Good Will Hardware.

No JavaScript: a plain HTML form posts a message and the page reloads with
the bot's reply. Replies are generated in Python AND in relation to what is
actually available in the system - it queries the online database for real
categories, products, prices, stock, locations and (for logged-in customers)
order status.
"""

SITE_NAME = "Good Will Hardware"
PHONE1 = "0764176632"
PHONE2 = "0743646057"
ADDRESS = "Rwebikona, along Mbarara-Bushenyi Road, Mbarara City, Uganda"

# Words that carry no product meaning.
STOPWORDS = {
    "a", "an", "and", "the", "is", "are", "do", "does", "you", "your", "have",
    "has", "i", "me", "my", "we", "us", "to", "of", "in", "on", "for", "what",
    "whats", "which", "how", "much", "many", "can", "could", "would", "please",
    "price", "cost", "sell", "selling", "available", "availability", "stock",
    "get", "buy", "want", "need", "show", "list", "see", "give", "tell", "about",
    "kind", "kinds", "type", "types", "product", "products", "item", "items",
    "hardware", "shop", "store", "any", "some", "there", "here", "good", "will",
}

# --------------------------------------------------------------------------
# Business FAQ (checked first). Ordered; first match wins.
# --------------------------------------------------------------------------
RULES = [
    (("hi", "hello", "hey", "good morning", "good afternoon", "good evening", "greetings"),
     f"Hello! Welcome to {SITE_NAME}. We sell quality hardware in Mbarara. Ask me what's available, prices, categories, ordering, payment or delivery!"),
    (("location", "address", "where", "find you", "located", "directions"),
     f"We are located in {ADDRESS}. Come visit {SITE_NAME}!"),
    (("phone", "call", "contact number", "number", "whatsapp", "telegram"),
     f"You can call or WhatsApp us on {PHONE1} or {PHONE2}. We also reply on WhatsApp, Telegram, Instagram, TikTok, YouTube, Facebook & X."),
    (("hours", "open", "closing", "opening time"),
     "We are open Monday to Saturday 8:00 AM - 6:00 PM, Sunday 9:00 AM - 1:00 PM."),
    (("pay", "payment", "momo", "mtn", "airtel", "money", "bank", "pay on delivery"),
     f"We accept pay on delivery, mobile money (MTN MoMo / Airtel Money to {PHONE1} or {PHONE2}), and bank transfer."),
    (("deliver", "delivery", "shipping", "transport"),
     f"We deliver in Mbarara and across Uganda; fees are confirmed by phone. Call {PHONE1} or {PHONE2}."),
    (("order", "checkout", "cart", "purchase", "buying"),
     "Create an account first (full name, phone, existing email, numeric 5-8 digit password), add items to cart, checkout. Pay on delivery, mobile money or bank transfer. Ask 'order status' to track."),
    (("return", "refund", "exchange", "warranty", "guarantee"),
     "Faulty items can be returned/exchanged with your receipt. Ask staff about tool warranties."),
    (("account", "register", "sign up", "signup", "password", "login"),
     "Customers create an account first: full name, phone, existing email, numeric password 5-8 digits. Log in at /accounts/login/. Admin at /admin/."),
    (("social", "instagram", "tiktok", "youtube", "facebook", "twitter", "follow"),
     f"Follow {SITE_NAME} on WhatsApp, Telegram, Instagram, TikTok, YouTube, Facebook & X! Phones {PHONE1}/{PHONE2}. See /social/."),
    (("advert", "marketing", "promotion", "discount", "sale", "offer"),
     "See Promotions, subscribe to our newsletter, use promo codes, or 'Advertise with us'. All marketing & advertising!"),
    (("thank", "thanks", "bye", "goodbye"),
     f"You're welcome! Thank you for choosing {SITE_NAME}. Call {PHONE1} or {PHONE2} anytime."),
]

DEFAULT_REPLY = (
    f"Thanks for your message! At {SITE_NAME} I can tell you what's available, prices, categories, stock, ordering, "
    f"payment, delivery, location, hours, social media - in relation to our actual products. Try 'what do you have', "
    f"'price of cement', 'plumbing', 'order status' - or call {PHONE1} / {PHONE2}."
)

CATEGORY_WORDS = ("category", "categories", "roofing", "roofings", "construction", "plumbing", "handtool", "handtools", "hand tools", "safety", "safety tools", "safety-tools")


def _extract_query(message):
    words = [w for w in "".join(ch if ch.isalnum() else " " for ch in message.lower()).split() if w]
    meaningful = [w for w in words if w not in STOPWORDS and len(w) > 1]
    return " ".join(meaningful)


def _product_line(p):
    try:
        url = p.get_absolute_url()
    except Exception:
        url = ""
    stock = f"in stock ({p.stock})" if p.in_stock else "out of stock"
    cat = p.category.name if p.category_id else ""
    return f"{p.name} - UGX {p.price}" + (f" [{cat}]" if cat else "") + f", {stock}" + (f" -> {url}" if url else "")


def bot_reply(text, user=None):
    """Return a chat-bot reply, in relation to what's available in the system."""
    message = (text or "").strip().lower()
    if not message:
        return DEFAULT_REPLY

    # import here to avoid app-loading issues
    try:
        from .models import Category, Order, Product
    except Exception:
        return DEFAULT_REPLY

    # ---- order status for logged-in customers (system data) ----
    if user is not None and getattr(user, "is_authenticated", False):
        if any(k in message for k in ("order status", "my order", "my orders", "track my order", "where is my order")):
            try:
                orders = Order.objects.filter(user=user)[:5]
                if orders:
                    lines = [f"Order #{o.pk}: {o.get_status_display()}, total UGX {o.total}, placed {o.created_at:%b %d %Y}" for o in orders]
                    return "Here are your latest orders in our system:\n" + "\n".join(lines) + f"\nCall {PHONE1} for help."
                return "You have no orders in our system yet. Shop and checkout first!"
            except Exception:
                pass

    # ---- business FAQ first ----
    for keywords, reply in RULES:
        for keyword in keywords:
            if keyword in message:
                return reply

    # ---- CATEGORIES (system data) ----
    if "categor" in message and any(w in message for w in ("what", "list", "show", "have", "kinds", "types", "sections", "all", "which")):
        try:
            cats = list(Category.objects.filter(is_active=True).order_by("order", "name"))
            if cats:
                lines = [f"- {c.name} ({c.products.filter(is_active=True).count()} products) -> /category/{c.slug}/" for c in cats]
                return f"Our product categories in {SITE_NAME}:\n" + "\n".join(lines)
        except Exception:
            pass

    # ---- "what's available / list products" (system data) ----
    if any(k in message for k in ("what do you have", "what's available", "what is available", "available",
                                  "in stock", "what products", "list products", "show products", "your products",
                                  "what you sell", "what do you sell", "what's in stock", "everything")):
        try:
            cats = list(Category.objects.filter(is_active=True).order_by("order", "name"))
            in_stock = Product.objects.filter(is_active=True, stock__gt=0).count()
            total = Product.objects.filter(is_active=True).count()
            sample = list(Product.objects.filter(is_active=True, stock__gt=0)[:8])
            head = f"We have {total} products across {len(cats)} categories; {in_stock} currently in stock.\n"
            if cats:
                head += "Categories: " + ", ".join(c.name for c in cats) + ".\n"
            if sample:
                head += "Examples in stock:\n" + "\n".join("- " + _product_line(p) for p in sample)
            head += f"\nBrowse /products/ or ask 'price of <item>'. Call {PHONE1}."
            return head
        except Exception:
            pass

    # ---- PRODUCT SEARCH + PRICE + STOCK (system data) ----
    query = _extract_query(message)
    if query:
        try:
            # exact-ish name match first
            qs = Product.objects.filter(is_active=True)
            matches = []
            for term in query.split():
                matches = list(qs.filter(name__icontains=term) | qs.filter(description__icontains=term) | qs.filter(category__name__icontains=term))
                if matches:
                    break
            if not matches:
                # whole-query match
                matches = list(qs.filter(name__icontains=query) | qs.filter(description__icontains=query) | qs.filter(category__name__icontains=query))
            if matches:
                matches = matches[:5]
                if len(matches) == 1:
                    return _product_line(matches[0]) + f"\nAsk me for more or call {PHONE1}."
                return f"I found {len(matches)} matching product(s) in our system:\n" + "\n".join("- " + _product_line(p) for p in matches)
            # category-name match
            cat = Category.objects.filter(is_active=True, name__icontains=query).first()
            if cat:
                prods = list(cat.products.filter(is_active=True)[:6])
                return f"{cat.name}: {cat.products.filter(is_active=True).count()} products." + (("\n" + "\n".join("- " + _product_line(p) for p in prods)) if prods else "")
        except Exception:
            pass

    return DEFAULT_REPLY
