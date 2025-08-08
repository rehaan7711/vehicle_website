# Transport Business Website (Flask + MySQL)

Mobile-friendly booking website with admin panel. Flask, SQLAlchemy, Bootstrap. MySQL-ready (uses SQLite for local dev by default).

## Quickstart

```bash
cd transport_site
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt

# copy env and adjust
cp .env.example .env

# initialize DB (SQLite by default) using migrations
export FLASK_APP=wsgi.py
flask db init
flask db migrate -m "init"
flask db upgrade

# create an admin user
flask create-admin --email "$ADMIN_EMAIL" --name "$ADMIN_NAME"
# You'll be prompted for a password if ADMIN_PASSWORD is not set

# run the app
flask run --host 0.0.0.0 --port 8000
```

## Configure MySQL
Set `DATABASE_URL` in `.env` to your MySQL URI (PyMySQL driver):
```
DATABASE_URL=mysql+pymysql://user:password@host:3306/dbname
```
Then run migrations again:
```bash
flask db upgrade
```

## Project Structure
```
transport_site/
  app/
    __init__.py
    models.py
    routes/
      public.py
      admin.py
    templates/
      base.html
      home.html
      services.html
      booking.html
      booking_success.html
      contact.html
      admin/
        login.html
        bookings.html
    static/
      css/
        styles.css
  migrations/
  wsgi.py
  requirements.txt
  .env.example
  README.md
```

## Notes
- Default dev DB is SQLite (`app.db`). Use MySQL in production.
- Uses Bootstrap 5 CDN, lightweight HTML forms (no JS dependency required for core flows).
- Security: CSRF enabled, parameterized queries via SQLAlchemy, admin session auth.
- Extend easily: add fleet, testimonials, gallery, tracking.