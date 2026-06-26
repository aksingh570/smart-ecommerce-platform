from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Inventory, StockMovement
from .serializers import InventorySerializer, StockMovementSerializer


class InventoryListView(generics.ListAPIView):
    queryset = Inventory.objects.select_related('product').all()
    serializer_class = InventorySerializer
    permission_classes = [permissions.IsAdminUser]


class InventoryDetailView(generics.RetrieveUpdateAPIView):
    queryset = Inventory.objects.all()
    serializer_class = InventorySerializer
    permission_classes = [permissions.IsAdminUser]


class LowStockAlertView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        # Use Django ORM to compare quantity against per-row threshold
        from django.db.models import F
        alerts = Inventory.objects.select_related('product').filter(quantity__lte=F('low_stock_threshold'))
        serializer = InventorySerializer(alerts, many=True)
        return Response({'count': alerts.count(), 'results': serializer.data})


class StockMovementListView(generics.ListCreateAPIView):
    serializer_class = StockMovementSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        qs = StockMovement.objects.select_related('inventory__product', 'created_by')
        inventory_id = self.request.query_params.get('inventory')
        if inventory_id:
            qs = qs.filter(inventory_id=inventory_id)
        return qs
