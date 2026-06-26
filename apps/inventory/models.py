from django.db import models
from django.core.validators import MinValueValidator


class Inventory(models.Model):
    product = models.OneToOneField(
        'products.Product', on_delete=models.CASCADE, related_name='inventory'
    )
    quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=10)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventory'
        verbose_name_plural = 'inventories'

    def __str__(self):
        return f'{self.product.name} — {self.quantity} units'

    @property
    def is_low_stock(self):
        return self.quantity <= self.low_stock_threshold

    @property
    def is_out_of_stock(self):
        return self.quantity == 0


class StockMovement(models.Model):
    MOVEMENT_TYPES = [
        ('IN', 'Stock In'),
        ('OUT', 'Stock Out'),
        ('ADJUST', 'Adjustment'),
    ]

    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name='movements')
    movement_type = models.CharField(max_length=10, choices=MOVEMENT_TYPES)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    note = models.CharField(max_length=255, blank=True)
    created_by = models.ForeignKey(
        'users.User', null=True, on_delete=models.SET_NULL, related_name='stock_movements'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'stock_movements'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.movement_type} {self.quantity} × {self.inventory.product.name}'

    def save(self, *args, **kwargs):
        if self.movement_type == 'IN':
            self.inventory.quantity += self.quantity
        elif self.movement_type == 'OUT':
            self.inventory.quantity = max(0, self.inventory.quantity - self.quantity)
        elif self.movement_type == 'ADJUST':
            self.inventory.quantity = self.quantity
        self.inventory.save()
        super().save(*args, **kwargs)
