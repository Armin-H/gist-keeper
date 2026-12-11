from pathlib import Path

import pytest
from gist_core.db import create_db_engine, database_path
from platformdirs import user_data_path
from sqlalchemy import text


def test_database_path_defaults_to_user_data_folder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("DB_PATH", raising=False)

    expected = user_data_path("GistKeeper", appauthor=False) / "gist-keeper.db"
    assert database_path() == expected


def test_database_path_uses_db_path_override(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    custom = tmp_path / "custom.db"
    monkeypatch.setenv("DB_PATH", str(custom))

    assert database_path() == custom


def test_engine_creates_missing_folder(tmp_path: Path) -> None:
    path = tmp_path / "GistKeeper" / "gist-keeper.db"

    engine = create_db_engine(path)
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    assert path.exists()
