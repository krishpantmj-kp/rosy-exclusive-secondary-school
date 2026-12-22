# Production Deployment Guide: Render + Supabase + Custom Domain

## 1. Supabase (PostgreSQL Database)
1. Create a project in [Supabase](https://supabase.com/).
2. Go to **Project Settings → Database → Connection string (URI)**.
   - For Render (persistent Gunicorn workers), use the **Session pooler** or **Direct connection** URI, e.g.:
     `postgresql://postgres.[project-ref]:[YOUR-PASSWORD]@aws-0-[region].pooler.supabase.com:5432/postgres`
3. Copy this URI — you will set it as `DATABASE_URL` in Render.
   - `config/settings.py` automatically enables `sslmode=require` when `DJANGO_ENV=production`.

## 2. Render (Web Service)
1. Push this repository to GitHub/GitLab.
2. In [Render](https://render.com/), click **New → Blueprint** (uses `render.yaml`) or **New → Web Service**.
   - **Build Command:** `./build.sh`
   - **Start Command:** `gunicorn config.wsgi:application --workers 3 --threads 2 --timeout 60 --bind 0.0.0.0:$PORT`
3. Set these **Environment Variables** in Render:
   - `DJANGO_ENV=production`
   - `DEBUG=False`
   - `SECRET_KEY=<generate-a-long-random-string>`
   - `DATABASE_URL=<your-supabase-postgres-uri>`
   - `CUSTOM_DOMAIN=<your-domain.com>` (e.g. `rosyschool.edu.np`)
   - `VAPID_PUBLIC_KEY=<from-.env>`
   - `VAPID_PRIVATE_KEY=<from-.env>`
   - `VAPID_ADMIN_EMAIL=mailto:admin@rosyschool.edu.np`

## 3. Custom Domain & SSL
1. In Render → **Settings → Custom Domains**, add your domain (e.g. `rosyschool.edu.np` and `www.rosyschool.edu.np`).
2. Add the DNS records Render provides (`CNAME` for `www`, `A`/`ALIAS` for apex) at your domain registrar.
3. Render automatically provisions Let's Encrypt SSL. `config/settings.py` automatically adds `CUSTOM_DOMAIN` and `www.<CUSTOM_DOMAIN>` to `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`, and enables HSTS + secure cookies when `DJANGO_ENV=production`.

## 4. First-Time Admin Setup
After the first deploy completes, open Render **Shell** and create your superuser:
```bash
python manage.py createsuperuser
```
Then sign in at `https://<your-domain>/admin/`.
