from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session

from gist_core.models import Tag


def normalise_tag(name: str) -> str | None:
    words = name.lower().split()
    return "-".join(words) or None


def normalise_tags(names: list[str]) -> list[str]:
    normalised = (normalise_tag(name) for name in names)
    # dict.fromkeys drops duplicates but keeps the typed order.
    return list(dict.fromkeys(name for name in normalised if name))


def get_or_create_tags(session: Session, names: list[str]) -> list[Tag]:
    if not names:
        return []

    # Upsert: the database skips names that already exist, so concurrent
    # writers can't create the same tag twice.
    session.execute(
        insert(Tag)
        .values([{"name": name} for name in names])
        .on_conflict_do_nothing(index_elements=["name"])
    )
    tags = session.scalars(select(Tag).where(Tag.name.in_(names)))
    by_name = {tag.name: tag for tag in tags}
    return [by_name[name] for name in names]
