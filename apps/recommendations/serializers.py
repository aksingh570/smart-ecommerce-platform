from rest_framework import serializers
from apps.products.serializers import ProductListSerializer
from apps.products.models import Product


class RecommendationSerializer(serializers.Serializer):
    strategy = serializers.ChoiceField(
        choices=['popular', 'content', 'collaborative'],
        default='collaborative'
    )
    limit = serializers.IntegerField(min_value=1, max_value=50, default=10)
