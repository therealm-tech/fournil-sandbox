import pytest
from typer.testing import CliRunner

from fournil_sandbox.cli import app

runner = CliRunner()


@pytest.mark.parametrize(
    ("args", "output"),
    [
        (["greet", "Ada"], "Hello, Ada!\n"),
        (["greet", "Ada", "--shout"], "HELLO, ADA!\n"),
        (["slug", "Hello World"], "hello-world\n"),
        (["count", "one two three"], "3\n"),
    ],
)
def test_given_arguments_when_running_a_command_then_it_prints_the_result(
    args: list[str], output: str
) -> None:
    # given: the arguments

    # when
    result = runner.invoke(app, args)

    # then
    assert result.exit_code == 0
    assert result.output == output


def test_given_shout_in_the_environment_when_greeting_then_it_shouts() -> None:
    # given
    env = {"FOURNIL_SANDBOX_SHOUT": "1"}

    # when
    result = runner.invoke(app, ["greet", "Ada"], env=env)

    # then
    assert result.output == "HELLO, ADA!\n"
