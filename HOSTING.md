# Hosting Good Will Hardware on Vercel

The site is **pure HTML + CSS + Django + Python, no JavaScript**, and needs an **online PostgreSQL database**. Code in `E:\Good Will Hardware` is already Vercel-ready (`vercel.json`, `api/index.py`, `requirements.txt`, `STATIC` via WhiteNoise). Follow these steps.

---

## Step 0 — Prerequisites
- A **Git** account (GitHub/GitLab/Bitbucket) and **Git** installed.
- A **Vercel** account (vercel.com).
- **Python 3.14** locally (already used here).
- An **online PostgreSQL** database (free tier is fine).

---

## Step 1 — Create an ONLINE database (PostgreSQL)
Pick one (all work; `DATABASE_URL` output is what you need):

- **Supabase** (free): supabase.com → **New Project** → **Project Settings → Database → Connection string (URI)**. Use **Session pooler** or **Direct**. Copy `postgresql://user:password@host:port/db`.
- **Neon** (free): neon.tech → new project → copy `postgresql://...neon.tech/db?sslmode=require`.
- **Vercel Postgres**: Vercel dashboard → **Storage → Create → Postgres** → it injects `POSTGRES_URL`; copy it into `DATABASE_URL`.
- **Railway / Render**: provision PostgreSQL → copy `DATABASE_URL`.

**Requirement for TLS:** append `?sslmode=require` (auto-added for non-localhost if absent).

Keep this string safe — it's a secret.

---

## Step 2 — Populate the online database (one time, from YOUR machine)
Your real images are already copied into `shop/static/` and will be committed. Create the tables + seed + categorise **against the online DB** before/while deploying. On your PC, in `E:\Good Will Hardware`:

```powershell
$env:DATABASE_URL = "postgresql://USER:PASSWORD@HOST:PORT/DBNAME?sslmode=require"
python -m pip install -r requirements.txt
python -m django migrate                                                   # creates tables + admin
python -m django seed                                                      # optional provisional sample data
python -m django import_tgif "C:\Users\MUGISHA DERICK\Desktop\tgif"        # your 36 images + 5 categories
```
- **`migrate`** creates the schema AND the admin (data migration `0003`): **`hillarytaremwa7@gmail.com` / `Admin123`**.
- **`import_tgif`** copies your images into `shop/static/shop/img/products/...` (commit those!) and creates named products under **Roofings, Construction, Plumbing, Handtools, Safety tools** in the online DB.
- Local SQLite is ignored while `DATABASE_URL` is set. (On Vercel you can't run an interactive shell, so populate from your machine as above.)

---

## Step 3 — Put the code in a Git repo
```bash
git init
git add .
git commit -m "Good Will Hardware"
git remote add origin https://github.com/<you>/good-will-hardware.git
git push -u origin main
```
**Commit** `shop/static/...` (all copied product images, logo, **video advert** `goodwill-advert.mp4`, `whatsapp-video-2026-11-27.mp4`) and `shop/migrations/`. **Don't commit** secrets or `db.sqlite3`/`staticfiles/` (`.gitignore` already excludes them).

---

## Step 4 — Create the Vercel project
1. Vercel dashboard → **Add New → Project** → **Import** your repo.
2. **Framework Preset:** `Other`. **Root Directory:** `./`.
3. **Build/Output:** leave defaults — `vercel.json` already sets:
   - `builds`: `api/index.py` → `@vercel/python`
   - `buildCommand`: `python manage.py collectstatic --noinput && python manage.py migrate --noinput`
   - routes all traffic to the Django WSGI app
4. **Deploy** after adding environment variables (next step).

---

## Step 5 — Environment variables (Vercel → Settings → Environment Variables)
Add for **Production** (+ Preview if wanted):

| Key | Value |
|---|---|
| `DATABASE_URL` | your online PostgreSQL string `postgresql://...?sslmode=require` (**required**) |
| `DJANGO_SECRET_KEY` | long random string — generate: `python -c "import secrets;print(secrets.token_urlsafe(50))"` |
| `DJANGO_DEBUG` | `false` |
| `DJANGO_ALLOWED_HOSTS` | `.vercel.app,yourdomain.com` (include your project URL; `.vercel.app` covers `*.vercel.app`) |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://YOUR-PROJECT.vercel.app,https://yourdomain.com` |

> `VERCEL_URL` / `VERCEL_PROJECT_PRODUCTION_URL` are auto-added to CSRF trusted origins, and `*.vercel.app` is allowed. **HTTPS** is used; CSRF works once `DJANGO_CSRF_TRUSTED_ORIGINS` includes your final URL.

---

## Step 6 — Deploy
Trigger a deploy (push or **Redeploy**). On build it runs `collectstatic` + `migrate`. Serverless functions serve the Django app; static CSS/images/video are served by **WhiteNoise** from `staticfiles/`.

---

## Step 7 — Verify on your `*.vercel.app` URL
- `/` homepage + logo + announcement + pop-ups (CSS, no JS)
- `/category/roofings/`, `/category/construction/`, `/category/plumbing/`, `/category/handtools/`, `/category/safety-tools/` + named product images
- `/advert/` → `/static/shop/video/goodwill-advert.mp4` **video advert** (+ your WhatsApp video)
- `/chat/`, `/chatboard/`, `/marketing/`, `/promotions/`, `/social/`
- `/accounts/register/` (numeric **5–8 digit** password)
- `/admin/` → **`hillarytaremwa7@gmail.com` / `Admin123`** (then **change the admin password** in admin or `python manage.py create_admin --password ...`; re-running `migrate` resets it to `Admin123`)

---

## Step 8 — Custom domain (optional)
Vercel → **Settings → Domains** → add `yourdomain.com` → set DNS per Vercel → update `DJANGO_ALLOWED_HOSTS` + `DJANGO_CSRF_TRUSTED_ORIGINS` → redeploy.

---

## Important Vercel notes
- **No local disk / no SQLite.** Persistent data lives in your online PostgreSQL (`DATABASE_URL`). Sessions are DB-backed.
- **Static files** are rebuilt each deploy (`collectstatic` → `staticfiles/`, served by WhiteNoise). Named product images are committed under `shop/static/`, so they work.
- **Uploaded media on Vercel is ephemeral.** Images you add via `/admin/` won't persist. Either keep images as **committed static** (`shop/static/...`, our setup) or use cloud storage (**Supabase Storage / S3**) and store the URL in `image_url`. 
- **Serverless cold starts** + online DB → keep `CONN_MAX_AGE` default; use a **pooled** connection string (Supabase **Session pooler** / Neon pooler) if you see too many connections.
- **Payments** are recorded; mobile-money numbers are 0764176632/0743646057; no payment-gateway keys are wired. Add MTN MoMo/Airtel API later if desired.
- **No JavaScript** is required; everything works with JS disabled.

---

## Minimal checklist
1. Online PostgreSQL → `DATABASE_URL`.
2. `python manage.py migrate` + `seed` + `import_tgif ...` **against `DATABASE_URL`** locally.
3. `git push`.
4. Vercel import → set `DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `DJANGO_DEBUG=false`.
5. Deploy → verify `/`, `/admin/`, `/category/plumbing/`, `/advert/`.

**Good Will Hardware** · Rwebikona, along Mbarara-Bushenyi Road, Mbarara City, Uganda · 0764176632 / 0743646057
