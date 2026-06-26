from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import User
from .models import Category, Product


def make_admin():
    return User.objects.create_superuser(
        username='admin', email='admin@example.com', password='AdminPass123!'
    )


def make_user():
    return User.objects.create_user(
        username='buyer', email='buyer@example.com', password='BuyerPass123!'
    )


def auth_header(client, email, password):
    r = client.post(reverse('login'), {'email': email, 'password': password})
    return {'HTTP_AUTHORIZATION': f"Bearer {r.data['access']}"}


class CategoryTest(APITestCase):
    def setUp(self):
        self.admin = make_admin()
        self.headers = auth_header(self.client, 'admin@example.com', 'AdminPass123!')

    def test_create_category(self):
        response = self.client.post(
            reverse('category-list'),
            {'name': 'Electronics', 'slug': 'electronics', 'description': 'Gadgets'},
            **self.headers
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Category.objects.count(), 1)

    def test_list_categories_public(self):
        Category.objects.create(name='Books', slug='books')
        response = self.client.get(reverse('category-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class ProductTest(APITestCase):
    def setUp(self):
        self.admin = make_admin()
        self.user = make_user()
        self.category = Category.objects.create(name='Electronics', slug='electronics')
        self.admin_headers = auth_header(self.client, 'admin@example.com', 'AdminPass123!')
        self.user_headers = auth_header(self.client, 'buyer@example.com', 'BuyerPass123!')

    def _create_product(self, name='Laptop', price='999.99'):
        return self.client.post(
            reverse('product-list'),
            {'name': name, 'slug': name.lower().replace(' ', '-'), 'description': 'Test',
             'price': price, 'category_id': self.category.id},
            **self.admin_headers
        )

    def test_admin_can_create_product(self):
        response = self._create_product()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_anonymous_can_list_products(self):
        self._create_product()
        response = self.client.get(reverse('product-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_filter_by_price(self):
        self._create_product('Budget Phone', '199.00')
        self._create_product('Laptop', '999.99')
        response = self.client.get(reverse('product-list') + '?max_price=500')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_search_by_name(self):
        self._create_product('Wireless Mouse')
        self._create_product('Keyboard')
        response = self.client.get(reverse('product-list') + '?search=mouse')
        self.assertEqual(response.data['count'], 1)

    def test_non_admin_cannot_create(self):
        response = self.client.post(
            reverse('product-list'),
            {'name': 'Hack', 'slug': 'hack', 'description': 'x', 'price': '1.00', 'category_id': self.category.id},
            **self.user_headers
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_submit_review(self):
        self._create_product()
        response = self.client.post(
            reverse('product-review', kwargs={'slug': 'laptop'}),
            {'rating': 5, 'comment': 'Great!'},
            **self.user_headers
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_duplicate_review_rejected(self):
        self._create_product()
        self.client.post(
            reverse('product-review', kwargs={'slug': 'laptop'}),
            {'rating': 5},
            **self.user_headers
        )
        response = self.client.post(
            reverse('product-review', kwargs={'slug': 'laptop'}),
            {'rating': 3},
            **self.user_headers
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
