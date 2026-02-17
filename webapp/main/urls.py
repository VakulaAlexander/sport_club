from django.urls import path
from . import views

urlpatterns = [
    path('register', views.registerPage, name = 'register'),
    path('login', views.loginPage, name = 'login'),
    path('logout', views.logoutUser, name = 'logout'),

    path('', views.main, name = 'home'),
    path('groups', views.groups, name = 'groups'),
    path('trainers', views.trainers, name = 'trainers'),
    path('contacts', views.contacts, name = 'contacts'),
    path('news', views.news, name = 'news'),
    path('news/add/', views.add_news, name='add_news'),
    path('news/edit/<int:news_id>/', views.edit_news, name='edit_news'),
    path('news/delete/<int:news_id>/', views.delete_news, name='delete_news'),
    path('profile', views.profile, name = 'profile'),
    path('abonements', views.abonements, name = 'abonements'),
    path('abonements/buy/', views.buy_abonement, name='buy_abonement'),
]