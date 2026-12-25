from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from agent_platform.config import Settings


def database_is_ready(settings: Settings) -> bool:
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 3},
    )

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return True

    except SQLAlchemyError:
        return False

    finally:
        engine.dispose()
