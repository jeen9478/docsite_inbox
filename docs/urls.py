from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('add/', views.document_add, name='add'),
    path('edit/<int:pk>/', views.document_edit, name='edit'),
    path('delete/<int:pk>/', views.document_delete, name='delete'),
    path('detail/<int:pk>/', views.document_detail, name='detail'),
    path('', views.home, name='home'),
    path('download/<str:doc_no>/', views.download_file, name='download_file'),
    path('inbox/', views.inbox, name='inbox'),
]