from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import User
from apps.products.models import Category, Product
from apps.inventory.models import Inventory
from apps.orders.models import Order, OrderItem


def make_user(n=1):
    return User.objects.create_user(
        username=f'user{n}', email=f'user{n}@example.com', password='Pass123!'
    )


def auth_header(client, email, password='Pass123!'):
    r = client.post(reverse('login'), {'email': email, 'password': password})
    return {'HTTP_AUTHORIZATION': f"Bearer {r.data['access']}"}


def create_product(name, category, price='10.00'):
    slug = name.lower().replace(' ', '-')
    p = Product.objects.create(name=name, slug=slug, description='Test', price=price, category=category)
    Inventory.objects.create(product=p, quantity=100)
    return p


def place_order(user, product, qty=1):
    order = Order.objects.create(user=user, shipping_address='Test', total_amount=product.price * qty)
    OrderItem.objects.create(order=order, product=product, quantity=qty, unit_price=product.price)
    return order


class PopularRecommendationTest(APITestCase):
    def setUp(self):
        cat = Category.objects.create(name='Tech', slug='tech')
        self.p1 = create_product('Alpha', cat)
        self.p2 = create_product('Beta', cat)
        user = make_user(1)
        place_order(user, self.p1, qty=5)
        place_order(user, self.p2, qty=2)

    def test_popular_strategy_unauthenticated(self):
        response = self.client.get(reverse('recommendations') + '?strategy=popular')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['strategy'], 'popular')
        names = [r['name'] for r in response.data['results']]
        self.assertEqual(names[0], 'Alpha')  # highest sold

    def test_popular_returns_results(self):
        response = self.client.get(reverse('recommendations') + '?strategy=popular&limit=1')
        self.assertEqual(len(response.data['results']), 1)


class CollaborativeRecommendationTest(APITestCase):
    def setUp(self):
        cat = Category.objects.create(name='Tech', slug='tech')
        self.p1 = create_product('Shared', cat)
        self.p2 = create_product('Unique', cat)
        self.user1 = make_user(1)
        self.user2 = make_user(2)
        # user1 and user2 both bought p1; user2 also bought p2
        place_order(self.user1, self.p1)
        place_order(self.user2, self.p1)
        place_order(self.user2, self.p2)

    def test_collaborative_recommends_co_bought_product(self):
        headers = auth_header(self.client, 'user1@example.com')
        response = self.client.get(reverse('recommendations') + '?strategy=collaborative', **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [r['name'] for r in response.data['results']]
        self.assertIn('Unique', names)

    def test_collaborative_requires_auth(self):
        response = self.client.get(reverse('recommendations') + '?strategy=collaborative')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ContentRecommendationTest(APITestCase):
    def setUp(self):
        cat = Category.objects.create(name='Tech', slug='tech')
        self.p1 = create_product('Laptop', cat)
        self.p1.tags = 'laptop,portable,work'
        self.p1.save()
        self.p2 = create_product('Tablet', cat)
        self.p2.tags = 'tablet,portable,home'
        self.p2.save()
        self.user = make_user(1)
        place_order(self.user, self.p1)

    def test_content_recommends_similar_category(self):
        headers = auth_header(self.client, 'user1@example.com')
        response = self.client.get(reverse('recommendations') + '?strategy=content', **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [r['name'] for r in response.data['results']]
        self.assertIn('Tablet', names)


class TrackViewTest(APITestCase):
    def setUp(self):
        cat = Category.objects.create(name='Tech', slug='tech')
        self.product = create_product('Camera', cat)
        self.user = make_user(1)
        self.headers = auth_header(self.client, 'user1@example.com')

    def test_track_product_view(self):
        response = self.client.post(
            reverse('track-product-view', kwargs={'product_id': self.product.id}), **self.headers
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['view_count'], 1)

    def test_repeated_view_increments_count(self):
        self.client.post(reverse('track-product-view', kwargs={'product_id': self.product.id}), **self.headers)
        response = self.client.post(
            reverse('track-product-view', kwargs={'product_id': self.product.id}), **self.headers
        )
        self.assertEqual(response.data['view_count'], 2)
