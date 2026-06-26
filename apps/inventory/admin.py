from django.contrib import admin
from .models import Inventory, StockMovement


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'low_stock_threshold', 'is_low_stock', 'updated_at')
    list_filter = ('updated_at',)
    search_fields = ('product__name',)
    readonly_fields = ('updated_at',)


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ('inventory', 'movement_type', 'quantity', 'created_by', 'created_at')
    list_filter = ('movement_type',)
    readonly_fields = ('created_at',)
