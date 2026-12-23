from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Comment, Video, extract_youtube_id


class VideoForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ["title", "description", "youtube_url", "video_file", "thumbnail"]
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}

    def clean(self):
        data = super().clean()
        url = data.get("youtube_url")
        file = data.get("video_file") or (self.instance.video_file if self.instance.pk else None)

        if not url and not file:
            raise forms.ValidationError("YouTube havolasini kiriting yoki video fayl yuklang.")
        if url and not extract_youtube_id(url):
            self.add_error("youtube_url", "Bu to'g'ri YouTube havolasiga o'xshamaydi.")

        upload = data.get("video_file")
        if upload and hasattr(upload, "size"):
            if upload.size > settings.MAX_VIDEO_MB * 1024 * 1024:
                self.add_error("video_file", f"Fayl {settings.MAX_VIDEO_MB} MB dan oshmasligi kerak.")
            if upload.name.rsplit(".", 1)[-1].lower() not in {"mp4", "webm", "mov", "m4v"}:
                self.add_error("video_file", "Faqat mp4, webm, mov yoki m4v formatlari mumkin.")
        return data


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        labels = {"text": ""}
        widgets = {
            "text": forms.Textarea(attrs={"rows": 3, "placeholder": "Fikringizni yozing..."})
        }


class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "password1", "password2"]
