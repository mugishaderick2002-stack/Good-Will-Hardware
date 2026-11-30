"""Customer-facing views. Pure HTML + CSS, no JavaScript."""

from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from . import cart as cart_helper
from .chatbot import bot_reply
from .forms import (
    AdvertisingRequestForm,
    CustomerLoginForm,
    CustomerRegistrationForm,
    CheckoutForm,
    ContactForm,
    NewsletterForm,
)
from .models import (
    PHONE_PRIMARY,
    PHONE_SECONDARY,
    Banner,
    BoardPost,
    Category,
    ChatMessage,
    NewsletterSubscriber,
    Order,
    OrderItem,
    Product,
    PromoCode,
    User,
)


# --------------------------------------------------------------------------
# Home & catalog
# --------------------------------------------------------------------------
def home(request):
    categories = Category.objects.filter(is_active=True)
    featured = Product.objects.filter(is_active=True, is_featured=True)[:8]
    if not featured:
        featured = Product.objects.filter(is_active=True)[:8]
    latest = Product.objects.filter(is_active=True).order_by("-created_at")[:8]
    banners = Banner.objects.filter(active=True)
    context = {
        "categories": categories,
        "featured": featured,
        "latest": latest,
        "hero_ads": banners.filter(slot="hero"),
        "top_ads": banners.filter(slot="top"),
        "mid_ads": banners.filter(slot="mid"),
        "sidebar_ads": banners.filter(slot="sidebar"),
    }
    return render(request, "shop/home.html", context)


def product_list(request):
    query = request.GET.get("q", "").strip()
    products = Product.objects.filter(is_active=True)
    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )
    return render(request, "shop/product_list.html", {"products": products, "query": query, "title": "All products"})


def category(request, slug):
    cat = get_object_or_404(Category, slug=slug, is_active=True)
    products = cat.products.filter(is_active=True)
    return render(request, "shop/product_list.html", {"products": products, "category": cat, "title": cat.name})


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related = Product.objects.filter(category=product.category, is_active=True).exclude(pk=product.pk)[:4]
    return render(request, "shop/product_detail.html", {"product": product, "related": related})


# --------------------------------------------------------------------------
# Customer accounts (create account first; numeric 5-8 digit passwords)
# --------------------------------------------------------------------------
def register(request):
    if request.user.is_authenticated and request.user.is_customer:
        return redirect("shop:account")
    if request.method == "POST":
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
                full_name=form.cleaned_data["full_name"],
                phone=form.cleaned_data["phone"],
                is_customer=True,
                is_staff=False,
            )
            login(request, user)
            messages.success(request, "Welcome to Good Will Hardware! Your account has been created.")
            next_url = request.POST.get("next") or request.GET.get("next") or reverse("shop:home")
            return redirect(reverse("shop:welcome") + "?next=" + next_url)
    else:
        form = CustomerRegistrationForm()
    return render(request, "shop/register.html", {"form": form})


def customer_login(request):
    if request.user.is_authenticated:
        return redirect("shop:home")
    if request.method == "POST":
        form = CustomerLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"].strip().lower()
            password = form.cleaned_data["password"]
            user = authenticate(request, username=email, password=password)
            if user is not None and user.is_active:
                login(request, user)
                messages.success(request, f"Welcome back, {user.get_short_name()}!")
                next_url = request.POST.get("next") or request.GET.get("next") or reverse("shop:home")
                return redirect(reverse("shop:welcome") + "?next=" + next_url)
            messages.error(request, "Invalid email or password. Please try again.")
    else:
        form = CustomerLoginForm()
    return render(request, "shop/login.html", {"form": form})


def customer_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("shop:home")


def welcome(request):
    """Welcoming speaker advert - always shown after a user logs in. No JS."""
    next_url = request.GET.get("next") or "/"
    # safe same-site next
    if not next_url.startswith("/") or next_url.startswith("//"):
        next_url = "/"
    return render(request, "shop/welcome.html", {"next": next_url})


def account(request):
    if not request.user.is_authenticated:
        return redirect(reverse("shop:login") + "?next=/accounts/account/")
    orders = Order.objects.filter(user=request.user)[:25]
    return render(request, "shop/account.html", {"orders": orders})


# --------------------------------------------------------------------------
# Cart (server-side session; login required to buy)
# --------------------------------------------------------------------------
def cart_view(request):
    items, total, count = cart_helper.cart_items(request)
    return render(request, "shop/cart.html", {"items": items, "total": total, "count": count})


def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if not request.user.is_authenticated:
        messages.info(request, "Please create an account or log in first to shop.")
        return redirect(reverse("shop:login") + "?next=" + reverse("shop:product", kwargs={"slug": product.slug}))
    if request.method == "POST":
        try:
            quantity = max(1, int(request.POST.get("quantity", 1)))
        except (TypeError, ValueError):
            quantity = 1
        cart_helper.cart_add(request, product.pk, quantity)
        messages.success(request, f"Added {product.name} to your cart.")
    return redirect("shop:cart")


def cart_update(request, product_id):
    if request.method == "POST":
        try:
            quantity = int(request.POST.get("quantity", 1))
        except (TypeError, ValueError):
            quantity = 1
        cart_helper.cart_set(request, product_id, quantity)
    return redirect("shop:cart")


def cart_remove(request, product_id):
    cart_helper.cart_remove(request, product_id)
    messages.info(request, "Item removed from cart.")
    return redirect("shop:cart")


def cart_clear(request):
    cart_helper.cart_clear(request)
    return redirect("shop:cart")


# --------------------------------------------------------------------------
# Checkout & orders
# --------------------------------------------------------------------------
def checkout(request):
    if not request.user.is_authenticated:
        messages.info(request, "Please create an account or log in first to checkout.")
        return redirect(reverse("shop:login") + "?next=/checkout/")

    items, total, count = cart_helper.cart_items(request)
    if not items:
        messages.warning(request, "Your cart is empty.")
        return redirect("shop:cart")

    initial = {
        "full_name": request.user.full_name,
        "phone": request.user.phone,
        "email": request.user.email,
        "city": "Mbarara",
    }

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            subtotal = total
            discount = Decimal("0.00")
            promo_code_obj = None
            promo_code = data.get("promo_code", "").strip().upper()
            if promo_code:
                promo_code_obj = PromoCode.objects.filter(code=promo_code, active=True).first()
                if promo_code_obj:
                    discount = (subtotal * promo_code_obj.discount_percent / Decimal("100")).quantize(Decimal("0.01"))
                else:
                    messages.warning(request, "Promo code not recognised - no discount applied.")
            grand_total = subtotal - discount

            order = Order.objects.create(
                user=request.user,
                full_name=data["full_name"],
                phone=data["phone"],
                email=data.get("email", ""),
                address=data["address"],
                city=data["city"],
                notes=data.get("notes", ""),
                payment_method=data["payment_method"],
                status="pending",
                total=grand_total,
                discount=discount,
                promo_code=promo_code_obj.code if promo_code_obj else promo_code,
            )
            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    product_name=item["product"].name,
                    unit_price=item["product"].price,
                    quantity=item["quantity"],
                )
                # reduce stock
                p = item["product"]
                p.stock = max(0, p.stock - item["quantity"])
                p.save(update_fields=["stock"])

            cart_helper.cart_clear(request)
            messages.success(request, f"Order #{order.pk} placed! We will call {order.phone} to confirm.")
            return redirect("shop:order_confirmation", pk=order.pk)
    else:
        form = CheckoutForm(initial=initial)

    promo_codes = PromoCode.objects.filter(active=True)
    return render(request, "shop/checkout.html", {
        "form": form, "items": items, "total": total, "promo_codes": promo_codes,
    })


def order_confirmation(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.user.is_authenticated and order.user_id and order.user_id != request.user.id and not request.user.is_staff:
        return redirect("shop:home")
    return render(request, "shop/order_confirmation.html", {
        "order": order, "phone_primary": PHONE_PRIMARY, "phone_secondary": PHONE_SECONDARY,
    })


# --------------------------------------------------------------------------
# Marketing & advertising
# --------------------------------------------------------------------------
def promotions(request):
    on_sale = Product.objects.filter(is_active=True, old_price__isnull=False)
    promo_codes = PromoCode.objects.filter(active=True)
    mid_ads = Banner.objects.filter(active=True, slot="mid")
    return render(request, "shop/promotions.html", {"on_sale": on_sale, "promo_codes": promo_codes, "mid_ads": mid_ads})


def advertise(request):
    """'Advertise with us' - every form of advertising & marketing."""
    if request.method == "POST":
        form = AdvertisingRequestForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks! Your advertising request has been received. We will contact you.")
            return redirect("shop:advertise")
    else:
        form = AdvertisingRequestForm()
    return render(request, "shop/advertise.html", {"form": form})


def newsletter_subscribe(request):
    if request.method == "POST":
        form = NewsletterForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"].strip().lower()
            sub, created = NewsletterSubscriber.objects.get_or_create(email=email, defaults={
                "name": form.cleaned_data.get("name", ""),
                "phone": form.cleaned_data.get("phone", ""),
            })
            sub.active = True
            sub.save()
            messages.success(request, "You're subscribed to Good Will Hardware updates & promotions!")
            return redirect(request.META.get("HTTP_REFERER") or reverse("shop:home"))
        messages.error(request, "Please enter a valid email address.")
    return redirect(request.META.get("HTTP_REFERER") or reverse("shop:home"))


def marketing(request):
    """Marketing hub: social media kit, video advert, every platform."""
    return render(request, "shop/marketing.html")


def advert_video(request):
    """One video advert, ready for every social media platform."""
    return render(request, "shop/advert_video.html")


def social(request):
    return render(request, "shop/social.html")


# --------------------------------------------------------------------------
# Contact
# --------------------------------------------------------------------------
def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks! Your message has been sent. We will get back to you.")
            return redirect("shop:contact")
    else:
        form = ContactForm()
    return render(request, "shop/contact.html", {"form": form})


# --------------------------------------------------------------------------
# Chat board (server-side, no JavaScript) - persistent public messages
# --------------------------------------------------------------------------
def chat_board(request):
    if request.method == "POST":
        text = (request.POST.get("message") or "").strip()
        if text:
            if request.user.is_authenticated:
                name = request.user.get_full_name()
                user = request.user
            else:
                name = (request.POST.get("name") or "Guest").strip()[:150] or "Guest"
                user = None
            BoardPost.objects.create(user=user, author_name=name, text=text)
            messages.success(request, "Your message was posted!")
        return redirect("shop:chat_board")
    posts = BoardPost.objects.all()[:100]
    return render(request, "shop/chat_board.html", {"posts": posts})


# --------------------------------------------------------------------------
# Chat bot (no JavaScript - server rendered)
# --------------------------------------------------------------------------
def chat(request):
    if not request.session.session_key:
        request.session.create()
    session_key = request.session.session_key
    user = request.user if request.user.is_authenticated else None

    if request.method == "POST":
        text = (request.POST.get("message") or "").strip()
        if text:
            ChatMessage.objects.create(session_key=session_key, user=user, sender="user", text=text)
            reply = bot_reply(text, user=user)
            ChatMessage.objects.create(session_key=session_key, user=user, sender="bot", text=reply)
        return redirect("shop:chat")

    history = ChatMessage.objects.filter(session_key=session_key)
    return render(request, "shop/chat.html", {"history": history})


def chat_clear(request):
    if request.session.session_key:
        ChatMessage.objects.filter(session_key=request.session.session_key).delete()
    return redirect("shop:chat")
