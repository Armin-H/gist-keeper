from collections.abc import Iterator

import pytest
from gist_core.models import Base, Tag
from gist_core.tags import get_or_create_tags, normalise_tag, normalise_tags
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session


@pytest.fixture
def session() -> Iterator[Session]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("dbt", "dbt"),
        ("DBT", "dbt"),
        ("  dbt  ", "dbt"),
        ("Data Modelling", "data-modelling"),
        (" Data  \t Modelling ", "data-modelling"),
    ],
)
def test_normalise_tag(name: str, expected: str) -> None:
    assert normalise_tag(name) == expected


@pytest.mark.parametrize("name", ["", "   ", "\t"])
def test_blank_tag_normalises_to_none(name: str) -> None:
    assert normalise_tag(name) is None


def test_normalise_tags_drops_blanks_and_duplicates_in_order() -> None:
    assert normalise_tags(["SQL", "dbt", " ", "DBT", " dbt ", "sql"]) == [
        "sql",
        "dbt",
    ]


def test_normalise_tags_of_empty_list_is_empty() -> None:
    assert normalise_tags([]) == []


def tag_count(session: Session) -> int:
    return session.scalar(select(func.count()).select_from(Tag)) or 0


def test_get_or_create_tags_creates_new_tags(session: Session) -> None:
    tags = get_or_create_tags(session, ["dbt", "sql"])

    assert [tag.name for tag in tags] == ["dbt", "sql"]
    assert tag_count(session) == 2


def test_get_or_create_tags_reuses_existing_tags(session: Session) -> None:
    existing = Tag(name="dbt")
    session.add(existing)
    session.commit()

    tags = get_or_create_tags(session, ["sql", "dbt"])

    assert [tag.name for tag in tags] == ["sql", "dbt"]
    assert tags[1].id == existing.id
    assert tag_count(session) == 2


def test_get_or_create_tags_of_empty_list_is_empty(session: Session) -> None:
    assert get_or_create_tags(session, []) == []
    assert tag_count(session) == 0
