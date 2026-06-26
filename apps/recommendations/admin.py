from django.contrib import admin
from .models import UserProductView


@admin.register(UserProductView)
class UserProductViewAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'view_count', 'last_viewed')
    list_filter = ('last_viewed',)
    search_fields = ('user__email', 'product__name')
