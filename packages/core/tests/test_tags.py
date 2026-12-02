import pytest
from gist_core.tags import normalise_tag, normalise_tags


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
