from logging.config import fileConfig

from alembic import context
from gist_core.db import create_db_engine
from gist_core.models import Base

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = create_db_engine(config.attributes.get("path"))

    with connectable.connect() as connection:
        # Batch mode rebuilds tables by copy-and-drop, which foreign keys would
        # block. The pragma only takes effect outside a transaction, so commit.
        connection.exec_driver_sql("PRAGMA foreign_keys=OFF")
        connection.commit()

        context.configure(
            connection=connection, target_metadata=target_metadata, render_as_batch=True
        )

        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
