from django.shortcuts import get_object_or_404, render

from .models import Album, Video


def gallery_home(request):
    albums = Album.objects.filter(is_published=True).prefetch_related("photos")
    return render(request, "gallery/index.html", {"albums": albums, "videos": Video.objects.filter(is_published=True)[:4]})


def album_detail(request, slug):
    album = get_object_or_404(Album, slug=slug, is_published=True)
    others = Album.objects.filter(is_published=True).exclude(pk=album.pk)[:3]
    return render(request, "gallery/album.html", {"album": album, "photos": album.photos.all(), "others": others})


def videos(request):
    return render(request, "gallery/videos.html", {"videos": Video.objects.filter(is_published=True)})
