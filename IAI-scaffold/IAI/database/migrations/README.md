# Migrations

This project is set up to use [Alembic](https://alembic.sqlalchemy.org/) for schema migrations.

Setup (run once):

```bash
pip install alembic
alembic init database/migrations
```

Then point `alembic.ini`'s `sqlalchemy.url` (or `env.py`) at `IAI_DATABASE_URL`,
and set `target_metadata = Base.metadata` in `env.py`, importing `Base` from
`database.models`.

Create a migration after changing a model:

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```
