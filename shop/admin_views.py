"""Custom admin panel - pure HTML, no JavaScript, no django.contrib.admin.

Admin signs in with email + password (admin account created with
`python manage.py seed` or `python manage.py create_admin`).
"""

from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import AdminLoginForm, CategoryAdminForm, ProductAdminForm
from .models import (
    AdvertisingRequest,
    Banner,
    Category,
    ChatMessage,
    ContactMessage,
    NewsletterSubscriber,
    Order,
    OrderItem,
    Product,
    PromoCode,
    User,
)

ADMIN_EMAIL = "hillarytaremwa7@gmail.com"
ADMIN_DEFAULT_PASSWORD = "Admin123"


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            return redirect(reverse("shop:admin_login") + "?next=" + request.path)
        return view_func(request, *args, **kwargs)
    return wrapper


# --------------------------------------------------------------------------
# Auth
# --------------------------------------------------------------------------
def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("shop:admin_dashboard")
    if request.method == "POST":
        form = AdminLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"].strip().lower()
            password = form.cleaned_data["password"]
            user = authenticate(request, username=email, password=password)
            if user is not None and user.is_active and user.is_staff:
                login(request, user)
                messages.success(request, f"Welcome, {user.get_short_name()}.")
                next_url = request.POST.get("next") or reverse("shop:admin_dashboard")
                return redirect(next_url)
            messages.error(request, "Invalid admin email or password.")
    else:
        form = AdminLoginForm(initial={"email": ADMIN_EMAIL})
    return render(request, "shop/admin/login.html", {"form": form, "admin_email": ADMIN_EMAIL})


def admin_logout(request):
    logout(request)
    messages.info(request, "Logged out.")
    return redirect("shop:admin_login")


# --------------------------------------------------------------------------
# Dashboard
# --------------------------------------------------------------------------
@admin_required
def admin_dashboard(request):
    context = {
        "product_count": Product.objects.count(),
        "category_count": Category.objects.count(),
        "customer_count": User.objects.filter(is_customer=True).count(),
        "order_count": Order.objects.count(),
        "pending_orders": Order.objects.filter(status="pending").count(),
        "newsletter_count": NewsletterSubscriber.objects.filter(active=True).count(),
        "ad_request_count": AdvertisingRequest.objects.filter(handled=False).count(),
        "message_count": ContactMessage.objects.filter(handled=False).count(),
        "recent_orders": Order.objects.all()[:8],
        "recent_messages": ContactMessage.objects.all()[:5],
    }
    return render(request, "shop/admin/dashboard.html", context)


# --------------------------------------------------------------------------
# Categories
# --------------------------------------------------------------------------
@admin_required
def admin_categories(request):
    categories = Category.objects.all()
    return render(request, "shop/admin/categories.html", {"categories": categories})


@admin_required
def admin_category_new(request):
    return _category_form(request, instance=None)


@admin_required
def admin_category_edit(request, pk):
    instance = get_object_or_404(Category, pk=pk)
    return _category_form(request, instance=instance)


def _category_form(request, instance):
    if request.method == "POST":
        form = CategoryAdminForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Category saved.")
            return redirect("shop:admin_categories")
    else:
        form = CategoryAdminForm(instance=instance)
    return render(request, "shop/admin/category_form.html", {"form": form, "instance": instance})


@admin_required
def admin_category_delete(request, pk):
    instance = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        instance.delete()
        messages.success(request, "Category deleted.")
    return redirect("shop:admin_categories")


# --------------------------------------------------------------------------
# Products
# --------------------------------------------------------------------------
@admin_required
def admin_products(request):
    products = Product.objects.select_related("category").all()
    return render(request, "shop/admin/products.html", {"products": products})


@admin_required
def admin_product_new(request):
    return _product_form(request, instance=None)


@admin_required
def admin_product_edit(request, pk):
    instance = get_object_or_404(Product, pk=pk)
    return _product_form(request, instance=instance)


def _product_form(request, instance):
    if request.method == "POST":
        form = ProductAdminForm(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Product saved.")
            return redirect("shop:admin_products")
    else:
        form = ProductAdminForm(instance=instance)
    return render(request, "shop/admin/product_form.html", {"form": form, "instance": instance})


@admin_required
def admin_product_delete(request, pk):
    instance = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        instance.delete()
        messages.success(request, "Product deleted.")
    return redirect("shop:admin_products")


# --------------------------------------------------------------------------
# Orders
# --------------------------------------------------------------------------
@admin_required
def admin_orders(request):
    orders = Order.objects.all()
    return render(request, "shop/admin/orders.html", {"orders": orders, "statuses": Order.STATUS_CHOICES})


@admin_required
def admin_order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == "POST":
        status = request.POST.get("status")
        if status in dict(Order.STATUS_CHOICES):
            order.status = status
            order.save(update_fields=["status"])
            messages.success(request, "Order status updated.")
            return redirect("shop:admin_order_detail", pk=order.pk)
    return render(request, "shop/admin/order_detail.html", {"order": order, "statuses": Order.STATUS_CHOICES})


# --------------------------------------------------------------------------
# Customers
# --------------------------------------------------------------------------
@admin_required
def admin_customers(request):
    customers = User.objects.filter(is_customer=True)
    return render(request, "shop/admin/customers.html", {"customers": customers})


# --------------------------------------------------------------------------
# Marketing: banners, promo codes, newsletter, advertising requests, messages
# --------------------------------------------------------------------------
@admin_required
def admin_banners(request):
    banners = Banner.objects.all()
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add":
            Banner.objects.create(
                slot=request.POST.get("slot", "mid"),
                title=request.POST.get("title", "").strip(),
                subtitle=request.POST.get("subtitle", "").strip(),
                link_url=request.POST.get("link_url", "").strip(),
                order=int(request.POST.get("order") or 0),
                active=request.POST.get("active") == "on",
            )
            messages.success(request, "Banner added.")
            return redirect("shop:admin_banners")
    return render(request, "shop/admin/banners.html", {"banners": banners, "slots": Banner.SLOT_CHOICES})


@admin_required
def admin_banner_delete(request, pk):
    banner = get_object_or_404(Banner, pk=pk)
    if request.method == "POST":
        banner.delete()
    return redirect("shop:admin_banners")


@admin_required
def admin_promos(request):
    promos = PromoCode.objects.all()
    if request.method == "POST":
        code = request.POST.get("code", "").strip().upper()
        if code:
            PromoCode.objects.get_or_create(code=code, defaults={
                "discount_percent": int(request.POST.get("discount_percent") or 10),
                "active": request.POST.get("active") == "on",
                "description": request.POST.get("description", "").strip(),
            })
            messages.success(request, "Promo code saved.")
            return redirect("shop:admin_promos")
    return render(request, "shop/admin/promos.html", {"promos": promos})


@admin_required
def admin_promo_delete(request, pk):
    promo = get_object_or_404(PromoCode, pk=pk)
    if request.method == "POST":
        promo.delete()
    return redirect("shop:admin_promos")


@admin_required
def admin_newsletter(request):
    subscribers = NewsletterSubscriber.objects.all()
    return render(request, "shop/admin/newsletter.html", {"subscribers": subscribers})


@admin_required
def admin_ad_requests(request):
    ad_requests = AdvertisingRequest.objects.all()
    return render(request, "shop/admin/ad_requests.html", {"ad_requests": ad_requests})


@admin_required
def admin_ad_request_handled(request, pk):
    req = get_object_or_404(AdvertisingRequest, pk=pk)
    if request.method == "POST":
        req.handled = not req.handled
        req.save(update_fields=["handled"])
    return redirect("shop:admin_ad_requests")


@admin_required
def admin_messages(request):
    contact_messages = ContactMessage.objects.all()
    return render(request, "shop/admin/messages.html", {"contact_messages": contact_messages})


@admin_required
def admin_message_handled(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    if request.method == "POST":
        msg.handled = not msg.handled
        msg.save(update_fields=["handled"])
    return redirect("shop:admin_messages")


@admin_required
def admin_chat(request):
    messages_qs = ChatMessage.objects.all().order_by("-created_at")[:200]
    return render(request, "shop/admin/chat.html", {"chat_messages": messages_qs})
