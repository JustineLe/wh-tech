from logging.config import fileConfig
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import NullPool
from alembic import context
import asyncio
import sys
import logging
from pathlib import Path

# Ensure the project root is on sys.path so `from app...` imports succeed.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import settings and models (this populates Base.metadata with all model definitions).
from app.core.config import settings
from app.db.base import Base

config = context.config

# Configure logging.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

logger = logging.getLogger(__name__)


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode using SQL strings (no DB connection needed).
    
    This is used for autogenerate during local dev when DB is not running.
    """
    url = settings.database_url
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=False,
        is_sql_mode=True,
    )

    # Offline mode doesn't need to call run_migrations() — just emit SQL.
    # For autogenerate, we only need to generate the script, not execute it.
    # The script will be written to alembic/versions/ automatically.


async def run_migrations_online_async() -> None:
    """Run migrations in 'online' mode against a live async Postgres DB.
    
    This is used in containers or when a live DB is available.
    """
    connectable = create_async_engine(
        settings.database_url,
        poolclass=NullPool,
    )

    async with connectable.begin() as connection:
        await connection.run_sync(
            lambda sync_conn: context.configure(
                connection=sync_conn,
                target_metadata=target_metadata,
            )
        )
        await connection.run_sync(lambda sync_conn: context.run_migrations())

    await connectable.dispose()


def run_migrations_online() -> None:
    """Wrapper to run async migrations in a new event loop."""
    asyncio.run(run_migrations_online_async())


# Determine which mode to use based on Alembic context.
# In Docker, the database is accessible and we should use online mode.
# For local dev, fall back to offline if the DB is unreachable.
if context.is_offline_mode():
    logger.info("Running in offline mode (SQL-only, no DB connection needed)")
    run_migrations_offline()
else:
    logger.info("Running in online mode (live DB connection)")
    run_migrations_online()
