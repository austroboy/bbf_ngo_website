# BBF Connect — Bright Bangladesh Forum website

**Trust. Transparency. Transformation.** A calm, bilingual (English / বাংলা) Django website for Bright Bangladesh Forum, Chattogram.

## What is inside

| Area | What it does |
|---|---|
| Home | Six big "What would you like to do?" tiles, impact numbers with their source, programs, quick-give box, voices, ongoing and proposed projects, fundraisers, transparency, news, ALOK, partners |
| Donate | Amount tiles with a purpose ("Towards …"), any amount, once or monthly, anonymous or with details, donor wall opt-in, message. Pays through **SSLCommerz** (bKash, Nagad, Rocket, Upay, cards, internet banking). A safe demo checkout runs until keys are added. |
| Donation tracking | Every gift gets a Donation ID (`BBF-YYMM-NNNNNN`), a receipt page and a 5-stage tracker (received → allocated → in use → reported → completed). Donors get an email at each stage change. |
| Fundraisers | Anyone can start one (medical, education, disaster, disability, climate…). It stays private until BBF staff verify it, then goes live with a progress bar. |
| Programs & projects | 7 programs incl. **Climate action & renewable energy** (new focus, clearly labelled). Projects: ongoing, completed, and proposed (seeking funding, indicative budgets), each with objectives, activities, results, updates timeline, gallery and funding gap. |
| Voices | Children, women, youth, persons with disabilities — consent required; public submissions are reviewed before publishing. |
| Transparency centre | Five plain-language answers, yearly income/spending, document room (public or on-request), registrations, policies, donor wall. |
| Impact & journey | Reach by program and group, live map (Leaflet + OpenStreetMap), "what we did / what's next" timeline. |
| Engage | Contact / partnership / proposal / CSR forms, volunteer, CV upload, feedback & complaints with a reference number (anonymous allowed), newsletter. |
| News emails | When a news post is published with "Email subscribers" ticked, it is emailed to every subscriber once (SMTP). Scheduled posts are sent by a cron job. |
| ALOK | AI assistant (Google Gemini free API) grounded only on BBF's own published data. Voice input and read-aloud. Works offline from the Q&A list when no key is set. |
| Accessibility | One-tap EN/বাংলা, text size A− A A+, "Listen" (read page aloud), big touch targets, mobile bottom bar with a centre Donate button. |
| Presentation | `/present/` — full-screen 10-slide deck for donor meetings, built live from the data. |
| Dashboard | `/dashboard/` — big-tile Easy Mode home, every content type, Bangla fields side by side, photo drag-and-drop, CSV export, roles (Communication, Program, Finance, HR, Safeguarding, Approver), drafts need an Approver to publish, activity log, Integrations page with test buttons. |

## Run on a Mac

```bash
cd bbf_connect
bash run.sh
```
Open http://127.0.0.1:8000 — dashboard at http://127.0.0.1:8000/dashboard/ (local login `admin` / `admin12345`). Stop with Ctrl + C; start again with `bash run.sh`.

Tests: `source .venv/bin/activate && python manage.py test`

## Server (AWS EC2, existing setup at /opt/bbfweb)

```bash
cd /opt/bbfweb && git pull && bash deploy/update.sh
```
The script backs up, installs, migrates, loads content and photos on the first run, creates the `admin` user (password printed at the end, stored in `.env` as `BBF_ADMIN_PASSWORD`), adds cron jobs (daily backup, scheduled news, monthly donor reminders) and restarts the site.

Fresh server: `REPO=https://github.com/<you>/<repo>.git bash deploy/setup_server.sh` (optional `DOMAIN=… EMAIL=…` for HTTPS).

## Keys (server `.env`, or Dashboard → Integrations)

```bash
nano /opt/bbfweb/.env
sudo systemctl restart bbfweb
```
- `GEMINI_API_KEY` — free from https://aistudio.google.com/apikey
- `SSLCOMMERZ_STORE_ID`, `SSLCOMMERZ_STORE_PASSWORD`, `SSLCOMMERZ_SANDBOX=1` (sandbox) → `0` when live
- `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`
- `SITE_URL` — e.g. `http://<server-ip>` now, `https://brightbangladeshforum.org` later (used in emails and payment callbacks)

## Honesty rules built in

No invented numbers, quotes, voices or finances. Impact numbers are summed from project records and show their source. Proposed projects and new programs are labelled. Budgets marked indicative show an asterisk. Real voices, team members and audited figures are added by staff from the dashboard.
