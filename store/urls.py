from django.urls import path
from . import views

urlpatterns = [
    path('', views.ProductListView.as_view(), name='index'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('product/<int:pk>/', views.ProductDetailView.as_view(), name='detail'),
    path('product/add/', views.ProductCreateView.as_view(), name='product_add'),
    path('product/edit/<int:pk>/', views.ProductUpdateView.as_view(), name='product_edit'),
    path('product/delete/<int:pk>/', views.ProductDeleteView.as_view(), name='product_delete'),
    path('product/fav/<int:pk>/', views.ToggleFavoriteView.as_view(), name='toggle_fav'),
    path('favorites/', views.FavoriteListView.as_view(), name='favorites'),
    path('buy/<int:pk>/', views.BuyProductView.as_view(), name='buy'),
]
