# Good Will Hardware — E-commerce Website

**Good Will Hardware** is a quality-hardware shop located in **Rwebikona, along Mbarara-Bushenyi Road, Mbarara City, Uganda**.

Built with **HTML + CSS + Django + Python only — no JavaScript anywhere.**
Data lives in an **online database (PostgreSQL)**. Hostable on **Vercel**.

- Phones (calls + all social platforms): **0764176632** and **0743646057**
- Social: **WhatsApp, Telegram, Instagram, TikTok, YouTube, Facebook, X**
- Business logo: `shop/static/shop/img/logo.svg` + `logo.png`
- One **video advert**: `shop/static/shop/video/goodwill-advert.mp4` (+ animated GIF + poster), ready for every social platform

---

## 1. Requirements

- **Python 3.14** (works on 3.11+)
- No JavaScript. Pure HTML forms + CSS. Even pop-ups are CSS animations.

```bash
python -m pip install -r requirements.txt
# (local asset regeneration only:) python -m pip install -r requirements-dev.txt
```

## 2. Online database (PostgreSQL)

Set **`DATABASE_URL`**. Works with **Supabase, Neon, Railway, Render, Vercel Postgres**, any Postgres.

```bash
DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/DATABASE?sslmode=require
```

- Local SQLite (`db.sqlite3`) is used automatically **only** when `DATABASE_URL` is unset (development convenience).
- On **Vercel** you must set `DATABASE_URL`; serverless has no persistent local disk and no persistent SQLite.
- **Uploaded media on Vercel** is ephemeral. Ship product images as static assets, or point to cloud storage (Supabase Storage / S3) via `image_url`. The admin can paste an external image URL.

### Create a free online database

- **Supabase**: create project → Project Settings → Database → copy **Connection string** (URI). Use the **Session pooler** / direct connection with `?sslmode=require`.
- **Neon**: create project → copy connection string (`postgresql://...neon.tech/...?sslmode=require`).
- **Railway / Render**: provision PostgreSQL → copy `DATABASE_URL`.

Then run migrations against it:

```bash
DATABASE_URL=postgresql://... python manage.py migrate
DATABASE_URL=postgresql://... python manage.py seed
```

## 3. Run locally

```bash
python -m django migrate --settings=goodwill.settings
python -m django seed     --settings=goodwill.settings      # admin + provisional catalog
python -m django runserver --settings=goodwill.settings
# open http://127.0.0.1:8000
```

Smoke test (no server): `python tools/smoke_test.py`.

## 4. Admin

**Custom pure-HTML admin panel (no JavaScript), no `django.contrib.admin`.**

- URL: **`/admin/`** (also `/admin/login/`)
- **Admin email: `hillarytaremwa7@gmail.com`**
- **Admin password: `Admin123`**
- Created automatically by `python manage.py seed`, or `python manage.py create_admin`.

Admin can manage: **categories, products (+ image upload, price, stock, featured, description), orders + status, customers, advertising banners, promo codes, newsletter list, advertising requests, contact messages, chat-bot logs.**

Reset admin anytime: `python manage.py create_admin`.

## 5. Customer accounts

Customers **create an account first** at `/accounts/register/`, entering:

- **Full name**
- **Phone number**
- **Existing email address** (valid email)
- **Password: 5–8 characters, numbers only** (e.g. `12345`, `12345678`), confirmed twice

Then log in at `/accounts/login/`. Shopping cart & checkout require a logged-in customer.

---

## 6. Features

### Shopping (no JS)
- 5 product categories, product grid, product pages with **full product descriptions**, search, related products
- **Server-side session cart**: add / update / remove / clear, no JavaScript
- **Checkout**: name, phone, email, address, city, notes; **pay on delivery, mobile money (MTN MoMo / Airtel Money), bank transfer**; **promo codes**
- Order confirmation, order history, stock reduction, admin order management

### **All advertising + all marketing**
- **Pop-up notifications (5)** — pure CSS, no JS, **always appear after 2 minutes, one every 2 minutes, cycling** (`@keyframes popNotif`, 10-min cycle, infinite)
- **Pop-up ads (5)** — pure CSS, no JS, **always appear after 5 minutes, one every 5 minutes, cycling** (`@keyframes popAd`, 25-min cycle, infinite); **all advertising Good Will Hardware**
- Announcement top bar, hero ads, sidebar ads, mid-page ads, admin-managed **banners**
- **One video advert** (MP4 + GIF + poster), shared on **WhatsApp, Telegram, Instagram, TikTok, YouTube, Facebook, X** (`/advert/`)
- **Social-media kit** (`/marketing/`, `/social/`): download video + logo, ready caption, hashtags, share links
- **Email marketing**: newsletter signup + admin subscriber list
- **Promo codes / discounts / sales** + **"Advertise with us"** form (`/advertise/`) for every form of advertising
- **Paid partnerships**, in-store advertising, SMS/call marketing notes
- SEO `<meta>`, Open Graph, Twitter card, share buttons, `keywords`
- **Calls** (`tel:`) and **WhatsApp/Telegram** on **0764176632 / 0743646057**

### Chat bot (no JavaScript)
Server-rendered chat at **`/chat/`**: plain HTML form, Django replies in Python, persisted history, suggested questions. Answers about hardware, prices, ordering, payment, delivery, location, hours, social media; human WhatsApp fallback. Chat launcher button on every page. Admin sees chat logs.

---

## 7. The five product categories + images

You will provide **five categories of products and the images for each product in every category**.

A complete provisional catalog (5 hardware categories + sample products with placeholder images) is seeded so the site runs immediately. **Replace it**:

**Option A — Admin (no code):** `/admin/` → Categories / Products → edit name, description, price, stock, upload image or paste image URL. (Remove provisional products.)

**Option B — Edit seed:** update `CATEGORIES` / `PRODUCTS` in `shop/management/commands/seed.py`, put real images in `shop/static/shop/img/products/`, re-run `python manage.py seed`.

**Image requirements:** any web image (JPG/PNG/WebP/SVG); uploaded via admin (`media/`) or static; or external URL in `image_url`. Placeholders: `shop/static/shop/img/products/placeholder.svg`.

Once you provide your five categories + product images, they slot straight in. **Product descriptions** are editable per product (admin or seed).

---

## 8. Deploy to Vercel

1. Push this folder to a Git repo.
2. **New Project → import repo.** Framework: **Other** (Python is auto-detected; `vercel.json` + `api/index.py` are provided).
3. **Environment variables:**
   - `DATABASE_URL` = your online PostgreSQL connection string (**required on Vercel**)
   - `DJANGO_SECRET_KEY` = a long random string
   - `DJANGO_ALLOWED_HOSTS` = `.vercel.app,yourdomain.com`
   - `DJANGO_CSRF_TRUSTED_ORIGINS` = `https://your-project.vercel.app,https://yourdomain.com`
   - `DJANGO_DEBUG=false`
4. Build runs `python manage.py collectstatic --noinput && python manage.py migrate --noinput`.
5. One-time seed against your online DB (locally, with `DATABASE_URL`, or via a `python manage.py seed` shell):
   `python manage.py migrate && python manage.py seed`
6. Deploy. Customer pages use **no JavaScript**; static CSS/images/video served via **WhiteNoise**.

### Vercel notes
- **Serverless + online DB**: persistent data is in PostgreSQL (`DATABASE_URL`), not the local FS.
- **Media**: uploaded images on Vercel are ephemeral; use cloud storage or `image_url`. Static product images in `shop/static/` are safe.
- `requirements.txt` pins `Django`, `psycopg[binary]`, `Pillow`, `whitenoise`.
- Entry: `api/index.py` exposes WSGI `app`; `vercel.json` routes all traffic.

### Other hosts (Render / Railway / Fly)
`gunicorn goodwill.wsgi`, set `DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, run `collectstatic`, serve `staticfiles/` (WhiteNoise).

---

## 9. Social media + advertising assets

The one video advert and logo are ready to upload natively to **WhatsApp, Telegram, Instagram, TikTok, YouTube, Facebook, X** (and WhatsApp Status / Reels / Shorts):

- Video: `shop/static/shop/video/goodwill-advert.mp4`
- Animated GIF: `shop/static/shop/video/goodwill-advert.gif`
- Poster: `shop/static/shop/img/ads/advert-poster.png`
- Logo: `shop/static/shop/img/logo.svg` / `logo.png`
- Caption + hashtags on `/marketing/`. Contact on social: **0764176632 / 0743646057**.

This site provides the assets, share links and copy. **Creating actual accounts on external platforms and publishing there requires those platforms' own logins/API keys** (not embeddable in this codebase); use the downloadable video + caption to post, or connect each platform's API.

### Regenerate assets
`python -m pip install pillow imageio-ffmpeg && python tools/generate_assets.py`

---

## 10. Project structure

```
manage.py
requirements.txt            # runtime
requirements-dev.txt        # + imageio-ffmpeg (asset generation)
vercel.json                 # Vercel deploy
api/index.py                # Vercel WSGI entry
goodwill/                   # Django project: settings, urls, wsgi, asgi
shop/
  models.py                 # User, Category, Product, Order, OrderItem, PromoCode,
                            # Banner, NewsletterSubscriber, AdvertisingRequest,
                            # ContactMessage, ChatMessage
  forms.py                  # pure-HTML forms incl. numeric 5-8 digit passwords
  views.py                  # customer views
  admin_views.py            # custom pure-HTML admin (no JS)
  urls.py
  cart.py                   # session cart
  chatbot.py                # server-side chat bot
  context_processors.py     # site info + social + cart
  management/commands/seed.py, create_admin.py
  templates/shop/...        # pure HTML (no <script>)
  static/shop/css/style.css # all styling + pop-up animations
  static/shop/img/...       # logo, placeholders, ads
  static/shop/video/...     # one video advert (MP4/GIF/poster)
tools/generate_assets.py    # logo / images / video generator
tools/smoke_test.py         # smoke test
```

## 11. No JavaScript
No `<script>`, no inline event handlers, no `.js`. Pop-ups = **CSS keyframes**; chat = **server-side**; forms = **HTML POST + CSRF**; admin = **pure HTML**. Works with JavaScript disabled.

---

**Good Will Hardware** · Rwebikona, along Mbarara-Bushenyi Road, Mbarara City, Uganda · **0764176632 / 0743646057**

---

## 12. Power Tools (all images named, under Power Tools)

Run `python manage.py seed_power_tools`. Creates a **Power Tools** category; **every image is named** and stored under `shop/static/shop/img/products/power-tools/<name>.png`, referenced under Power Tools.

30 named power tools: cordless-drill, impact-driver, hammer-drill, rotary-hammer, demolition-hammer, angle-grinder, circular-saw, jigsaw, reciprocating-saw, chainsaw, belt-sander, orbital-sander, random-orbital-sander, vibration-sander, power-sander, bench-grinder, angle-drill, wall-chaser, core-drill, router, planer, multi-tool, rotary-tool, electric-screwdriver, nail-gun, heat-gun, cut-off-saw, concrete-saw, cordless-impact-wrench, power-drill.

Replace any generated image with a real photo keeping the same filename; no code change. Regenerate placeholders: `python tools/generate_power_tools.py`.
