import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# Import settings and Base
from app.config.settings import settings
from app.config.database import Base

# Import all models so they are registered with Base.metadata
from app.models.voice_configuration import VoiceConfiguration  # noqa: F401
from app.models.speaker_profile import SpeakerProfile  # noqa: F401
from app.models.speaker_sample import SpeakerSample  # noqa: F401
from app.models.voice_interaction import VoiceInteraction  # noqa: F401
from app.models.voice_response import VoiceResponse  # noqa: F401
from app.models.voice_model import VoiceModel  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = settings.database_url.replace("mysql+aiomysql", "mysql+pymysql")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    # Use the async URL from settings
    alembic_config = config.get_section(config.config_ini_section, {})
    alembic_config["sqlalchemy.url"] = settings.database_url.replace("mysql+pymysql", "mysql+aiomysql")
    
    connectable = async_engine_from_config(
        alembic_config,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
