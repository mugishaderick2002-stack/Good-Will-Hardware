"""URL routes for Good Will Hardware (customer + custom pure-HTML admin)."""

from django.urls import path

from . import admin_views, views

app_name = "shop"

urlpatterns = [
    # Home & catalog
    path("", views.home, name="home"),
    path("products/", views.product_list, name="products"),
    path("products/<slug:slug>/", views.product_detail, name="product"),
    path("category/<slug:slug>/", views.category, name="category"),
    path("search/", views.product_list, name="search"),

    # Customer accounts (create account first; numeric 5-8 digit password)
    path("accounts/register/", views.register, name="register"),
    path("accounts/signup/", views.register, name="signup"),
    path("accounts/login/", views.customer_login, name="login"),
    path("accounts/logout/", views.customer_logout, name="logout"),
    path("accounts/account/", views.account, name="account"),
    path("welcome/", views.welcome, name="welcome"),

    # Cart & checkout
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:product_id>/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:product_id>/", views.cart_remove, name="cart_remove"),
    path("cart/clear/", views.cart_clear, name="cart_clear"),
    path("checkout/", views.checkout, name="checkout"),
    path("order/<int:pk>/confirmation/", views.order_confirmation, name="order_confirmation"),

    # Marketing & advertising
    path("promotions/", views.promotions, name="promotions"),
    path("advertise/", views.advertise, name="advertise"),
    path("marketing/", views.marketing, name="marketing"),
    path("advert/", views.advert_video, name="advert_video"),
    path("social/", views.social, name="social"),
    path("newsletter/subscribe/", views.newsletter_subscribe, name="newsletter_subscribe"),

    # Contact
    path("contact/", views.contact, name="contact"),

    # Chat board (persistent, no JavaScript) + chat bot (server-side)
    path("chatboard/", views.chat_board, name="chat_board"),
    path("chat/", views.chat, name="chat"),
    path("chat/clear/", views.chat_clear, name="chat_clear"),

    # ------------------------------------------------------------------
    # Custom admin panel (pure HTML; no JavaScript)
    # Admin signs in at /admin/
    # ------------------------------------------------------------------
    path("admin/", admin_views.admin_login, name="admin_login"),
    path("admin/login/", admin_views.admin_login, name="admin_login_alt"),
    path("admin/logout/", admin_views.admin_logout, name="admin_logout"),
    path("admin/dashboard/", admin_views.admin_dashboard, name="admin_dashboard"),

    path("admin/categories/", admin_views.admin_categories, name="admin_categories"),
    path("admin/categories/new/", admin_views.admin_category_new, name="admin_category_new"),
    path("admin/categories/<int:pk>/edit/", admin_views.admin_category_edit, name="admin_category_edit"),
    path("admin/categories/<int:pk>/delete/", admin_views.admin_category_delete, name="admin_category_delete"),

    path("admin/products/", admin_views.admin_products, name="admin_products"),
    path("admin/products/new/", admin_views.admin_product_new, name="admin_product_new"),
    path("admin/products/<int:pk>/edit/", admin_views.admin_product_edit, name="admin_product_edit"),
    path("admin/products/<int:pk>/delete/", admin_views.admin_product_delete, name="admin_product_delete"),

    path("admin/orders/", admin_views.admin_orders, name="admin_orders"),
    path("admin/orders/<int:pk>/", admin_views.admin_order_detail, name="admin_order_detail"),

    path("admin/customers/", admin_views.admin_customers, name="admin_customers"),

    path("admin/banners/", admin_views.admin_banners, name="admin_banners"),
    path("admin/banners/<int:pk>/delete/", admin_views.admin_banner_delete, name="admin_banner_delete"),
    path("admin/promos/", admin_views.admin_promos, name="admin_promos"),
    path("admin/promos/<int:pk>/delete/", admin_views.admin_promo_delete, name="admin_promo_delete"),
    path("admin/newsletter/", admin_views.admin_newsletter, name="admin_newsletter"),
    path("admin/ad-requests/", admin_views.admin_ad_requests, name="admin_ad_requests"),
    path("admin/ad-requests/<int:pk>/handled/", admin_views.admin_ad_request_handled, name="admin_ad_request_handled"),
    path("admin/messages/", admin_views.admin_messages, name="admin_messages"),
    path("admin/messages/<int:pk>/handled/", admin_views.admin_message_handled, name="admin_message_handled"),
    path("admin/chat/", admin_views.admin_chat, name="admin_chat"),
]
