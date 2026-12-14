"""Shrink oversized images already in media/ (safe to run any time)."""
from django.apps import apps
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from core.images import shrink_bytes


class Command(BaseCommand):
    help = "Resize and recompress large uploaded images."

    def handle(self, *args, **opts):
        done = saved = 0
        for model in apps.get_models():
            fields = [f.name for f in model._meta.fields if f.get_internal_type() == "FileField" and f.__class__.__name__ == "ImageField"]
            if not fields:
                continue
            for obj in model.objects.all():
                for name in fields:
                    ff = getattr(obj, name)
                    if not ff:
                        continue
                    try:
                        with ff.open("rb") as fh:
                            data = fh.read()
                    except Exception:
                        continue
                    new, new_name = shrink_bytes(data, ff.name)
                    if not new:
                        continue
                    old = ff.name
                    ff.save(new_name, ContentFile(new), save=False)
                    model.objects.filter(pk=obj.pk).update(**{name: ff.name})
                    try:
                        ff.storage.delete(old)
                    except Exception:
                        pass
                    done += 1
                    saved += len(data) - len(new)
        if done:
            self.stdout.write(self.style.SUCCESS(f"Optimized {done} images, saved {saved // 1024 // 1024} MB."))
        else:
            self.stdout.write("Images already optimized.")
