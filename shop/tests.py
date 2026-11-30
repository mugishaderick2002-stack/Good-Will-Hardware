"""Test suite for Good Will Hardware (Django + no JavaScript)."""

from django.test import TestCase
from django.urls import reverse

from .models import ADMIN_EMAIL, Category, Order, Product, User


def make_category(name="Tools", slug="tools"):
    return Category.objects.create(name=name, slug=slug, description="tools")


def make_product(cat, name="Hammer", price="25000", stock=10):
    return Product.objects.create(category=cat, name=name, description="a hammer", price=price, stock=stock, is_active=True)


class PageTests(TestCase):
    def test_home_ok(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Good Will Hardware")
        self.assertContains(resp, "Mbarara-Bushenyi Road")
        self.assertContains(resp, "0764176632")
        self.assertContains(resp, "0743646057")

    def test_no_javascript(self):
        resp = self.client.get("/")
        content = resp.content.decode().lower()
        self.assertNotIn("<script", content)
        self.assertNotIn("onclick", content)
        self.assertNotIn("onsubmit", content)
        self.assertNotIn("javascript:", content)

    def test_phones_and_location(self):
        resp = self.client.get("/")
        self.assertContains(resp, "Rwebikona")
        self.assertContains(resp, "Uganda")

    def test_five_popup_notifications_and_five_ads(self):
        resp = self.client.get("/").content.decode()
        self.assertEqual(resp.count("popup-notif popup-notif-"), 5)
        self.assertEqual(resp.count("popup-ad popup-ad-"), 5)
        # always-after timing
        self.assertIn("animation-delay:120s", resp)   # notif 1 at 2 min
        self.assertIn("animation-delay:600s", resp)   # notif 5 at 10 min
        self.assertIn("animation-delay:300s", resp)   # ad 1 at 5 min
        self.assertIn("animation-delay:1500s", resp)  # ad 5 at 25 min

    def test_social_platforms(self):
        resp = self.client.get("/social/").content.decode().lower()
        for platform in ["whatsapp", "telegram", "instagram", "tiktok", "youtube"]:
            self.assertIn(platform, resp)

    def test_chat_bot_page(self):
        resp = self.client.get("/chat/")
        self.assertEqual(resp.status_code, 200)

    def test_chat_board_page(self):
        resp = self.client.get("/chatboard/")
        self.assertEqual(resp.status_code, 200)


class CustomerAccountTests(TestCase):
    def test_customer_requires_full_name_phone_email(self):
        resp = self.client.post(reverse("shop:register"), {
            "full_name": "", "phone": "", "email": "x@example.com",
            "password": "12345", "confirm_password": "12345",
        })
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(email="x@example.com").exists())

    def test_password_must_be_5_to_8_numeric(self):
        # valid: 5 and 8 digit numeric
        for i, pw in enumerate(["12345", "12345678"]):
            self.client.logout()  # registering auto-logs-in; reset between attempts
            resp = self.client.post(reverse("shop:register"), {
                "full_name": "User %d" % i, "phone": "0700000000", "email": "u%d@example.com" % i,
                "password": pw, "confirm_password": pw,
            })
            self.assertTrue(User.objects.filter(email="u%d@example.com" % i).exists(), pw)
        # invalid: too short, too long, non-numeric
        for pw in ["1234", "123456789", "abcde", "abc123", "1234a", ""]:
            self.client.logout()
            resp = self.client.post(reverse("shop:register"), {
                "full_name": "Bad", "phone": "0700000000", "email": "bad@example.com",
                "password": pw, "confirm_password": pw,
            })
            self.assertFalse(User.objects.filter(email="bad@example.com").exists(), pw)

    def test_create_account_first_then_login(self):
        self.client.post(reverse("shop:register"), {
            "full_name": "Jane Customer", "phone": "0764176632", "email": "jane@example.com",
            "password": "54321", "confirm_password": "54321",
        })
        user = User.objects.get(email="jane@example.com")
        self.assertTrue(user.is_customer)
        self.assertEqual(user.full_name, "Jane Customer")
        self.assertEqual(user.phone, "0764176632")
        # can log in
        self.client.logout()
        resp = self.client.post(reverse("shop:login"), {"email": "jane@example.com", "password": "54321"})
        self.assertEqual(resp.status_code, 302)

    def test_confirm_password_mismatch(self):
        self.client.post(reverse("shop:register"), {
            "full_name": "X", "phone": "1", "email": "m@example.com",
            "password": "12345", "confirm_password": "12346",
        })
        self.assertFalse(User.objects.filter(email="m@example.com").exists())


class AdminTests(TestCase):
    def _make_admin(self):
        # admin already created by data migration 0003; reset password
        admin, _ = User.objects.get_or_create(email=ADMIN_EMAIL, defaults={"full_name": "Hillary Taremwa"})
        admin.is_staff = True; admin.is_superuser = True; admin.is_active = True
        admin.set_password("Admin123"); admin.save()
        return admin

    def test_admin_sign_in_email_and_password(self):
        self._make_admin()
        resp = self.client.post(reverse("shop:admin_login"), {"email": ADMIN_EMAIL, "password": "Admin123"})
        self.assertEqual(resp.status_code, 302)
        resp = self.client.get(reverse("shop:admin_dashboard"))
        self.assertEqual(resp.status_code, 200)

    def test_admin_wrong_password_rejected(self):
        self._make_admin()
        self.client.post(reverse("shop:admin_login"), {"email": ADMIN_EMAIL, "password": "wrong"})
        resp = self.client.get(reverse("shop:admin_dashboard"))
        self.assertNotEqual(resp.status_code, 200)

    def test_admin_required(self):
        resp = self.client.get(reverse("shop:admin_dashboard"))
        self.assertEqual(resp.status_code, 302)  # redirect to admin login

    def test_admin_manage_products(self):
        admin = self._make_admin()
        self.client.force_login(admin)
        cat = make_category()
        resp = self.client.post(reverse("shop:admin_product_new"), {
            "category": cat.pk, "name": "Drill", "slug": "", "description": "power drill",
            "price": "120000", "old_price": "", "stock": "5", "image_url": "", "is_featured": "on", "is_active": "on",
        })
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Product.objects.filter(name="Drill").exists())

    def test_customer_cannot_access_admin(self):
        user = User.objects.create_user(email="c@example.com", password="12345", full_name="C", is_customer=True)
        self.client.force_login(user)
        resp = self.client.get(reverse("shop:admin_dashboard"))
        self.assertEqual(resp.status_code, 302)


class ShopFlowTests(TestCase):
    def setUp(self):
        self.cat = make_category()
        self.product = make_product(self.cat)
        self.user = User.objects.create_user(email="buyer@example.com", password="12345", full_name="Buyer", phone="0700000000")

    def test_add_to_cart_requires_login(self):
        resp = self.client.post(reverse("shop:cart_add", args=[self.product.pk]), {"quantity": 1})
        self.assertEqual(resp.status_code, 302)

    def test_cart_and_checkout(self):
        self.client.force_login(self.user)
        self.client.post(reverse("shop:cart_add", args=[self.product.pk]), {"quantity": 2})
        resp = self.client.get(reverse("shop:cart"))
        self.assertContains(resp, "Hammer")
        resp = self.client.post(reverse("shop:checkout"), {
            "full_name": "Buyer", "phone": "0764176632", "email": "buyer@example.com",
            "address": "Rwebikona", "city": "Mbarara", "notes": "", "payment_method": "pay_on_delivery", "promo_code": "",
        })
        self.assertEqual(resp.status_code, 302)
        order = Order.objects.latest("created_at")
        from decimal import Decimal
        self.assertEqual(order.total, Decimal("25000.00") * 2)
        self.assertEqual(order.items.count(), 1)

    def test_chat_bot_server_side(self):
        self.client.get("/chat/")
        resp = self.client.post("/chat/", {"message": "where are you located"})
        self.assertEqual(resp.status_code, 302)
        resp = self.client.get("/chat/")
        self.assertContains(resp, "Rwebikona")

    def test_chat_board_post(self):
        resp = self.client.post("/chatboard/", {"message": "Hello everyone", "name": "Fan"})
        self.assertEqual(resp.status_code, 302)
        resp = self.client.get("/chatboard/")
        self.assertContains(resp, "Hello everyone")

    def test_newsletter(self):
        resp = self.client.post(reverse("shop:newsletter_subscribe"), {"email": "nl@example.com"})
        self.assertEqual(resp.status_code, 302)

    def test_advertise_with_us(self):
        resp = self.client.post(reverse("shop:advertise"), {
            "name": "Ad Co", "email": "ad@example.com", "phone": "1", "ad_type": "banner", "message": "hi",
        })
        self.assertEqual(resp.status_code, 302)

    def test_marketing_and_video_advert_pages(self):
        self.assertEqual(self.client.get("/marketing/").status_code, 200)
        resp = self.client.get("/advert/")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "goodwill-advert")
