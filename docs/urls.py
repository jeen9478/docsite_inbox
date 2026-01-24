from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('add/', views.document_add, name='add'),
    path('edit/<int:pk>/', views.document_edit, name='edit'),
    path('delete/<int:pk>/', views.document_delete, name='delete'),
    path('detail/<int:pk>/', views.document_detail, name='detail'),
    path('', views.home, name='home'),
    path('download/<str:doc_no>/', views.download_file, name='download_file'),
]
