"""Smoke test the site with Django's test client (no server needed)."""

import os
import sys

import django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "goodwill.settings")
django.setup()

from django.test import Client  # noqa: E402

c = Client()

PAGES = [
    "/", "/products/", "/search/?q=cement", "/category/building-materials/",
    "/promotions/", "/advertise/", "/marketing/", "/advert/", "/social/",
    "/contact/", "/chat/", "/accounts/login/", "/accounts/register/",
    "/accounts/account/", "/cart/", "/checkout/", "/admin/",
]

fails = 0
for path in PAGES:
    resp = c.get(path, follow=True)
    ok = resp.status_code == 200
    if not ok:
        fails += 1
    print(f"{resp.status_code}  {path}")

# product detail
resp = c.get("/products/portland-cement-50kg/", follow=True)
print("product detail:", resp.status_code)
fails += resp.status_code != 200

# ---- customer registration (numeric 5-8 password) ----
resp = c.post("/accounts/register/", {
    "full_name": "Test Customer", "phone": "0700000000", "email": "test@example.com",
    "password": "12345", "confirm_password": "12345",
}, follow=True)
print("register numeric5:", resp.status_code, "logged in:", resp.wsgi_request.user.is_authenticated)
fails += resp.status_code != 200 or not resp.wsgi_request.user.is_authenticated

# reject bad passwords
c2 = Client()
resp = c2.post("/accounts/register/", {
    "full_name": "Bad Pass", "phone": "0700000000", "email": "bad@example.com",
    "password": "1234", "confirm_password": "1234",
}, follow=True)
rejected_short = not resp.wsgi_request.user.is_authenticated
print("reject 4-digit password:", rejected_short)
fails += not rejected_short

resp = c2.post("/accounts/register/", {
    "full_name": "Bad Pass", "phone": "0700000000", "email": "bad2@example.com",
    "password": "123456789", "confirm_password": "123456789",
}, follow=True)
rejected_long = not resp.wsgi_request.user.is_authenticated
print("reject 9-digit password:", rejected_long)
fails += not rejected_long

resp = c2.post("/accounts/register/", {
    "full_name": "Bad Pass", "phone": "0700000000", "email": "bad3@example.com",
    "password": "abcde", "confirm_password": "abcde",
}, follow=True)
rejected_alpha = not resp.wsgi_request.user.is_authenticated
print("reject non-numeric password:", rejected_alpha)
fails += not rejected_alpha

# accept 8-digit numeric
resp = c2.post("/accounts/register/", {
    "full_name": "Eight Digit", "phone": "0700000000", "email": "eight@example.com",
    "password": "12345678", "confirm_password": "12345678",
}, follow=True)
ok8 = resp.wsgi_request.user.is_authenticated
print("accept 8-digit password:", ok8)
fails += not ok8

# ---- cart + checkout flow (customer logged in) ----
resp = c.post("/cart/add/1/", {"quantity": 2}, follow=True)
print("add to cart:", resp.status_code)
fails += resp.status_code != 200
resp = c.get("/cart/", follow=True)
print("cart page:", resp.status_code, b"UGX" in resp.content)
fails += resp.status_code != 200

resp = c.post("/checkout/", {
    "full_name": "Test Customer", "phone": "0764176632", "email": "test@example.com",
    "address": "Rwebikona", "city": "Mbarara", "notes": "", "payment_method": "mobile_money",
    "promo_code": "WELCOME10",
}, follow=True)
print("checkout:", resp.status_code, "order confirmation:", b"Order #" in resp.content)
fails += resp.status_code != 200 or b"Order #" not in resp.content

# ---- chat bot ----
resp = c.post("/chat/", {"message": "where are you located"}, follow=True)
print("chat:", resp.status_code, b"Rwebikona" in resp.content)
fails += resp.status_code != 200 or b"Rwebikona" not in resp.content

# ---- newsletter ----
resp = c.post("/newsletter/subscribe/", {"email": "nl@example.com", "name": "NL"}, follow=True)
print("newsletter:", resp.status_code)
fails += resp.status_code != 200

# ---- advertising request ----
resp = c.post("/advertise/", {"name": "Ad Co", "email": "ad@example.com", "phone": "1", "ad_type": "banner", "message": "hi"}, follow=True)
print("advertise:", resp.status_code)
fails += resp.status_code != 200

# ---- contact ----
resp = c.post("/contact/", {"name": "X", "email": "x@example.com", "phone": "", "subject": "s", "message": "m"}, follow=True)
print("contact:", resp.status_code)
fails += resp.status_code != 200

# ---- ADMIN ----
admin = Client()
resp = admin.post("/admin/", {"email": "hillarytaremwa7@gmail.com", "password": "Admin123"}, follow=True)
print("admin login:", resp.status_code, "staff:", resp.wsgi_request.user.is_staff)
fails += resp.status_code != 200 or not resp.wsgi_request.user.is_staff

for path in ["/admin/dashboard/", "/admin/categories/", "/admin/products/", "/admin/orders/",
             "/admin/customers/", "/admin/banners/", "/admin/promos/", "/admin/newsletter/",
             "/admin/ad-requests/", "/admin/messages/", "/admin/chat/"]:
    resp = admin.get(path, follow=True)
    ok = resp.status_code == 200
    if not ok:
        fails += 1
    print(f"ADMIN {resp.status_code}  {path}")

# admin wrong password rejected
bad = Client()
resp = bad.post("/admin/", {"email": "hillarytaremwa7@gmail.com", "password": "wrong"}, follow=True)
rejected_admin = not resp.wsgi_request.user.is_staff
print("admin reject wrong password:", rejected_admin)
fails += not rejected_admin

# no JavaScript check: rendered HTML has no <script
resp = c.get("/", follow=True)
has_script = b"<script" in resp.content.lower()
print("no <script> on home:", not has_script)
fails += has_script

# popups present: 5 notif + 5 ads
html = resp.content.decode()
notif_count = html.count("popup-notif popup-notif-")
ad_count = html.count("popup-ad popup-ad-")
print("popup notifications:", notif_count, "popup ads:", ad_count)
fails += notif_count != 5 or ad_count != 5

print("\nFAILS:", fails)
raise SystemExit(1 if fails else 0)
