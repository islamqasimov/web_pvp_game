from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_view, name='index'),
    path('choose/', views.choose_view, name='choose'),
    path('enemy/', views.enemy_view, name='enemy'),
    path('battle/', views.battle_view, name='battle'),
    path('attack/', views.attack_view, name='attack'),
    path('result/', views.result_view, name='result'),
]
