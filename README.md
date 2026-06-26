# Smart E-Commerce Recommendation & Inventory Platform

A full-stack Django REST API platform featuring smart product recommendations, real-time inventory tracking, and a complete e-commerce workflow.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 4.2, Django REST Framework 3.14 |
| Database | MySQL 8 |
| Auth | JWT via `djangorestframework-simplejwt` |
| Filtering | `django-filter` |
| CORS | `django-cors-headers` |

## Features

### Users
- Register / Login with JWT (access + refresh tokens)
- Profile management, password change

### Products
- Category hierarchy (parent/sub-categories)
- Full-text search, price range filter, category filter, ordering
- Product reviews with star ratings (1–5)
- Admin-only create/update/delete

### Inventory
- Per-product stock tracking with configurable low-stock threshold
- Stock movements: **IN / OUT / ADJUST** — auto-updates quantity
- Low-stock alert endpoint

### Orders
- Shopping cart (add, increment, remove items)
- Place order with atomic stock deduction + validation
- Order history and detail view
- Admin order status updates (PENDING → CONFIRMED → SHIPPED → DELIVERED)

### Smart Recommendations (3 strategies)
| Strategy | How it works |
|----------|--------------|
| `popular` | Top products by total units sold — works for anonymous users |
| `content` | Products in the same category/tags as the user's past purchases |
| `collaborative` | Items bought by co-buyers (users who share purchase history) |

## Project Structure

```
├── manage.py
├── requirements.txt
├── .env.example
├── smart_ecommerce/          # Django project (settings, root URLs, wsgi)
└── apps/
    ├── users/                # Custom user model, JWT auth
    ├── products/             # Category, Product, ProductReview
    │   └── management/commands/seed_data.py
    ├── inventory/            # Inventory, StockMovement
    ├── orders/               # Cart, CartItem, Order, OrderItem
    └── recommendations/      # Engine + UserProductView tracking
```

## Setup

### 1. Clone and install dependencies

```bash
git clone https://github.com/YOUR_USERNAME/smart-ecommerce-platform.git
cd smart-ecommerce-platform
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your MySQL credentials and a secret key
```

### 3. Create MySQL database

```sql
CREATE DATABASE smart_ecommerce CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. Run migrations and create superuser

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Seed sample data (optional)

```bash
python manage.py seed_data
# Creates 12 products, 5 categories, 3 demo users, sample orders
# Demo login: demo1@example.com / Demo@1234
```

### 6. Run the server

```bash
python manage.py runserver
```

## API Reference

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Create account |
| POST | `/api/auth/login/` | Login → access + refresh tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| GET/PATCH | `/api/auth/profile/` | View/update profile |
| POST | `/api/auth/change-password/` | Change password |

### Products
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products/` | List products (filterable, searchable) |
| POST | `/api/products/` | Create product (admin) |
| GET | `/api/products/<slug>/` | Product detail |
| PUT/PATCH | `/api/products/<slug>/` | Update product (admin) |
| DELETE | `/api/products/<slug>/` | Delete product (admin) |
| POST | `/api/products/<slug>/reviews/` | Submit review (auth) |
| GET/POST | `/api/products/categories/` | List / create categories |

**Query params for product list:**
- `search=keyword` — searches name, description, tags
- `min_price=10&max_price=100`
- `category=electronics` (slug)
- `ordering=price` or `-price`, `-created_at`

### Inventory (admin only)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/inventory/` | All inventory |
| GET | `/api/inventory/low-stock/` | Items at or below threshold |
| POST | `/api/inventory/movements/` | Record stock IN/OUT/ADJUST |

### Orders
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/orders/cart/` | View cart |
| POST | `/api/orders/cart/` | Add item to cart |
| DELETE | `/api/orders/cart/` | Remove item from cart |
| POST | `/api/orders/place/` | Place order (atomic) |
| GET | `/api/orders/` | Order history |
| GET | `/api/orders/<id>/` | Order detail |
| PATCH | `/api/orders/<id>/status/` | Update status (admin) |

### Recommendations
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/recommendations/?strategy=popular` | Top sellers (public) |
| GET | `/api/recommendations/?strategy=content` | Category/tag-based (auth) |
| GET | `/api/recommendations/?strategy=collaborative` | Co-buyer-based (auth) |
| POST | `/api/recommendations/track/<product_id>/` | Track product view |

**Additional params:** `limit=10` (1–50)

## Running Tests

```bash
python manage.py test apps
```

Individual app tests:
```bash
python manage.py test apps.users
python manage.py test apps.products
python manage.py test apps.inventory
python manage.py test apps.orders
python manage.py test apps.recommendations
```

## Admin Panel

Visit `http://localhost:8000/admin/` — all models are registered with sensible list views and filters.

## Architecture

This project follows Django's MVT pattern (equivalent to MVC):

- **Models** — `apps/*/models.py` define the data layer with full relational integrity
- **Views** (Controllers) — `apps/*/views.py` use DRF generic views and `APIView` for business logic
- **Serializers** — enforce input validation and output shaping at the API boundary
- **URLs** — each app owns its own URL config, mounted under the root router
- **Engine** — `apps/recommendations/engine.py` is a pure-Python service layer, decoupled from HTTP

## License

MIT
