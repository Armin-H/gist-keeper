from pathlib import Path

import pytest
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from gist_core.db import alembic_config, create_db_engine, upgrade_db
from gist_core.models import Base
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError


@pytest.fixture
def migrated_db(tmp_path: Path) -> Path:
    path = tmp_path / "gist-keeper.db"
    upgrade_db(path)
    return path


def test_migrated_schema_matches_models(migrated_db: Path) -> None:
    engine = create_db_engine(migrated_db)

    with engine.connect() as connection:
        diff = compare_metadata(MigrationContext.configure(connection), Base.metadata)

    assert diff == []


def test_migrations_downgrade_and_upgrade_again(migrated_db: Path) -> None:
    config = alembic_config(migrated_db)

    command.downgrade(config, "base")
    command.upgrade(config, "head")


def test_migrated_notes_reject_empty_content(migrated_db: Path) -> None:
    engine = create_db_engine(migrated_db)

    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO notes (id, content, created_at) "
                "VALUES ('1', '  ', '2026-01-01')"
            )
        )


def test_migrated_tags_reject_duplicate_name(migrated_db: Path) -> None:
    engine = create_db_engine(migrated_db)

    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO tags (id, name, created_at) "
                "VALUES ('1', 'dbt', '2026-01-01'), ('2', 'dbt', '2026-01-02')"
            )
        )


@pytest.mark.parametrize("name", ["", "DBT", " dbt", "data modelling"])
def test_migrated_tags_reject_unnormalised_name(migrated_db: Path, name: str) -> None:
    engine = create_db_engine(migrated_db)

    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO tags (id, name, created_at) "
                "VALUES ('1', :name, '2026-01-01')"
            ),
            {"name": name},
        )


def test_note_tags_reject_unknown_note_and_tag(migrated_db: Path) -> None:
    engine = create_db_engine(migrated_db)

    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(
            text("INSERT INTO note_tags (note_id, tag_id) VALUES ('1', '2')")
        )
