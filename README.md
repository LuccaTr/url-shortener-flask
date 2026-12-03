# url-shortener-flask

Encurtador de links fullstack feito com **Python + Flask + SQLite**, com páginas
renderizadas no servidor (Jinja) e estilizadas com **Tailwind CSS**.

| Página inicial | Estatísticas |
|---|---|
| ![Home](docs/home.png) | ![Stats](docs/stats.png) |

## Funcionalidades

- Gera códigos curtos aleatórios (`secrets`) ou aceita um apelido personalizado
- Redirecionamento `302` com contagem de cliques
- Página de estatísticas com cliques por dia (últimos 7 dias)
- Validação de URL (só `http`/`https`) e de apelido (com palavras reservadas)
- API JSON para criar e consultar links
- Testes com pytest e CI no GitHub Actions
- Dockerfile rodando com Gunicorn

## Como rodar

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
flask --app shortener run --debug
```

Acesse http://localhost:5000. O banco SQLite é criado automaticamente em `instance/`.

Com Docker:

```bash
docker build -t url-shortener .
docker run -p 8000:8000 url-shortener
```

## API

```bash
# criar link
curl -X POST localhost:5000/api/links \
  -H "Content-Type: application/json" \
  -d '{"url": "https://docs.python.org", "alias": "py-docs"}'
# {"code": "py-docs", "short_url": "http://localhost:5000/py-docs", "url": "https://docs.python.org"}

# consultar link e quantidade de cliques
curl localhost:5000/api/links/py-docs
```

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/<code>` | Redireciona para a URL original e conta o clique |
| `GET` | `/stats/<code>` | Página de estatísticas |
| `POST` | `/api/links` | Cria um link (`url`, `alias` opcional) |
| `GET` | `/api/links/<code>` | Dados do link em JSON |

## CSS

O CSS do Tailwind já está gerado em `shortener/static/app.css`, então não precisa de Node
para rodar o projeto. Para alterar os estilos:

```bash
npm install
npm run watch:css
```

## Estrutura

```
shortener/
├── __init__.py    # app factory (create_app)
├── db.py          # conexão SQLite por requisição e schema
├── service.py     # regras: validação, geração de código, cliques
├── routes.py      # rotas HTML e API JSON
├── templates/     # Jinja + Tailwind
└── static/app.css # CSS gerado pelo Tailwind
tests/             # testes de serviço e de rotas (pytest)
```

## Testes

```bash
pytest
```
