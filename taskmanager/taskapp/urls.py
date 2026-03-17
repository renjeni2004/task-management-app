from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('kanban/', views.kanban_view, name='kanban'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/password/', views.change_password, name='change_password'),
    path('task/add/', views.add_task, name='add_task'),
    path('task/edit/<int:pk>/', views.edit_task, name='edit_task'),
    path('task/delete/<int:pk>/', views.delete_task, name='delete_task'),
    path('task/status/<int:pk>/', views.update_status, name='update_status'),
    path('category/add/', views.add_category, name='add_category'),
    path('category/delete/<int:pk>/', views.delete_category, name='delete_category'),
]
