import re

from django.conf import settings
from django.db import models
from django.urls import reverse

YOUTUBE_RE = re.compile(
    r"(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|embed/|shorts/|live/))([A-Za-z0-9_-]{11})"
)


def extract_youtube_id(url: str):
    match = YOUTUBE_RE.search(url or "")
    return match.group(1) if match else None


class Video(models.Model):
    title = models.CharField("Sarlavha", max_length=200)
    description = models.TextField("Tavsif", blank=True)
    youtube_url = models.URLField("YouTube havolasi", blank=True)
    video_file = models.FileField("Video fayl", upload_to="videos/", blank=True)
    thumbnail = models.ImageField("Muqova", upload_to="thumbs/", blank=True)
    uploader = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="videos"
    )
    views = models.PositiveIntegerField("Ko'rishlar", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Video"
        verbose_name_plural = "Videolar"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("video_detail", args=[self.pk])

    @property
    def youtube_id(self):
        return extract_youtube_id(self.youtube_url)

    @property
    def embed_url(self):
        vid = self.youtube_id
        return f"https://www.youtube-nocookie.com/embed/{vid}" if vid else ""

    @property
    def thumb_url(self):
        if self.thumbnail:
            return self.thumbnail.url
        if self.youtube_id:
            return f"https://img.youtube.com/vi/{self.youtube_id}/hqdefault.jpg"
        return ""


class Comment(models.Model):
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField("Fikr", max_length=1500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Fikr"
        verbose_name_plural = "Fikrlar"

    def __str__(self):
        return f"{self.author} → {self.video}"
