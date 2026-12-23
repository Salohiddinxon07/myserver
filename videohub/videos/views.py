from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import F, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import CommentForm, SignUpForm, VideoForm
from .models import Comment, Video


class OwnerOnlyMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Faqat sayt egasi (staff) video joylay, tahrirlay va o'chira oladi."""

    def test_func(self):
        return self.request.user.is_staff


class HomeView(ListView):
    model = Video
    template_name = "videos/home.html"
    context_object_name = "videos"
    paginate_by = 12

    def get_queryset(self):
        qs = Video.objects.select_related("uploader").prefetch_related("comments")
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "")
        return ctx


def video_detail(request, pk):
    video = get_object_or_404(Video, pk=pk)
    Video.objects.filter(pk=pk).update(views=F("views") + 1)
    video.refresh_from_db(fields=["views"])

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect(f"{reverse_lazy('login')}?next={request.path}")
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.video = video
            comment.author = request.user
            comment.save()
            messages.success(request, "Fikringiz qo'shildi.")
            return redirect(video)
    else:
        form = CommentForm()

    return render(
        request,
        "videos/detail.html",
        {"video": video, "comments": video.comments.select_related("author"), "form": form},
    )


class VideoCreateView(OwnerOnlyMixin, CreateView):
    model = Video
    form_class = VideoForm
    template_name = "videos/form.html"

    def form_valid(self, form):
        form.instance.uploader = self.request.user
        messages.success(self.request, "Video joylandi.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["heading"] = "Yangi video joylash"
        return ctx


class VideoUpdateView(OwnerOnlyMixin, UpdateView):
    model = Video
    form_class = VideoForm
    template_name = "videos/form.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["heading"] = "Videoni tahrirlash"
        return ctx


class VideoDeleteView(OwnerOnlyMixin, DeleteView):
    model = Video
    template_name = "videos/confirm_delete.html"
    success_url = reverse_lazy("home")


@login_required
@require_POST
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    # Fikrni muallifi yoki sayt egasi o'chira oladi
    if comment.author_id != request.user.id and not request.user.is_staff:
        return HttpResponseForbidden("Bu fikrni o'chirishga ruxsat yo'q.")
    video = comment.video
    comment.delete()
    messages.info(request, "Fikr o'chirildi.")
    return redirect(video)


def signup(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        messages.success(request, "Xush kelibsiz! Endi fikr qoldirishingiz mumkin.")
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})
