# Todo App

A small, production-ready Flask todo application with authentication, persistent
storage, CSRF-protected forms, error handling, tests, and a container build.

## Features

- User registration, login, logout (Flask-Login, hashed passwords)
- Per-user todos: create, edit, toggle complete, delete, filter by status
- CSRF-protected forms (Flask-WTF)
- SQLAlchemy ORM + Flask-Migrate for schema migrations
- Application factory with `development` / `production` / `testing` configs
- Rotating file logs in production
- 404 / 403 / 500 error pages
- `/health` endpoint for liveness checks
- Tests with `pytest`
- Dockerfile + `docker-compose.yml` (Gunicorn + Postgres)

## Project layout

```
todo-app/
  app/
    __init__.py        # application factory
    config.py
    extensions.py
    models.py
    auth/              # register / login / logout
    todos/             # CRUD for todos
    main/              # index + health
    errors/            # 404/403/500 handlers
    templates/
    static/
  tests/
  wsgi.py              # gunicorn entrypoint
  requirements.txt
  requirements-dev.txt
  Dockerfile
  docker-compose.yml
```

## Quickstart (local)

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

cp .env.example .env
# edit .env — at minimum set a strong SECRET_KEY

# create tables (quickest)
flask --app wsgi.py init-db

# or, with migrations (recommended once schema evolves)
flask --app wsgi.py db init       # first time only
flask --app wsgi.py db migrate -m "initial"
flask --app wsgi.py db upgrade

# run
flask --app wsgi.py run --debug
```

Open http://127.0.0.1:5000. SQLite files land in `instance/todo.db` (Flask's
instance folder) by default.

## Environment variables

| Variable               | Purpose                                   |
|------------------------|-------------------------------------------|
| `SECRET_KEY`           | Flask signing key (REQUIRED in prod)      |
| `DATABASE_URL`         | SQLAlchemy URL (default: sqlite:///todo.db) |
| `FLASK_CONFIG`         | `development` / `production` / `testing`  |
| `SESSION_COOKIE_SECURE`| `1` (default) to require HTTPS cookies    |
| `LOG_DIR`              | Directory for rotating file logs          |

## Tests

```bash
pytest
pytest --cov=app
```

## Docker

```bash
docker compose up --build
```

The compose file starts Gunicorn and a Postgres 16 database. Visit
http://localhost:8000. Run migrations in the running container:

```bash
docker compose exec web flask --app wsgi.py db upgrade
```

## Production notes

- Set a long random `SECRET_KEY` (`python -c "import secrets;print(secrets.token_hex(32))"`).
- Serve over HTTPS and keep `SESSION_COOKIE_SECURE=1`.
- Use Postgres (or another managed DB) — not SQLite — for multi-worker deployments.
- Put Gunicorn behind a reverse proxy (nginx, Caddy) that terminates TLS.
- Rotate logs off the container filesystem (e.g., ship `logs/app.log` to your log aggregator, or log to stdout only).
