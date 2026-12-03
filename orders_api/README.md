# Orders API

Backend JSON API for creating and managing user orders, built with core Django and PostgreSQL.

## Stack

- Python 3.12
- Django
- PostgreSQL (`psycopg`)

## Local Setup

1. Create and activate a virtual environment:

python3 -m venv .venv
source .venv/bin/activate

2. Install dependencies:

pip install django "psycopg[binary]"

3. Create a PostgreSQL database named `orders_db` and update `DATABASES` in `config/settings.py` with your local credentials:

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "orders_db",
        "USER": "postgres",
        "PASSWORD": "your_password",
        "HOST": "localhost",
        "PORT": "5432",
    }
}

4. Run migrations and create a user to test authenticated endpoints:

python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser

5. Start the server:

python manage.py runserver

## API Endpoints

All endpoints require an authenticated session (`401` if unauthenticated). Orders are scoped to the logged-in user.

- `GET /api/orders/` — List orders for the current user. Supports `?status=pending|paid|shipped|cancelled`.
- `POST /api/orders/` — Create a new order.
- `GET /api/orders/<id>/` — Fetch a single order by ID (`404` if not found).
- `PATCH /api/orders/<id>/` — Update `status` or `quantity` on an existing order.
- `DELETE /api/orders/<id>/` — Delete an order.

### Example Request (`POST /api/orders/`)

{
  "item_name": "Notebook",
  "quantity": 2,
  "unit_price": "15.00"
}

## Running Tests

python manage.py test