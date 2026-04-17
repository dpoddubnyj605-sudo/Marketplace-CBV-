from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('product/<int:pk>/', views.detail, name='detail'),
    path('product/add/', views.product_upsert, name='product_add'),
    path('product/edit/<int:pk>/', views.product_upsert, name='product_edit'),
    path('product/delete/<int:pk>/', views.product_delete, name='product_delete'),
    path('product/fav/<int:pk>/', views.toggle_fav, name='toggle_fav'),
    path('favorites/', views.favorites_list, name='favorites'),
    path('buy/<int:pk>/', views.buy, name='buy'),
]
