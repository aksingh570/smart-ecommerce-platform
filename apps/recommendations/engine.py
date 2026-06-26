"""
Recommendation engine with three strategies:
  1. Popularity-based  — top-selling products overall
  2. Content-based     — products sharing category/tags with what the user bought
  3. Collaborative     — products bought by users who bought what the current user bought
"""
from collections import Counter

from django.db.models import Sum

from apps.orders.models import OrderItem
from apps.products.models import Product


def popular_products(limit=10, exclude_ids=None):
    """Top products by total units sold."""
    exclude_ids = set(exclude_ids or [])
    counts = (
        OrderItem.objects
        .values('product_id')
        .annotate(total_sold=Sum('quantity'))
        .order_by('-total_sold')
    )
    ranked = [row['product_id'] for row in counts if row['product_id'] not in exclude_ids]
    return Product.objects.filter(id__in=ranked[:limit], is_active=True)


def content_based_recommendations(user, limit=10):
    """Products in the same categories and with overlapping tags as past purchases."""
    bought_ids = set(
        OrderItem.objects
        .filter(order__user=user)
        .values_list('product_id', flat=True)
    )
    if not bought_ids:
        return popular_products(limit)

    bought_products = Product.objects.filter(id__in=bought_ids).select_related('category')
    category_ids = {p.category_id for p in bought_products}
    tag_words = set()
    for p in bought_products:
        tag_words.update(p.tag_list())

    candidates = (
        Product.objects
        .filter(is_active=True, category_id__in=category_ids)
        .exclude(id__in=bought_ids)
        .select_related('category')
    )

    # Score by tag overlap
    def score(product):
        overlap = len(set(product.tag_list()) & tag_words)
        return overlap

    scored = sorted(candidates, key=score, reverse=True)
    return scored[:limit]


def collaborative_recommendations(user, limit=10):
    """
    Item-based collaborative filtering:
    Find users who bought the same products, then recommend what those
    users also bought that the current user hasn't purchased yet.
    """
    my_product_ids = set(
        OrderItem.objects
        .filter(order__user=user)
        .values_list('product_id', flat=True)
    )
    if not my_product_ids:
        return popular_products(limit)

    # Find co-buyers
    co_buyer_ids = (
        OrderItem.objects
        .filter(product_id__in=my_product_ids)
        .exclude(order__user=user)
        .values_list('order__user_id', flat=True)
        .distinct()
    )

    # Count how many co-buyers also bought each product
    co_bought = (
        OrderItem.objects
        .filter(order__user_id__in=co_buyer_ids)
        .exclude(product_id__in=my_product_ids)
        .values_list('product_id', flat=True)
    )

    freq = Counter(co_bought)
    ranked_ids = [pid for pid, _ in freq.most_common(limit)]
    if not ranked_ids:
        return popular_products(limit, exclude_ids=my_product_ids)

    products = {p.id: p for p in Product.objects.filter(id__in=ranked_ids, is_active=True)}
    return [products[pid] for pid in ranked_ids if pid in products]


def get_recommendations(user, strategy='collaborative', limit=10):
    """Dispatch to the correct strategy."""
    strategies = {
        'popular': lambda: popular_products(limit),
        'content': lambda: content_based_recommendations(user, limit),
        'collaborative': lambda: collaborative_recommendations(user, limit),
    }
    fn = strategies.get(strategy, strategies['collaborative'])
    return fn()
