import os


def test_runs_outside_ci() -> None:
    # given: the environment of the test run

    # when
    ci = os.environ.get("CI")

    # then
    assert ci is None
