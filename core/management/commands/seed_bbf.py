"""Load Bright Bangladesh Forum content into BBF Connect (English + বাংলা).

    python manage.py seed_bbf                 # first load (safe to run again: existing data is kept)
    python manage.py seed_bbf --no-download   # keep images as links to the old website
    python manage.py seed_bbf --images        # retry downloading images later
    python manage.py seed_bbf --roles         # only (re)create dashboard roles
"""
import os
import re
import ssl
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date

from django.contrib.auth.models import Group, Permission
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone

from alok.models import KnowledgeNote
from core.models import (FAQ, Album, CoreValue, Milestone, Page, Partner, Photo, Post, Program, Project,
                         Registration, SiteSettings, WorkArea)
from giving.models import DonationOption

from . import _bn_content as B
from . import _legacy_content as L
from . import _v3_content as V3
from . import _v4_content as V4

U = L.U
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                         "September", "October", "November", "December"], 1)}


def ended(label):
    """'December 2025' → True when that month is already over."""
    try:
        m, y = label.split()
        today = timezone.localdate()
        return (int(y), MONTHS[m]) < (today.year, today.month)
    except Exception:
        return False


def _fill(obj, **values):
    """Set fields that are still empty; never overwrite edits made in the dashboard."""
    changed = [k for k, v in values.items() if v and not getattr(obj, k, "")]
    for k in changed:
        setattr(obj, k, values[k])
    if changed:
        type(obj).objects.filter(pk=obj.pk).update(**{k: getattr(obj, k) for k in changed})
    return len(changed)


SIZE_RE = re.compile(r"-\d+x\d+(?=\.\w+$)")


def _ssl_context():
    try:
        import certifi  # macOS python.org builds lack system certificates
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


SSL_CTX = _ssl_context()


def fetch(url):
    """Download an image; try the full-size original first, then the given size."""
    candidates = []
    orig = SIZE_RE.sub("", url)
    if orig != url:
        candidates.append(orig)
    candidates.append(url)
    for u in candidates:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (BBF site importer)"})
            with urllib.request.urlopen(req, timeout=25, context=SSL_CTX) as r:
                data = r.read()
                if len(data) > 1500 and (r.headers.get("Content-Type", "").startswith("image")
                                         or data[:3] == b"\xff\xd8\xff" or data[:4] == b"\x89PNG"):
                    return data
        except Exception:
            continue
    return None


def create_roles():
    from dashboard.registry import BY_KEY, ROLES
    out = []
    for role, keys in ROLES.items():
        g, _ = Group.objects.get_or_create(name=role)
        perms = []
        for k in keys:
            m = BY_KEY[k].model._meta
            perms += list(Permission.objects.filter(content_type__app_label=m.app_label,
                                                    codename__in=[f"{a}_{m.model_name}" for a in ("view", "add", "change", "delete")]))
        g.permissions.set(perms)
        out.append(role)
    g, _ = Group.objects.get_or_create(name="Approver")
    g.permissions.set(Permission.objects.filter(content_type__app_label="dashboard", codename="can_publish"))
    out.append("Approver")
    return out


class Command(BaseCommand):
    help = "Load Bright Bangladesh Forum content (English + Bangla)."

    def add_arguments(self, parser):
        parser.add_argument("--no-download", action="store_true")
        parser.add_argument("--images", action="store_true")
        parser.add_argument("--roles", action="store_true")

    def handle(self, *args, **opts):
        if opts["images"]:
            return self.download_images()
        roles = create_roles()
        self.stdout.write(f"Dashboard roles ready: {', '.join(roles)}")
        if opts["roles"]:
            return
        created = self.load()  # imported posts are marked as already emailed, so no news emails go out
        if created:
            self.stdout.write(self.style.SUCCESS("Content loaded (English + বাংলা)."))
            if not opts["no_download"]:
                self.download_images()
        else:
            self.stdout.write("Content already loaded — kept as it is (only missing pieces were added).")

    # ------------------------------------------------------------------ load
    def load(self):
        first = not Project.objects.exists()
        s = SiteSettings.load()
        legacy = dict(L.SETTINGS)
        legacy["about"] = legacy.pop("about_short", "")
        legacy["donation_note"] = legacy.pop("donate_text", "")
        for k in ("email_alt", "meta_description"):
            legacy.pop(k, None)
        legacy.update({k: v for k, v in V4.HERO.items()})
        bn = dict(B.SETTINGS_BN)
        bn["about_bn"] = bn.pop("about_short_bn", "")
        bn["donation_note_bn"] = bn.pop("donate_text_bn", "")
        bn.pop("tagline_bn", None)
        bn.pop("hero_title_bn", None)
        _fill(s, **{k: v for k, v in {**legacy, **bn}.items() if hasattr(s, k)})

        programs = {}
        for i, (key, t, tb, icon, color, status, summ, summb, who, whob, body, bodyb, _theme) in enumerate(V4.PROGRAMS):
            p = Program.objects.filter(title=t).first()
            if not p:
                p = Program.objects.create(title=t, title_bn=tb, icon=icon, color=color, status=status, summary=summ,
                                           summary_bn=summb, who=who, who_bn=whob, body=body, body_bn=bodyb, order=i,
                                           slug=key if key != "children" else "child-rights")
            programs[key] = p

        if not CoreValue.objects.exists():
            for i, (t, txt) in enumerate(L.VALUES):
                v = B.VALUES_BN.get(t, ("", ""))
                CoreValue.objects.create(title=t, text=txt, title_bn=v[0], text_bn=v[1], order=i)
        if not Registration.objects.exists():
            for i, (a, n, d) in enumerate(L.REGISTRATIONS):
                v = B.REG_BN.get(n, ("", ""))
                Registration.objects.create(authority=a, number=n, date=d, authority_bn=v[0], date_bn=v[1], order=i)
        if not Milestone.objects.exists():
            for i, (y, t, txt) in enumerate(L.MILESTONES):
                v = B.MILESTONES_BN.get(t, ("", ""))
                Milestone.objects.create(year=y, title=t, text=txt, title_bn=v[0], text_bn=v[1], order=i)
            for j, (y, st, t, tb, txt, txtb) in enumerate(V4.MILESTONES_NEXT):
                Milestone.objects.create(year=y, status=st, title=t, title_bn=tb, text=txt, text_bn=txtb, order=50 + j)
        if not Partner.objects.exists():
            gov = {"Department of Youth Development", "Bureau of Non-Formal Education"}
            for i, (n, w, img, kind) in enumerate(L.PARTNERS):
                Partner.objects.create(name=n, name_bn=B.PARTNERS_BN.get(n, ""), website=w, image_url=U + img,
                                       kind="government" if n in gov else kind, order=i)

        if first:
            theme_prog = {row[12]: programs[row[0]] for row in V4.PROGRAMS if row[12]}
            for i, row in enumerate(L.PROJECTS):
                (title, short, status, theme, summary, start, end, sy, funder, loc, ben, cnt, img, objectives) = row
                done = status == "previous" or ended(end)
                verb = ("worked", "was supported by", "reached") if done else ("works", "is supported by", "aims to reach")
                body = (f"<p>{summary}</p><p>The project {verb[0]} in {loc}. It {verb[1]} {funder}, and {verb[2]} {ben}.</p>")
                p = Project(program=theme_prog.get(theme), title=title, short_name=short,
                            status="completed" if done else "ongoing",
                            main_group=V4.GROUP_OVERRIDE.get(short, V4.GROUP_BY_THEME.get(theme, "community")),
                            summary=summary, body=body, objectives=objectives, start_label=start, end_label=end,
                            start_year=sy, funder=funder, location=loc, beneficiaries=ben, beneficiary_count=cnt,
                            image_url=(U + img) if img else "", order=i, is_featured=not done or i < 5)
                if short:
                    p.slug = short.lower().replace(" ", "-")
                v = B.PROJECTS_BN.get(title)
                if v:
                    tb, sb, fb, lb, bb, ob = v
                    p.title_bn, p.summary_bn, p.funder_bn, p.location_bn, p.beneficiaries_bn, p.objectives_bn = tb, sb, fb, lb, bb, ob
                    p.body_bn = (f"<p>{sb}</p><p><strong>কর্মএলাকা:</strong> {lb}।<br><strong>অর্থায়নে:</strong> {fb}।"
                                 f"<br><strong>উপকারভোগী:</strong> {bb}।</p>")
                    p.start_label_bn, p.end_label_bn = B.bn_date_text(start), B.bn_date_text(end)
                p.save()
        for i, d in enumerate(V4.PROPOSED):
            if Project.objects.filter(slug=d["slug"]).exists():
                continue
            d = dict(d)
            prog = programs[d.pop("program")]
            Project.objects.create(program=prog, status="proposed", budget_is_indicative=True, accepts_donations=True,
                                   funder="Seeking funding partners", funder_bn="অর্থায়ন সহযোগী খোঁজা হচ্ছে",
                                   start_label="2027", start_year=2027, is_featured=True, order=200 + i,
                                   body=f"<p>{d['summary']}</p><p><strong>Status:</strong> proposed — seeking funding. The budget shown is indicative and will be finalised with partners.</p>",
                                   body_bn=f"<p>{d['summary_bn']}</p><p><strong>অবস্থা:</strong> প্রস্তাবিত — অর্থায়ন খোঁজা হচ্ছে। দেখানো বাজেট আনুমানিক; সহযোগীদের সাথে চূড়ান্ত করা হবে।</p>",
                                   **d)

        if not DonationOption.objects.exists():
            for i, (amt, t, tb, icon, key) in enumerate(V4.OPTIONS):
                DonationOption.objects.create(amount=amt, title=t, title_bn=tb, icon=icon,
                                              program=programs.get(key), order=i)

        if not WorkArea.objects.exists():
            for i, a in enumerate(V3.AREAS):
                lat, lng = V4.AREA_COORDS.get(a["name"], (None, None))
                WorkArea.objects.create(order=i, latitude=lat, longitude=lng, **a)
        if not FAQ.objects.exists():
            for i, (q, a, qb, ab) in enumerate(list(V3.FAQS) + V4.FAQS_EXTRA):
                FAQ.objects.create(question=q, answer=a, question_bn=qb, answer_bn=ab, order=i)
        for pg in V3.PAGES:
            if pg["slug"] in V4.SKIP_PAGES or Page.objects.filter(slug=pg["slug"]).exists():
                continue
            pg = dict(pg)
            pg["menu"] = V4.PAGE_MENU.get(pg.get("menu", ""), "")
            Page.objects.create(**pg)

        if not Post.objects.exists():
            projects = {p.short_name: p for p in Project.objects.exclude(short_name="")}
            link = {"ESO JAGI": "ESO JAGI", "SEED": "SEED", "Babu Barta": "BBS"}
            for (title, kind, _cat, when, _author, excerpt, body, img, slug) in L.POSTS:
                v = B.POSTS_BN.get(title, ("", "", ""))
                proj = next((projects.get(sn) for k, sn in link.items() if k in title), None)
                post = Post(title=title, kind=kind, excerpt=excerpt, body=body, title_bn=v[0], excerpt_bn=v[1],
                            body_bn=v[2], published=timezone.make_aware(when), image_url=(U + img) if img else "",
                            project=proj, email_subscribers=False, emailed_at=timezone.now(), place="Chattogram",
                            place_bn="চট্টগ্রাম")
                if slug:
                    post.slug = slug
                post.save()
        if not Album.objects.exists():
            for i, (t, d, dt, photos) in enumerate(L.ALBUMS):
                v = B.ALBUMS_BN.get(t, ("", ""))
                a = Album.objects.create(title=t, description=d, title_bn=v[0], description_bn=v[1], date=dt, order=i)
                for j, (img, cap) in enumerate(photos):
                    Photo.objects.create(album=a, image_url=U + img, caption=cap, caption_bn=B.CAPTIONS_BN.get(cap, ""), order=j)
        if not KnowledgeNote.objects.exists():
            KnowledgeNote.objects.create(
                title="How ALOK should handle money and personal questions",
                content="Never ask visitors for card numbers, PINs or passwords. For donation problems, ask for the Donation ID "
                        "and suggest the Track page or calling the office. For complaints, point to the Feedback page, where people "
                        "can stay anonymous. Do not promise funds, jobs or services on BBF's behalf.")
        return first

    # ------------------------------------------------------------------ images
    def download_images(self):
        from django.apps import apps
        targets = []
        for model in apps.get_models():
            if hasattr(model, "image_url") and hasattr(model, "image"):
                targets += list(model.objects.exclude(image_url="").filter(image=""))
        s = SiteSettings.load()
        self.stdout.write(f"Downloading {len(targets) + 1} images from the old website (this can take a minute)…")
        ok = 0
        with ThreadPoolExecutor(max_workers=8) as ex:
            for obj, data in ex.map(lambda o: (o, fetch(o.image_url)), targets):
                if data:
                    name = os.path.basename(SIZE_RE.sub("", obj.image_url.split("?")[0]))[:90] or "image.jpg"
                    obj.image.save(name, ContentFile(data), save=False)
                    type(obj).save(obj)
                    ok += 1
        if s.hero_image_url and not s.hero_image:
            data = fetch(s.hero_image_url)
            if data:
                s.hero_image.save("hero.jpg", ContentFile(data), save=True)
                ok += 1
        missing = len(targets) + 1 - ok
        self.stdout.write(self.style.SUCCESS(f"Saved {ok} images locally."))
        if missing:
            self.stdout.write(self.style.WARNING(
                f"{missing} images could not be downloaded; the site links to them on the old website instead. "
                "Retry any time with: python manage.py seed_bbf --images"))
