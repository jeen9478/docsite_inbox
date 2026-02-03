from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', auth_views.LoginView.as_view(
        template_name='login.html'
    ), name='login'),
    path('documents/', views.document_list, name='document_list'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('add/', views.document_add, name='document_add'),
    path('edit/<str:pk>/', views.document_edit, name='edit'),
    path('delete/<str:pk>/', views.document_delete, name='delete'),
    path('detail/<str:pk>/', views.document_detail, name='detail'),
    path('download/<str:doc_no>/', views.download_file, name='download_file'),
    path('inbox/', views.inbox_dashboard, name='inbox_dashboard'),
    # path('director/', views.director_dashboard, name='director_dashboard'),
]