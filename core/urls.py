from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('files/', views.file_list, name='file_list'),
    path('upload/', views.upload_file, name='upload_file'),
    path('download/<uuid:file_id>/', views.download_file, name='download_file'),
    path('delete/<uuid:file_id>/', views.delete_file, name='delete_file'),
    path('toggle-public/<uuid:file_id>/', views.toggle_public, name='toggle_public'),
    path('share/<uuid:share_token>/', views.shared_file, name='shared_file'),
    path('profile/', views.profile, name='profile'),
]
