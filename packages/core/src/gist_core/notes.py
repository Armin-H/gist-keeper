from sqlalchemy.orm import Session

from gist_core.models import Note


def create_note(session: Session, content: str) -> Note:

    content = content.strip()

    if not content:
        raise ValueError("Note content must not be empty")

    note = Note(content=content)
    session.add(note)
    session.commit()
    return note
