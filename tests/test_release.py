import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parent.parent / "scripts" / "release.sh"
ENV = os.environ | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def run(cwd: Path, *command: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        env=ENV,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
    )


def git(cwd: Path, *args: str) -> str:
    result = run(cwd, "git", *args)
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    origin = tmp_path / "origin.git"
    work = tmp_path / "work"
    git(tmp_path, "init", "--quiet", "--bare", "--initial-branch=main", str(origin))
    git(tmp_path, "clone", "--quiet", str(origin), str(work))
    git(work, "config", "user.name", "Test")
    git(work, "config", "user.email", "test@example.com")
    git(work, "switch", "--quiet", "--create", "main")
    (work / "pyproject.toml").write_text(
        '[project]\nname = "demo"\nversion = "1.3.2"\nrequires-python = ">=3.13"\n'
    )
    shutil.copytree(SCRIPT.parent, work / "scripts")
    assert run(work, "uv", "lock").returncode == 0
    git(work, "add", ".")
    git(work, "commit", "--quiet", "--message", "init")
    git(work, "push", "--quiet", "--set-upstream", "origin", "main")
    git(work, "remote", "set-head", "origin", "main")
    return work


def release(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return run(repo, "scripts/release.sh", *args)


@pytest.mark.parametrize(
    ("bump", "version", "committed"),
    [
        ("--major", "2.0.0", "2.0.0"),
        ("--minor", "1.4.0", "1.4.0"),
        ("--patch", "1.3.3", "1.3.3"),
        ("1.5.0-rc1", "1.5.0-rc1", "1.5.0rc1"),
    ],
)
def test_given_a_clean_repo_when_releasing_then_it_commits_and_tags_without_pushing(
    repo: Path, bump: str, version: str, committed: str
) -> None:
    # given: the repo

    # when
    result = release(repo, "app", bump)

    # then
    assert result.returncode == 0, result.stderr
    assert f'version = "{committed}"' in (repo / "pyproject.toml").read_text()
    assert git(repo, "tag") == f"v{version}"
    assert git(repo, "status", "--porcelain") == ""
    assert git(repo, "ls-remote", "--tags", "origin") == ""


def test_given_a_clean_repo_when_doing_a_dry_run_then_nothing_changes(
    repo: Path,
) -> None:
    # given
    head = git(repo, "rev-parse", "HEAD")

    # when
    result = release(repo, "app", "--minor", "--dry-run")

    # then
    assert result.returncode == 0, result.stderr
    assert "1.3.2 -> 1.4.0" in result.stdout
    assert git(repo, "rev-parse", "HEAD") == head
    assert git(repo, "tag") == ""


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["app"],
        ["chart", "1.0.0"],
        ["app", "1.0"],
        ["app", "--minor", "1.0.0"],
    ],
)
def test_given_bad_arguments_when_releasing_then_it_is_refused(
    repo: Path, args: list[str]
) -> None:
    # given: the arguments

    # when
    result = release(repo, *args)

    # then
    assert result.returncode != 0
    assert git(repo, "tag") == ""


def test_given_a_dirty_tree_when_releasing_then_it_is_refused(repo: Path) -> None:
    # given
    (repo / "dirty").write_text("")

    # when
    result = release(repo, "app", "--patch")

    # then
    assert "not clean" in result.stderr


def test_given_an_existing_tag_when_releasing_it_again_then_it_is_refused(
    repo: Path,
) -> None:
    # given
    git(repo, "tag", "--annotate", "v1.4.0", "--message", "v1.4.0")

    # when
    result = release(repo, "app", "1.4.0")

    # then
    assert "already exists" in result.stderr


def test_given_a_prerelease_when_bumping_it_then_it_is_refused(repo: Path) -> None:
    # given
    release(repo, "app", "1.5.0-rc1")
    git(repo, "push", "--quiet", "origin", "main")

    # when
    result = release(repo, "app", "--patch")

    # then
    assert "cannot bump the prerelease" in result.stderr
