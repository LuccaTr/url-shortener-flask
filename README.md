# url-shortener-flask

A fullstack URL shortener built with **Python + Flask + SQLite**, with server-rendered
pages (Jinja) styled with **Tailwind CSS**.

| Home page | Statistics |
|---|---|
| ![Home](docs/home.png) | ![Stats](docs/stats.png) |

## Features

- Random short codes (`secrets`) or a custom alias
- `302` redirect with click counting
- Statistics page with clicks per day (last 7 days)
- URL validation (`http`/`https` only) and alias validation (with reserved words)
- JSON API to create and look up links
- Tests with pytest and CI on GitHub Actions
- Dockerfile running on Gunicorn

## Running

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
flask --app shortener run --debug
```

Open http://localhost:5000. The SQLite database is created automatically in `instance/`.

With Docker:

```bash
docker build -t url-shortener .
docker run -p 8000:8000 url-shortener
```

## API

```bash
# create a link
curl -X POST localhost:5000/api/links \
  -H "Content-Type: application/json" \
  -d '{"url": "https://docs.python.org", "alias": "py-docs"}'
# {"code": "py-docs", "short_url": "http://localhost:5000/py-docs", "url": "https://docs.python.org"}

# look up a link and its click count
curl localhost:5000/api/links/py-docs
```

| Method | Route | Description |
|---|---|---|
| `GET` | `/<code>` | Redirect to the original URL and count the click |
| `GET` | `/stats/<code>` | Statistics page |
| `POST` | `/api/links` | Create a link (`url`, optional `alias`) |
| `GET` | `/api/links/<code>` | Link data as JSON |

## CSS

The Tailwind CSS is already built into `shortener/static/app.css`, so you don't need Node
to run the project. To change the styles:

```bash
npm install
npm run watch:css
```

## Layout

```
shortener/
├── __init__.py    # app factory (create_app)
├── db.py          # per-request SQLite connection and schema
├── service.py     # rules: validation, code generation, clicks
├── routes.py      # HTML routes and JSON API
├── templates/     # Jinja + Tailwind
└── static/app.css # CSS built by Tailwind
tests/             # service and route tests (pytest)
```

## Tests

```bash
pytest
```
