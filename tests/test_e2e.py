import os


def test_runs_outside_ci() -> None:
    # given: the suite runs outside CI, where CI is not set

    # when
    ci = os.environ.get("CI")

    # then
    assert ci is None
