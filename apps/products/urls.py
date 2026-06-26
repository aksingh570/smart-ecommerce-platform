from django.urls import path
from .views import CategoryListView, CategoryDetailView, ProductListView, ProductDetailView, ProductReviewView

urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('categories/<slug:slug>/', CategoryDetailView.as_view(), name='category-detail'),
    path('', ProductListView.as_view(), name='product-list'),
    path('<slug:slug>/', ProductDetailView.as_view(), name='product-detail'),
    path('<slug:slug>/reviews/', ProductReviewView.as_view(), name='product-review'),
]
