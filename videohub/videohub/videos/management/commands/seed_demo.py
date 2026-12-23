from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from videos.models import Video

SAMPLE_URL = "https://youtu.be/Aszpwz4KT8w"


class Command(BaseCommand):
    help = "Test uchun egasi (admin) va namuna videoni yaratadi"

    def handle(self, *args, **options):
        owner, created = User.objects.get_or_create(
            username="admin", defaults={"is_staff": True, "is_superuser": True}
        )
        if created:
            owner.set_password("admin12345")
            owner.save()
            self.stdout.write("Egasi yaratildi: admin / admin12345 (parolni almashtiring!)")

        video, made = Video.objects.get_or_create(
            youtube_url=SAMPLE_URL,
            defaults={
                "title": "Birinchi video",
                "description": "Sayt egasi joylagan namuna video.",
                "uploader": owner,
            },
        )
        self.stdout.write("Namuna video " + ("qo'shildi." if made else "allaqachon bor."))
