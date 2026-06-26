from rest_framework import serializers
from .models import Inventory, StockMovement


class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')
    is_low_stock = serializers.ReadOnlyField()
    is_out_of_stock = serializers.ReadOnlyField()

    class Meta:
        model = Inventory
        fields = (
            'id', 'product', 'product_name', 'quantity',
            'low_stock_threshold', 'is_low_stock', 'is_out_of_stock', 'updated_at'
        )
        read_only_fields = ('id', 'updated_at')


class StockMovementSerializer(serializers.ModelSerializer):
    created_by_email = serializers.ReadOnlyField(source='created_by.email')
    product_name = serializers.ReadOnlyField(source='inventory.product.name')

    class Meta:
        model = StockMovement
        fields = (
            'id', 'inventory', 'product_name', 'movement_type',
            'quantity', 'note', 'created_by_email', 'created_at'
        )
        read_only_fields = ('id', 'created_at', 'created_by_email')

    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)
