from django.urls import path
from .views import CartView, PlaceOrderView, OrderListView, OrderDetailView, OrderStatusUpdateView

urlpatterns = [
    path('cart/', CartView.as_view(), name='cart'),
    path('place/', PlaceOrderView.as_view(), name='place-order'),
    path('', OrderListView.as_view(), name='order-list'),
    path('<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('<int:pk>/status/', OrderStatusUpdateView.as_view(), name='order-status'),
]
