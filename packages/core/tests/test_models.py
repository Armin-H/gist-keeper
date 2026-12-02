from collections.abc import Iterator

import pytest
from gist_core.models import Base, Note, Tag, note_tags
from sqlalchemy import create_engine, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


@pytest.fixture
def session() -> Iterator[Session]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_note_is_saved(session: Session) -> None:
    note = Note(content="AEST is UTC+10")
    session.add(note)
    session.commit()
    session.expire_all()

    saved = session.get(Note, note.id)

    assert saved is not None
    assert saved.content == "AEST is UTC+10"
    assert saved.created_at is not None
    assert saved.id.version == 7


@pytest.mark.parametrize("content", ["", "   "])
def test_empty_content_is_rejected(session: Session, content: str) -> None:
    session.add(Note(content=content))

    with pytest.raises(IntegrityError):
        session.commit()


def test_note_is_saved_with_tags(session: Session) -> None:
    note = Note(content="dbt models are SELECT statements", tags=[Tag(name="dbt")])
    session.add(note)
    session.commit()
    session.expire_all()

    saved = session.get(Note, note.id)

    assert saved is not None
    assert [tag.name for tag in saved.tags] == ["dbt"]
    assert saved.tags[0].notes == [saved]


def test_note_is_saved_with_multiple_tags(session: Session) -> None:
    note = Note(
        content="A CTE is a named subquery",
        tags=[Tag(name="sql"), Tag(name="dbt")],
    )
    session.add(note)
    session.commit()
    session.expire_all()

    saved = session.get(Note, note.id)

    assert saved is not None
    assert sorted(tag.name for tag in saved.tags) == ["dbt", "sql"]


def test_notes_share_a_tag(session: Session) -> None:
    dbt = Tag(name="dbt")
    session.add_all(
        [
            Note(content="dbt models are SELECT statements", tags=[dbt]),
            Note(content="dbt tests run with dbt test", tags=[dbt]),
        ]
    )
    session.commit()

    assert session.scalar(select(func.count()).select_from(Tag)) == 1
    assert session.scalar(select(func.count()).select_from(note_tags)) == 2


def test_duplicate_tag_name_is_rejected(session: Session) -> None:
    session.add_all([Tag(name="dbt"), Tag(name="dbt")])

    with pytest.raises(IntegrityError):
        session.commit()


@pytest.mark.parametrize("name", ["", "DBT", " dbt", "data modelling"])
def test_unnormalised_tag_name_is_rejected(session: Session, name: str) -> None:
    session.add(Tag(name=name))

    with pytest.raises(IntegrityError):
        session.commit()
