from django.db import models


class UserProductView(models.Model):
    """Track which products a user has viewed — feeds content-based recommendations."""
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='product_views')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE)
    view_count = models.PositiveIntegerField(default=1)
    last_viewed = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_product_views'
        unique_together = ('user', 'product')

    def __str__(self):
        return f'{self.user.email} viewed {self.product.name} ({self.view_count}x)'
