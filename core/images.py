"""Keep uploaded photos web-sized: max 2000px on the long side, recompressed JPEG."""
import io
import os

from django.core.files.base import ContentFile

MAX_PX = 2000
MAX_BYTES = 450 * 1024


def shrink_bytes(data, name):
    """Return (new_bytes, new_name) or (None, None) if nothing to do."""
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return None, None
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
    except Exception:
        return None, None
    if im.format == "GIF" or getattr(im, "is_animated", False):
        return None, None
    too_big = max(im.size) > MAX_PX or len(data) > MAX_BYTES
    if not too_big:
        return None, None
    im = ImageOps.exif_transpose(im)
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    im.thumbnail((MAX_PX, MAX_PX))
    out = io.BytesIO()
    base = os.path.splitext(os.path.basename(name))[0]
    if has_alpha:
        im.save(out, "PNG", optimize=True)
        new_name = base + ".png"
    else:
        im.convert("RGB").save(out, "JPEG", quality=82, optimize=True, progressive=True)
        new_name = base + ".jpg"
    if out.tell() >= len(data) and max(Image.open(io.BytesIO(data)).size) <= MAX_PX:
        return None, None
    return out.getvalue(), new_name


def optimize_field(field_file):
    """Optimize a not-yet-saved upload in place (used from model.save)."""
    if not field_file or getattr(field_file, "_committed", True):
        return
    f = field_file.file
    f.seek(0)
    data = f.read()
    new, name = shrink_bytes(data, field_file.name)
    if new:
        field_file.save(name, ContentFile(new), save=False)
    else:
        f.seek(0)
