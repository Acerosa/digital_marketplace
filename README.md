## Digital marketplace (Django)

### Overview
Digital marketplace is a small Django application that lets sellers upload digital products and accept payments via Stripe Checkout. Buyers can log in, purchase products, and download files once payment succeeds.

This codebase has been modernised with:
- Environment-based configuration (`python-dotenv`), no secrets in source control
- Class-based views, services layer, and domain methods for cohesion and testability
- Safer monetary handling using `Decimal`
- UK locale/timezone and currency/date formatting (GBP, dd/mm/yyyy)
- Basic i18n scaffolding and improved security defaults

### Tech stack
- Python 3.9+
- Django 3.2 LTS
- Stripe Python SDK

### Project structure
```
mysite/
  manage.py
  mysite/            # Django project (settings, urls, wsgi)
  myapp/             # Application (models, views, services, templates)
    services.py      # Payment and order orchestration (OOP services layer)
    templatetags/
      currency.py    # `gbp` template filter
    templates/myapp/ # UI templates
  uploads/           # User-uploaded files (media)
```

### Prerequisites
- Python 3.9 or newer installed
- Stripe test keys

### Quick start
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

# Create environment file (lives next to settings.py)
cp mysite/ENV.EXAMPLE mysite/.env

# Edit mysite/.env and set your Stripe keys
# STRIPE_SECRET_KEY=sk_test_...
# STRIPE_PUBLISHABLE_KEY=pk_test_...

# Apply database migrations
python mysite/manage.py migrate

# Create a superuser (optional, for admin)
python mysite/manage.py createsuperuser

# Run the dev server (defaults to http://127.0.0.1:8000)
python mysite/manage.py runserver
```

If port 8000 is in use, choose another: `python mysite/manage.py runserver 0.0.0.0:8001`.

### Configuration
Key settings are derived from environment variables in `mysite/.env`:
- `SECRET_KEY` (generated per environment)
- `DEBUG` (`True`/`False`)
- `ALLOWED_HOSTS` (comma-separated)
- `CSRF_TRUSTED_ORIGINS` (comma-separated)
- `STRIPE_SECRET_KEY`, `STRIPE_PUBLISHABLE_KEY`
- `STRIPE_CURRENCY` (defaults to `gbp`)

Media and static configuration:
- Media uploads: `MEDIA_URL=/media/`, `MEDIA_ROOT=mysite/uploads/`
- Static collect target: `STATIC_ROOT=staticfiles/`

### Internationalisation and locale (UK)
- `LANGUAGE_CODE = en-gb`
- `TIME_ZONE = Europe/London`
- `LocaleMiddleware` enabled
- `LOCALE_PATHS = [BASE_DIR / 'locale']`

Currency and dates in templates:
- Use `{{ value|gbp }}` to render amounts as `£1,234.56`
- Use `{{ date_obj|date:'d/m/Y' }}` or `{{ datetime_obj|date:'d/m/Y H:i' }}` for UK-style dates

### Payments (Stripe)
The payment flow uses Stripe Checkout. Relevant code:
- `myapp/services.py` (`PaymentService`, `OrderService`)
- `myapp/views.py` (class-based views orchestrating services)

On successful payment return, the app marks the order as paid and updates product sales via model domain methods.

### Admin
The Django admin is available at `/admin/` once a superuser is created.

### Development notes
- Run migrations whenever models change:
  ```bash
  python mysite/manage.py makemigrations
  python mysite/manage.py migrate
  ```
- Linting/tests are not configured by default. If desired, add `pytest`, `ruff`/`flake8`, and CI.

### Security
- Do not commit `.env`, `uploads/`, or `db.sqlite3`. The provided `.gitignore` already excludes them.
- In production, set `DEBUG=False`, configure `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, HTTPS, and secure cookies (`SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`).

### Troubleshooting
- Port in use: run the server on another port, e.g. `runserver 8001`.
- Missing Stripe keys: ensure `mysite/.env` contains valid test keys.

### Licence
This project is provided as-is; add your chosen licence here.


