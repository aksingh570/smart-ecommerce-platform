from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import User
from apps.products.models import Category, Product
from apps.inventory.models import Inventory
from .models import Cart, Order


def make_user(username='buyer', email='buyer@example.com'):
    return User.objects.create_user(username=username, email=email, password='BuyerPass123!')


def auth_header(client, email, password='BuyerPass123!'):
    r = client.post(reverse('login'), {'email': email, 'password': password})
    return {'HTTP_AUTHORIZATION': f"Bearer {r.data['access']}"}


class CartTest(APITestCase):
    def setUp(self):
        self.user = make_user()
        self.headers = auth_header(self.client, 'buyer@example.com')
        cat = Category.objects.create(name='Tech', slug='tech')
        self.product = Product.objects.create(
            name='Headphones', slug='headphones', description='Audio', price='79.99', category=cat
        )
        Inventory.objects.create(product=self.product, quantity=50)

    def test_get_empty_cart(self):
        response = self.client.get(reverse('cart'), **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['items']), 0)

    def test_add_to_cart(self):
        response = self.client.post(
            reverse('cart'), {'product_id': self.product.id, 'quantity': 2}, **self.headers
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['items']), 1)
        self.assertEqual(response.data['items'][0]['quantity'], 2)

    def test_add_same_product_increments_quantity(self):
        self.client.post(reverse('cart'), {'product_id': self.product.id, 'quantity': 1}, **self.headers)
        self.client.post(reverse('cart'), {'product_id': self.product.id, 'quantity': 3}, **self.headers)
        response = self.client.get(reverse('cart'), **self.headers)
        self.assertEqual(response.data['items'][0]['quantity'], 4)

    def test_remove_from_cart(self):
        self.client.post(reverse('cart'), {'product_id': self.product.id, 'quantity': 1}, **self.headers)
        response = self.client.delete(reverse('cart'), {'product_id': self.product.id}, **self.headers)
        self.assertEqual(len(response.data['items']), 0)


class PlaceOrderTest(APITestCase):
    def setUp(self):
        self.user = make_user()
        self.headers = auth_header(self.client, 'buyer@example.com')
        cat = Category.objects.create(name='Tech', slug='tech')
        self.product = Product.objects.create(
            name='Speaker', slug='speaker', description='Sound', price='49.99', category=cat
        )
        self.inventory = Inventory.objects.create(product=self.product, quantity=20)

    def test_place_order_success(self):
        self.client.post(reverse('cart'), {'product_id': self.product.id, 'quantity': 2}, **self.headers)
        response = self.client.post(
            reverse('place-order'), {'shipping_address': '123 Main St'}, **self.headers
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 1)
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity, 18)

    def test_place_order_empty_cart(self):
        response = self.client.post(
            reverse('place-order'), {'shipping_address': '123 Main St'}, **self.headers
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_place_order_insufficient_stock(self):
        self.inventory.quantity = 1
        self.inventory.save()
        self.client.post(reverse('cart'), {'product_id': self.product.id, 'quantity': 5}, **self.headers)
        response = self.client.post(
            reverse('place-order'), {'shipping_address': '123 Main St'}, **self.headers
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_order_history(self):
        self.client.post(reverse('cart'), {'product_id': self.product.id, 'quantity': 1}, **self.headers)
        self.client.post(reverse('place-order'), {'shipping_address': '456 Elm St'}, **self.headers)
        response = self.client.get(reverse('order-list'), **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
