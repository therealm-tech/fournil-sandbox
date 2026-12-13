from typing import Annotated

import typer

from fournil_sandbox import text

app = typer.Typer(
    no_args_is_help=True,
    help="Small text utilities.",
)


@app.command()
def greet(
    name: str,
    shout: Annotated[
        bool,
        typer.Option(envvar="FOURNIL_SANDBOX_SHOUT", help="Greet in capitals."),
    ] = False,
) -> None:
    """Greet someone."""
    typer.echo(text.greet(name, shout=shout))


@app.command()
def slug(title: str) -> None:
    """Turn a title into a URL slug."""
    typer.echo(text.slugify(title))


@app.command()
def count(sentence: str) -> None:
    """Count the words of a sentence."""
    typer.echo(text.count_words(sentence))
