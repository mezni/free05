from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from agent_platform.config import get_settings
from agent_platform.identity.infrastructure.persistence import models as identity_models  # noqa: F401
from agent_platform.infrastructure.persistence.base import Base

config = context.config

if config.config_file_name is not None and Path(config.config_file_name).is_file():
    fileConfig(config.config_file_name)

settings = get_settings()

# Override URL for migration generation if needed
database_url = settings.database_url.get_secret_value()
# Use a sync URL for offline/migration generation
sync_url = database_url.replace("postgresql+asyncpg://", "sqlite://").replace("%", "%%")

config.set_main_option(
    "sqlalchemy.url",
    sync_url,
)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section()),
        prefix="sqlalchemy.",
        class_=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()
