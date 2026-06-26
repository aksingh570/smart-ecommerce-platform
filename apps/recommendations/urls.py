from django.urls import path
from .views import RecommendationView, TrackProductViewView

urlpatterns = [
    path('', RecommendationView.as_view(), name='recommendations'),
    path('track/<int:product_id>/', TrackProductViewView.as_view(), name='track-product-view'),
]
