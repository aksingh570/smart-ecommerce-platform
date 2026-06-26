"""
Management command: python manage.py seed_data
Populates the database with sample categories, products, inventory, users, and orders.
"""
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.users.models import User
from apps.products.models import Category, Product
from apps.inventory.models import Inventory
from apps.orders.models import Order, OrderItem


CATEGORIES = [
    {'name': 'Electronics', 'description': 'Gadgets and devices'},
    {'name': 'Books', 'description': 'Fiction, non-fiction, textbooks'},
    {'name': 'Clothing', 'description': 'Apparel for all ages'},
    {'name': 'Home & Kitchen', 'description': 'Home essentials'},
    {'name': 'Sports', 'description': 'Sports equipment and accessories'},
]

PRODUCTS = [
    {'name': 'Wireless Headphones', 'category': 'Electronics', 'price': '89.99', 'tags': 'audio,wireless,bluetooth', 'stock': 50},
    {'name': 'Mechanical Keyboard', 'category': 'Electronics', 'price': '129.00', 'tags': 'keyboard,gaming,mechanical', 'stock': 30},
    {'name': '4K Monitor', 'category': 'Electronics', 'price': '399.99', 'tags': 'monitor,4k,display', 'stock': 20},
    {'name': 'USB-C Hub', 'category': 'Electronics', 'price': '45.00', 'tags': 'usb,hub,portable', 'stock': 100},
    {'name': 'Webcam HD', 'category': 'Electronics', 'price': '79.99', 'tags': 'webcam,hd,streaming', 'stock': 40},
    {'name': 'Clean Code', 'category': 'Books', 'price': '34.99', 'tags': 'programming,software,engineering', 'stock': 200},
    {'name': 'The Pragmatic Programmer', 'category': 'Books', 'price': '39.99', 'tags': 'programming,software,engineering', 'stock': 150},
    {'name': 'Python Crash Course', 'category': 'Books', 'price': '29.99', 'tags': 'python,programming,beginner', 'stock': 180},
    {'name': 'Running Shoes', 'category': 'Sports', 'price': '119.00', 'tags': 'shoes,running,fitness', 'stock': 60},
    {'name': 'Yoga Mat', 'category': 'Sports', 'price': '25.00', 'tags': 'yoga,fitness,exercise', 'stock': 90},
    {'name': 'Coffee Maker', 'category': 'Home & Kitchen', 'price': '59.99', 'tags': 'coffee,kitchen,appliance', 'stock': 45},
    {'name': 'Air Fryer', 'category': 'Home & Kitchen', 'price': '99.99', 'tags': 'cooking,kitchen,healthy', 'stock': 35},
]


class Command(BaseCommand):
    help = 'Seed the database with sample data for demonstration.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding categories...')
        categories = {}
        for cat_data in CATEGORIES:
            cat, _ = Category.objects.get_or_create(
                slug=slugify(cat_data['name']),
                defaults={'name': cat_data['name'], 'description': cat_data['description']}
            )
            categories[cat.name] = cat

        self.stdout.write('Seeding products and inventory...')
        products = {}
        for prod_data in PRODUCTS:
            cat = categories[prod_data['category']]
            slug = slugify(prod_data['name'])
            product, _ = Product.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': prod_data['name'],
                    'category': cat,
                    'description': f"High quality {prod_data['name'].lower()} for everyday use.",
                    'price': prod_data['price'],
                    'tags': prod_data['tags'],
                }
            )
            Inventory.objects.get_or_create(
                product=product,
                defaults={'quantity': prod_data['stock'], 'low_stock_threshold': 10}
            )
            products[product.name] = product

        self.stdout.write('Seeding users and orders...')
        demo_users = []
        for i in range(1, 4):
            user, created = User.objects.get_or_create(
                email=f'demo{i}@example.com',
                defaults={'username': f'demo{i}'}
            )
            if created:
                user.set_password('Demo@1234')
                user.save()
            demo_users.append(user)

        # Create sample orders to feed recommendations
        sample_orders = [
            (demo_users[0], ['Wireless Headphones', 'Mechanical Keyboard', 'Clean Code']),
            (demo_users[1], ['Wireless Headphones', '4K Monitor', 'The Pragmatic Programmer']),
            (demo_users[2], ['Running Shoes', 'Yoga Mat', 'Python Crash Course']),
        ]
        for user, product_names in sample_orders:
            if not Order.objects.filter(user=user).exists():
                total = sum(float(products[n].price) for n in product_names)
                order = Order.objects.create(
                    user=user, shipping_address='123 Demo Street', total_amount=total, status='DELIVERED'
                )
                for pname in product_names:
                    p = products[pname]
                    OrderItem.objects.create(order=order, product=p, quantity=1, unit_price=p.price)

        self.stdout.write(self.style.SUCCESS(
            f'\nSeeded: {len(CATEGORIES)} categories, {len(PRODUCTS)} products, '
            f'{len(demo_users)} demo users, {len(sample_orders)} orders.\n'
            'Demo login: demo1@example.com / Demo@1234'
        ))
