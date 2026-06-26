from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.products.serializers import ProductListSerializer
from .engine import get_recommendations, popular_products
from .models import UserProductView
from .serializers import RecommendationSerializer


class RecommendationView(APIView):
    def get_permissions(self):
        strategy = self.request.query_params.get('strategy', 'collaborative')
        if strategy == 'popular':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get(self, request):
        param_serializer = RecommendationSerializer(data=request.query_params)
        param_serializer.is_valid(raise_exception=True)
        strategy = param_serializer.validated_data['strategy']
        limit = param_serializer.validated_data['limit']

        user = request.user if request.user.is_authenticated else None
        if strategy != 'popular' and user is None:
            return Response({'error': 'Authentication required for this strategy.'}, status=status.HTTP_401_UNAUTHORIZED)

        products = get_recommendations(user, strategy=strategy, limit=limit)
        # products may be a queryset or list
        data = ProductListSerializer(products, many=True, context={'request': request}).data
        return Response({'strategy': strategy, 'count': len(data), 'results': data})


class TrackProductViewView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, product_id):
        from apps.products.models import Product
        product = Product.objects.filter(id=product_id, is_active=True).first()
        if not product:
            return Response({'error': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)

        view, created = UserProductView.objects.get_or_create(user=request.user, product=product)
        if not created:
            view.view_count += 1
            view.save()

        return Response({'tracked': True, 'view_count': view.view_count})
