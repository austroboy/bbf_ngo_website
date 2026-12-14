# Bright Bangladesh Forum — Website (Django MVT)

A dynamic website for Bright Bangladesh Forum with a full content dashboard.
All content from the old site (brightbangladeshforum.org) is pre-loaded: 23 projects,
news, strategic areas, partners, registrations, contact details and photos.

## Run it (Mac)

```bash
cd ~/Downloads/bbf_website
bash run.sh
```

The first run creates a virtual environment, installs Django + Pillow, builds the database,
imports the old site's content, **downloads the images from the old website** into `media/`,
creates the dashboard account and opens the browser.

| What | Where |
|---|---|
| Website | http://127.0.0.1:8000/ |
| Dashboard | http://127.0.0.1:8000/dashboard/ |
| Django admin (users & permissions) | http://127.0.0.1:8000/admin/ |
| Login | `admin` / `bbf12345` — change it from Dashboard → Change password |

Next time, just run `bash run.sh` again (it skips anything already done, adds any missing Bangla text and compresses oversized photos).

If some images did not download (no internet on first run): `source .venv/bin/activate && python manage.py seed_bbf --images`

Reload the original content from scratch: `source .venv/bin/activate && python manage.py seed_bbf --reset`

## English / বাংলা

Every public page switches language with the **EN | বাং** button in the header (one click, remembered
for the visitor). Interface text is translated in `core/i18n_bn.py`. Every content item in the dashboard
has yellow **(বাংলা)** fields next to the English ones — if a Bangla field is empty, the English text is shown.
Dates and numbers turn into Bangla digits and month names automatically.

## What the dashboard manages

- **Content:** projects (ongoing / completed, with multi-photo upload), news & stories & events,
  news categories, jobs / internships / tenders (with PDF attachments), unlimited custom pages
  (each can be added to the About menu or footer).
- **Media:** photo albums (drag-and-drop many photos at once), YouTube videos.
- **Homepage & About:** highlights, impact numbers, strategic areas, voices, donors & partners,
  team & committee, core values, history timeline, legal registrations.
- **Inbox:** contact messages, volunteer applications, newsletter subscribers (CSV export).
- **Site settings:** name, hero text and image, vision, mission, address, phones, emails,
  map, social links, donation text, bank details.

## Menus and pages

The top menu has five dropdowns — **About, Our work, Get involved, Media, Resources** — plus Contact.
Any page you create in **Dashboard → Custom pages** can be placed in any of these dropdowns
with the *Show in menu* field (and given an icon). Pages can also be linked from the footer.

Dedicated pages: Impact, Where we work, Donors & partners, FAQ, Reports & publications,
Events, Field stories, Press releases — plus ready-made custom pages: Partner with us,
Internship programme, Transparency & accountability, Child safeguarding, Gender & inclusion,
Complaints & feedback, Privacy policy.

## Pages

Home · Who we are · What we do · Team & committee · Projects (filter by theme) · Project detail ·
News (filter by type / category, pagination) · Article · Gallery albums · Album with lightbox ·
Videos · Opportunities · Opportunity detail · Support / volunteer · Contact (with map) ·
Search · Custom pages · 404. Old WordPress URLs redirect to the new pages.

## Project structure

```
config/      settings and URLs
core/        site settings, homepage, about, contact, custom pages, seed command
projects/    projects + project photos
news/        posts and categories
gallery/     albums, photos, videos
careers/     jobs, internships, tenders
dashboard/   custom content dashboard (registry.py lists every managed model)
templates/   all HTML templates
static/      css, js, logo
```

To manage a new model from the dashboard, add one `Section(...)` line to `dashboard/registry.py`.

## Going live (production checklist)

1. Set environment variables: `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY=<long random string>`,
   `DJANGO_ALLOWED_HOSTS=brightbangladeshforum.org,www.brightbangladeshforum.org`
2. `python manage.py collectstatic`
3. Serve with gunicorn + nginx (nginx serves `/static/` and `/media/`), and use PostgreSQL or keep SQLite for a small site.
4. Change the admin password.

## Server deployment (AWS EC2, Ubuntu 24.04)
On a fresh Ubuntu server:
```bash
curl -fsSL https://raw.githubusercontent.com/austroboy/bbf_ngo_website/main/deploy/setup_server.sh | bash
```
Installs gunicorn + nginx, loads all content and images, sets a random admin password, daily backups to `/opt/bbfweb/backups`.
Later updates after `git push`: `bash /opt/bbfweb/deploy/update.sh`
