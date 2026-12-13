import pytest

from fournil_sandbox.text import count_words, greet, slugify


def test_given_a_name_when_greeting_then_it_is_greeted() -> None:
    # given
    name = "Ada"

    # when
    greeting = greet(name)

    # then
    assert greeting == "Hello, Ada!"


def test_given_a_name_when_shouting_then_the_greeting_is_in_capitals() -> None:
    # given
    name = "Ada"

    # when
    greeting = greet(name, shout=True)

    # then
    assert greeting == "HELLO, ADA!"


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("Hello World", "hello-world"),
        ("  Crème brûlée, twice!  ", "creme-brulee-twice"),
        ("---", ""),
    ],
)
def test_given_a_title_when_slugifying_then_it_is_url_safe(
    title: str, expected: str
) -> None:
    # given: the title

    # when
    slug = slugify(title)

    # then
    assert slug == expected


@pytest.mark.parametrize(
    ("sentence", "expected"),
    [
        ("", 0),
        ("one", 1),
        ("  two\nwords ", 2),
    ],
)
def test_given_a_sentence_when_counting_then_it_returns_the_number_of_words(
    sentence: str, expected: int
) -> None:
    # given: the sentence

    # when
    words = count_words(sentence)

    # then
    assert words == expected
