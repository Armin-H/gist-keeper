def normalise_tag(name: str) -> str | None:
    words = name.lower().split()
    return "-".join(words) or None


def normalise_tags(names: list[str]) -> list[str]:
    normalised = (normalise_tag(name) for name in names)
    # dict.fromkeys drops duplicates but keeps the typed order.
    return list(dict.fromkeys(name for name in normalised if name))
