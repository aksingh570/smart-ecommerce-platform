from django.urls import path
from .views import InventoryListView, InventoryDetailView, LowStockAlertView, StockMovementListView

urlpatterns = [
    path('', InventoryListView.as_view(), name='inventory-list'),
    path('<int:pk>/', InventoryDetailView.as_view(), name='inventory-detail'),
    path('low-stock/', LowStockAlertView.as_view(), name='low-stock-alert'),
    path('movements/', StockMovementListView.as_view(), name='stock-movement-list'),
]
