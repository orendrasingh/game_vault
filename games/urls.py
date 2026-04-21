from django.urls import path

from . import views

app_name = 'games'

urlpatterns = [
    path('', views.HomePageView.as_view(), name='home'),
    path('robots.txt', views.robots_txt, name='robots_txt'),
    path('games/<slug:slug>/', views.GameDetailView.as_view(), name='game_detail'),
    path('games/<slug:slug>/play/<int:version_id>/', views.play_game_version, name='play_version'),
    path('games/<slug:slug>/like/', views.like_game, name='like_game'),
    path('games/<slug:slug>/comment/', views.comment_game, name='comment_game'),
]
