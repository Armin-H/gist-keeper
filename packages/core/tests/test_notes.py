from collections.abc import Iterator

import pytest
from gist_core.models import Base, Note, Tag, note_tags
from gist_core.notes import create_note
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session


@pytest.fixture
def session() -> Iterator[Session]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_note_is_saved(session: Session) -> None:
    note = create_note(session, "AEST is UTC+10")
    session.expire_all()

    saved = session.get(Note, note.id)

    assert saved is not None
    assert saved.content == "AEST is UTC+10"
    assert saved.created_at is not None


def test_outer_whitespace_is_trimmed(session: Session) -> None:
    note = create_note(session, "\n  first line\n  second line \n\t")
    session.expire_all()

    saved = session.get(Note, note.id)

    assert saved is not None
    assert saved.content == "first line\n  second line"


@pytest.mark.parametrize("content", ["", "   ", "\n\t"])
def test_empty_content_is_rejected(session: Session, content: str) -> None:
    with pytest.raises(ValueError):
        create_note(session, content)

    assert session.query(Note).count() == 0


def test_note_is_saved_without_tags(session: Session) -> None:
    note = create_note(session, "AEST is UTC+10", tags=[])
    session.expire_all()

    saved = session.get(Note, note.id)

    assert saved is not None
    assert saved.tags == []


def test_note_is_saved_with_normalised_tags(session: Session) -> None:
    note = create_note(session, "A CTE is a named subquery", tags=[" SQL", "dbt "])
    session.expire_all()

    saved = session.get(Note, note.id)

    assert saved is not None
    assert sorted(tag.name for tag in saved.tags) == ["dbt", "sql"]


def test_duplicate_tags_are_linked_once(session: Session) -> None:
    note = create_note(session, "dbt models are SELECTs", tags=["dbt", "DBT", " dbt"])
    session.expire_all()

    saved = session.get(Note, note.id)

    assert saved is not None
    assert [tag.name for tag in saved.tags] == ["dbt"]


def test_notes_with_the_same_tag_share_one_tag_row(session: Session) -> None:
    create_note(session, "dbt models are SELECTs", tags=["dbt"])
    create_note(session, "dbt tests run with dbt test", tags=["DBT"])

    assert session.scalar(select(func.count()).select_from(Tag)) == 1
    assert session.scalar(select(func.count()).select_from(note_tags)) == 2


def test_empty_content_saves_no_tags(session: Session) -> None:
    with pytest.raises(ValueError):
        create_note(session, "  ", tags=["dbt"])

    assert session.scalar(select(func.count()).select_from(Tag)) == 0
