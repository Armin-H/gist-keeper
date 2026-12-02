import os
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine, event
from sqlalchemy.engine.interfaces import DBAPIConnection


def database_path() -> Path:
    return Path(os.environ["LOCALAPPDATA"]) / "GistKeeper" / "gist-keeper.db"


def enable_foreign_keys(dbapi_connection: DBAPIConnection, _: object) -> None:
    # SQLite ignores foreign keys unless each connection turns them on.
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_db_engine(path: Path | None = None) -> Engine:
    path = path or database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{path}")
    event.listen(engine, "connect", enable_foreign_keys)
    return engine


def alembic_config(path: Path | None = None) -> Config:
    config = Config()
    config.set_main_option("script_location", str(Path(__file__).parent / "migrations"))
    config.attributes["path"] = path
    return config


def upgrade_db(path: Path | None = None) -> None:
    command.upgrade(alembic_config(path), "head")
