pass
A Point of Sale SaaS built with **Django 5 + PostgreSQL + StyleX**.
Each shop (tenant) pays **PKR 6,000 / month** and sees only its own data.

## What is in this delivery

| Area | Status |
|---|---|
| Project setup, settings from `.env`, security settings | Done |
| Multi-tenancy (tenant FK, tenant-scoped manager, middleware, 404 on foreign IDs) | Done |
| Custom User with roles (super_admin / owner / cashier), login by role redirect | Done |
| Subscription: Plan, Subscription, SubscriptionPayment, status rules, 402 blocking, renew page | Done |
| Bank-transfer proof upload (type + size validation, private storage) | Done |
| Catalog: Products (SKU/barcode unique per tenant, soft delete), Customers | Done (models, API, tests) |
| POS sale: transactional, `select_for_update`, stock movements, void restores stock | Done (service + API) |
| Cash sessions, cash movements, reconciliation formula | Done (service + test proving report = reconciliation) |
| Daily report (JSON + printable page) | Done |
| Public website (Home, About, Features, Services, Contact w/ AJAX + honeypot + rate limit) | Done |
| StyleX design tokens + components, single compiled hashed CSS | Done |
| Super admin: stats, tenants, approvals, contact messages | Done (core views) |
| Tests: tenancy isolation, permissions, sale/stock, reconciliation, subscription blocking | Done |

Roadmap (same pattern, add when you extend): product/customer edit screens, cashier management UI, PayFast-style gateway callbacks for JazzCash/EasyPaisa/card (the callback verifier is stubbed behind a setting so you can drop in real sandbox credentials), invoice PDF, CSV export, camera barcode UI.

## Folder structure

```
posaas/                 project settings & root urls
core/                   shared: JSON responses, base models, tenant manager, middleware, permissions
tenants/                Tenant model, tenant middleware helpers
accounts/               custom User, login/logout, role redirect
billing/                Plan, Subscription, SubscriptionPayment, renewal, blocking
catalog/                Product, Customer, product & customer APIs
sales/                  Sale, SaleItem, Payment, CashSession, CashMovement, POS service & API
inventory/              StockMovement, stock-in / adjustment service
reports/                Daily report service, JSON API, printable page
website/                Public marketing pages, contact form
superadmin/             Platform panel (stats, tenants, approvals, messages)
frontend/               StyleX source, Node build, JS fetch helper, POS JS
templates/              Django templates
docs/                   Beginner guides
```

## 1. Install prerequisites
1. **Python 3.12+**: https://www.python.org/downloads/
2. **PostgreSQL 15+**: https://www.postgresql.org/download/ — remember the password you set.
3. **Node.js 20+**: https://nodejs.org/

## 2. Create the virtual environment
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Create the database
```bash
psql -U postgres -c "CREATE DATABASE posaas;"
```

## 4. Configure `.env`
```bash
cp .env.example .env
```
Edit `.env`: set `SECRET_KEY`, and the `DATABASE_URL` (e.g. `postgres://postgres:yourpass@localhost:5432/posaas`). Never commit `.env`.

## 5. Build the StyleX CSS
```bash
cd frontend
npm install
npm run build        # one-off production build -> static/css/app.css
# npm run watch      # rebuild on save while developing
cd ..
```

## 6. Migrate, create super admin, load demo data
```bash
python manage.py migrate
python manage.py createsuperuser        # platform super admin
python manage.py collectstatic --noinput
python manage.py seed_demo              # demo tenant: owner, cashier, products
```
Demo logins: `owner@demo.pk / Demo@12345`, `cashier@demo.pk / Demo@12345`.

## 7. Run the server
```bash
python manage.py runserver
```
Open http://127.0.0.1:8000 — public site. Log in at `/accounts/login/`.

## 8. Run the tests
```bash
python manage.py test
```
Tests cover tenant isolation, role permissions (403), sale/stock transaction, reconciliation = report, and subscription blocking (402).

## 9. Payments in sandbox
Set `PAYMENT_SANDBOX=True` and the sandbox credentials in `.env`. The callback verifier (`billing/payments.py`) checks a shared-secret HMAC signature and the expected amount, and is idempotent on transaction ID. Bank transfer works without any gateway: the owner uploads proof, a super admin approves it in the platform panel.

## 10. Deploy (summary)
- Set `DEBUG=False`, a strong `SECRET_KEY`, `ALLOWED_HOSTS`, and `SECURE_*` flags (HTTPS).
- Run `gunicorn posaas.wsgi`, serve `/static/` via WhiteNoise (included) or your web server, and `/media/` is private.
- See `docs/DEPLOY.md`.

See `docs/GUIDE.md` for a beginner walkthrough of the architecture.