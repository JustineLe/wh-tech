# wh_tech

## Overview
This project is used for the WH Tech.


## Docker Usage

1. **Build and start services**
   ```sh
   docker compose up --build
   ```

2. **Generate a new Alembic migration (version) file in the container**
   ```sh
   docker compose exec web poetry run alembic revision --autogenerate -m "describe your change"
   ```

3. **Apply migrations in the container**
   ```sh
   docker compose exec web poetry run alembic upgrade head
   ```

4. **Check database tables**
   ```sh
   docker compose exec db psql -U db_admin -d fastapi_db -c "\dt"
   ```

## API Test
- Pytest command to run the unittest
    ```sh
    poetry run pytest tests/test_pool_api.py -v 2>&1 | Out-File test_output.txt; Get-Content test_output.txt | Select-Object -Last 100
    ```
---

## Environment Variables
- Configure in `.env` (see `app/core/config.py` for details)
- Example:
  ```env
  DATABASE_URL=postgresql+asyncpg://<user>:<password>@db/fastapi_db
  ```

---

## Alembic Migrations
- Migration scripts in `alembic/versions/`
- Async migration logic in `alembic/env.py`
- Use `Base` from `app/db/base.py` for models

---

## Conventions
- All DB access is async
- Routers in `app/api/v1/` expose a `router` variable
- Logging is set up before app instantiation
- Use Poetry for all dependency management

---

## Troubleshooting
- If migrations do not apply, check `alembic/env.py` for async config
- Ensure DB credentials in `.env` and `docker-compose.yml` match
- For dev tools (alembic, pytest), use Poetry's dev dependencies
