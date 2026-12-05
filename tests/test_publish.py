"""`terminal publish`: the hosted copy is one force-pushed commit in its own repo."""

from __future__ import annotations

import shutil
import subprocess

import pytest

from terminal.site.publish import PublishError, commit_and_push, ensure_clone

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="needs git")


def _git(*args, cwd=None):
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout


@pytest.fixture
def clone(tmp_path, monkeypatch):
    """A local bare repo standing in for the private GitHub repo, and a clone of it."""
    for k, v in {
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@example.com",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@example.com",
    }.items():
        monkeypatch.setenv(k, v)
    remote = tmp_path / "remote.git"
    _git("init", "-q", "--bare", "-b", "main", str(remote))
    folder = tmp_path / "publish"
    _git("clone", "-q", str(remote), str(folder))
    _git("checkout", "-q", "-b", "main", cwd=folder)
    return remote, folder


def test_ensure_clone_rejects_a_plain_folder(tmp_path):
    with pytest.raises(PublishError, match="git clone"):
        ensure_clone(tmp_path)


def test_each_run_replaces_the_single_commit(clone):
    remote, folder = clone
    ensure_clone(folder)
    (folder / "index.html").write_text("day 1", encoding="utf-8")
    assert commit_and_push(folder, "Site day 1")
    (folder / "index.html").write_text("day 2", encoding="utf-8")
    assert commit_and_push(folder, "Site day 2")
    log = _git("log", "--format=%s", "main", cwd=remote).split()
    assert log == ["Site", "day", "2"]  # one commit: history does not grow
    assert _git("show", "main:index.html", cwd=remote) == "day 2"
    assert not commit_and_push(folder, "Site day 3")  # nothing new: push only
    assert _git("log", "--format=%s", "main", cwd=remote).strip() == "Site day 2"
