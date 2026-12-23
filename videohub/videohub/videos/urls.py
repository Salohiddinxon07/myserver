from django.urls import path

from . import views

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("video/<int:pk>/", views.video_detail, name="video_detail"),
    path("video/new/", views.VideoCreateView.as_view(), name="video_create"),
    path("video/<int:pk>/edit/", views.VideoUpdateView.as_view(), name="video_edit"),
    path("video/<int:pk>/delete/", views.VideoDeleteView.as_view(), name="video_delete"),
    path("comment/<int:pk>/delete/", views.comment_delete, name="comment_delete"),
    path("signup/", views.signup, name="signup"),
]
