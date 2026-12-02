from sqlalchemy.orm import Session

from gist_core.models import Note
from gist_core.tags import get_or_create_tags, normalise_tags


def create_note(session: Session, content: str, tags: list[str] | None = None) -> Note:

    content = content.strip()

    if not content:
        raise ValueError("Note content must not be empty")

    tag_names = normalise_tags(tags or [])
    note = Note(content=content, tags=get_or_create_tags(session, tag_names))
    session.add(note)
    session.commit()
    return note
