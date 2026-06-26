from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import User
from apps.products.models import Category, Product
from .models import Inventory, StockMovement


def create_admin():
    return User.objects.create_superuser(
        username='admin', email='admin@example.com', password='AdminPass123!'
    )


def admin_token(client):
    r = client.post(reverse('login'), {'email': 'admin@example.com', 'password': 'AdminPass123!'})
    return {'HTTP_AUTHORIZATION': f"Bearer {r.data['access']}"}


class InventoryTest(APITestCase):
    def setUp(self):
        self.admin = create_admin()
        self.headers = admin_token(self.client)
        cat = Category.objects.create(name='Tech', slug='tech')
        self.product = Product.objects.create(
            name='Widget', slug='widget', description='A widget', price='50.00', category=cat
        )
        self.inventory = Inventory.objects.create(product=self.product, quantity=100, low_stock_threshold=10)

    def test_list_inventory(self):
        response = self.client.get(reverse('inventory-list'), **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_is_low_stock_false(self):
        self.assertFalse(self.inventory.is_low_stock)

    def test_is_low_stock_true(self):
        self.inventory.quantity = 5
        self.inventory.save()
        self.assertTrue(self.inventory.is_low_stock)

    def test_low_stock_alert_endpoint(self):
        self.inventory.quantity = 3
        self.inventory.save()
        response = self.client.get(reverse('low-stock-alert'), **self.headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_stock_movement_in(self):
        response = self.client.post(
            reverse('stock-movement-list'),
            {'inventory': self.inventory.id, 'movement_type': 'IN', 'quantity': 50, 'note': 'Restock'},
            **self.headers
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity, 150)

    def test_stock_movement_out(self):
        self.client.post(
            reverse('stock-movement-list'),
            {'inventory': self.inventory.id, 'movement_type': 'OUT', 'quantity': 30},
            **self.headers
        )
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity, 70)

    def test_stock_adjust(self):
        self.client.post(
            reverse('stock-movement-list'),
            {'inventory': self.inventory.id, 'movement_type': 'ADJUST', 'quantity': 25},
            **self.headers
        )
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity, 25)

    def test_anonymous_blocked(self):
        response = self.client.get(reverse('inventory-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
