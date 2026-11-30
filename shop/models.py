"""Models for Good Will Hardware e-commerce shop.

Pure Django + online PostgreSQL. No JavaScript involved.
"""

from decimal import Decimal

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

# Customers choose passwords that are 5-8 characters long AND numeric.
PASSWORD_VALIDATOR_REGEX = r"^\d{5,8}$"
password_validator = RegexValidator(
    regex=PASSWORD_VALIDATOR_REGEX,
    message="Password must be between 5 and 8 characters long and contain numbers only.",
)

# --------------------------------------------------------------------------
# Business constants
# --------------------------------------------------------------------------
SITE_NAME = "Good Will Hardware"
SITE_TAGLINE = "quality hardware materials for you live better!!!, live longer"
SITE_ADDRESS = "Rwebikona, along Mbarara-Bushenyi Road, Mbarara City, Uganda"
SITE_CITY = "Mbarara"
SITE_COUNTRY = "Uganda"
PHONE_PRIMARY = "0764176632"
PHONE_SECONDARY = "0743646057"
PHONE_PRIMARY_INTL = "+256764176632"
PHONE_SECONDARY_INTL = "+256743646057"
WHATSAPP_PRIMARY = "256764176632"
WHATSAPP_SECONDARY = "256743646057"
ADMIN_EMAIL = "hillarytaremwa7@gmail.com"

SOCIAL_PLATFORMS = [
    {"name": "WhatsApp", "icon": "whatsapp", "url": "https://wa.me/" + WHATSAPP_PRIMARY},
    {"name": "Telegram", "icon": "telegram", "url": "https://t.me/goodwillhardware"},
    {"name": "Instagram", "icon": "instagram", "url": "https://www.instagram.com/goodwillhardware"},
    {"name": "TikTok", "icon": "tiktok", "url": "https://www.tiktok.com/@goodwillhardware"},
    {"name": "YouTube", "icon": "youtube", "url": "https://www.youtube.com/@goodwillhardware"},
    {"name": "Facebook", "icon": "facebook", "url": "https://www.facebook.com/goodwillhardware"},
    {"name": "X (Twitter)", "icon": "x", "url": "https://x.com/goodwillhardware"},
]

PAYMENT_METHODS = [
    ("pay_on_delivery", "Pay on delivery"),
    ("mobile_money", "Mobile money (MTN MoMo / Airtel Money)"),
    ("bank_transfer", "Bank transfer"),
]


# --------------------------------------------------------------------------
# Authentication
# --------------------------------------------------------------------------
class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, full_name="", phone="", **extra_fields):
        if not email:
            raise ValueError("An email address is required.")
        email = self.normalize_email(email).strip().lower()
        user = self.model(email=email, full_name=full_name.strip(), phone=phone.strip(), **extra_fields)
        if password is not None:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, full_name="", phone="", **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_customer", False)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self.create_user(email, password, full_name=full_name, phone=phone, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Customer or admin. Customers sign in with email + 5-8 digit password."""

    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    is_customer = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False, help_text="Admin / staff access.")
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        ordering = ["-date_joined"]

    def __str__(self):
        return self.email

    def get_full_name(self):
        return self.full_name or self.email

    def get_short_name(self):
        return (self.full_name.split(" ")[0] if self.full_name else self.email)


# --------------------------------------------------------------------------
# Catalog
# --------------------------------------------------------------------------
class Category(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="categories", blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) or "category"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("shop:category", kwargs={"slug": self.slug})


class Product(models.Model):
    category = models.ForeignKey(Category, related_name="products", on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    old_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True,
                                    help_text="Original price for showing a discount.")
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to="products", blank=True, null=True)
    image_url = models.CharField(max_length=500, blank=True, help_text="Optional external image URL.")
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-is_featured", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "product"
            slug = base
            n = 2
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("shop:product", kwargs={"slug": self.slug})

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price and self.old_price > 0:
            return int(round((1 - (self.price / self.old_price)) * 100))
        return 0

    def image_display(self):
        if self.image:
            return self.image.url
        if self.image_url:
            return self.image_url
        return None


# --------------------------------------------------------------------------
# Orders
# --------------------------------------------------------------------------
class PromoCode(models.Model):
    code = models.CharField(max_length=40, unique=True)
    discount_percent = models.PositiveIntegerField(default=10)
    active = models.BooleanField(default=True)
    description = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} ({self.discount_percent}% off)"

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)


class Order(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("paid", "Paid"),
        ("shipped", "Shipped / Out for delivery"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(User, related_name="orders", on_delete=models.SET_NULL, null=True, blank=True)
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=40)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100, default="Mbarara")
    notes = models.TextField(blank=True)
    payment_method = models.CharField(max_length=40, default="pay_on_delivery")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    promo_code = models.CharField(max_length=40, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk} - {self.full_name}"

    @property
    def payment_method_display(self):
        return dict(PAYMENT_METHODS).get(self.payment_method, self.payment_method)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, null=True, blank=True, on_delete=models.SET_NULL)
    product_name = models.CharField(max_length=200)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.product_name}"

    @property
    def line_total(self):
        return self.unit_price * self.quantity


# --------------------------------------------------------------------------
# Marketing & advertising
# --------------------------------------------------------------------------
class Banner(models.Model):
    """Admin-managed advertising banner."""

    SLOT_CHOICES = [
        ("top", "Top announcement bar"),
        ("hero", "Homepage hero advert"),
        ("sidebar", "Sidebar advert"),
        ("mid", "Mid-page advert"),
        ("popup", "Popup advert"),
    ]

    slot = models.CharField(max_length=20, choices=SLOT_CHOICES, default="mid")
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    image = models.ImageField(upload_to="ads", blank=True, null=True)
    link_url = models.CharField(max_length=500, blank=True)
    order = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["slot", "order", "title"]

    def __str__(self):
        return self.title


class NewsletterSubscriber(models.Model):
    """Email marketing list."""

    name = models.CharField(max_length=150, blank=True)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=40, blank=True)
    subscribed_at = models.DateTimeField(default=timezone.now)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-subscribed_at"]

    def __str__(self):
        return self.email


class AdvertisingRequest(models.Model):
    """'Advertise with us' form - all forms of advertising."""

    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    ad_type = models.CharField(max_length=80, blank=True,
                               help_text="Banner, video, social media, newsletter, promotion...")
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    handled = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Ad request from {self.name}"


class ContactMessage(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    handled = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Message from {self.name}"


# --------------------------------------------------------------------------
# Chat board (server-side, no JavaScript) + chat bot
# --------------------------------------------------------------------------
class BoardPost(models.Model):
    """Public chat board - persisted messages, pure HTML form, no JavaScript."""

    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    author_name = models.CharField(max_length=150)
    text = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return f"{self.author_name}: {self.text[:50]}"


class ChatMessage(models.Model):
    SENDER_CHOICES = [("user", "Customer"), ("bot", "Good Will Hardware bot")]

    session_key = models.CharField(max_length=64, blank=True, db_index=True)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES, default="user")
    text = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["created_at", "pk"]

    def __str__(self):
        return f"[{self.sender}] {self.text[:60]}"
