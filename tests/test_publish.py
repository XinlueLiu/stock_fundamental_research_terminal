"""`terminal publish`: the hosted copy is one force-pushed commit on the orphan `publisher`
branch, and nothing else in the repo can be touched."""

from __future__ import annotations

import shutil
import subprocess

import pytest

from terminal.site.publish import BRANCH, IDENTITY, PublishError, commit_and_push, ensure_clone

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="needs git")


def _git(*args, cwd=None):
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A bare repo standing in for the GitHub repo, with a code branch `main`, and a clone
    switched to an orphan `publisher` branch (the one-time setup in 04-operations.md)."""
    for k, v in {
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@example.com",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@example.com",
    }.items():
        monkeypatch.setenv(k, v)
    remote = tmp_path / "remote.git"
    _git("init", "-q", "--bare", "-b", "main", str(remote))
    work = tmp_path / "work"
    _git("clone", "-q", str(remote), str(work))
    (work / "code.py").write_text("code", encoding="utf-8")
    _git("add", "-A", cwd=work)
    _git("commit", "-q", "-m", "code", cwd=work)
    _git("push", "-q", "origin", "HEAD:main", cwd=work)
    folder = tmp_path / "publish"
    _git("clone", "-q", str(remote), str(folder))
    _git("switch", "-q", "--orphan", BRANCH, cwd=folder)
    return remote, folder


def test_ensure_clone_rejects_a_plain_folder(tmp_path):
    with pytest.raises(PublishError, match="not a git clone"):
        ensure_clone(tmp_path)


def test_ensure_clone_rejects_a_code_branch(repo, tmp_path):
    remote, _ = repo
    other = tmp_path / "other"
    _git("clone", "-q", str(remote), str(other))  # checked out on main
    with pytest.raises(PublishError, match="not 'publisher'"):
        ensure_clone(other)
    _git("switch", "-q", "-c", BRANCH, cwd=other)  # right name, but carries main's history
    with pytest.raises(PublishError, match="orphan"):
        ensure_clone(other)


def test_ci_checkout_of_publisher_passes_the_guard(repo, tmp_path):
    """The nightly workflow checks out only `publisher`, depth 1 (as actions/checkout
    does), into data/publish; that clone must pass `ensure_clone` and publish."""
    remote, folder = repo
    (folder / "index.html").write_text("day 1", encoding="utf-8")
    commit_and_push(folder, "Site day 1")
    ci = tmp_path / "ci"
    url = remote.as_uri()  # file:// so --depth is honoured
    _git("clone", "-q", "--branch", BRANCH, "--single-branch", "--depth", "1", url, str(ci))
    ensure_clone(ci)
    (ci / "index.html").write_text("day 2", encoding="utf-8")
    assert commit_and_push(ci, "Site day 2")
    assert _git("log", "--format=%s", BRANCH, cwd=remote).splitlines() == ["Site day 2"]
    assert _git("log", "--format=%s", "main", cwd=remote).strip() == "code"


def test_each_run_replaces_the_single_commit(repo):
    remote, folder = repo
    ensure_clone(folder)
    (folder / "index.html").write_text("day 1", encoding="utf-8")
    assert commit_and_push(folder, "Site day 1")
    ensure_clone(folder)  # a root commit still passes
    (folder / "index.html").write_text("day 2", encoding="utf-8")
    assert commit_and_push(folder, "Site day 2")
    log = _git("log", "--format=%s", BRANCH, cwd=remote).splitlines()
    assert log == ["Site day 2"]  # one commit: history does not grow
    assert _git("ls-tree", "--name-only", BRANCH, cwd=remote).split() == ["index.html"]
    assert not commit_and_push(folder, "Site day 3")  # nothing new: push only
    assert _git("log", "--format=%s", BRANCH, cwd=remote).strip() == "Site day 2"
    assert _git("log", "--format=%s", "main", cwd=remote).strip() == "code"  # untouched


def test_published_commit_carries_no_personal_identity(repo):
    """The fixture's GIT_AUTHOR_* / GIT_COMMITTER_* (t@example.com) stand in for the owner's
    identity, which outranks git config; a commit made under it before this rule must also
    leave the branch on the next run, even when no file changed."""
    remote, folder = repo
    name, email = IDENTITY
    neutral = f"{name} <{email}>|{name} <{email}>"  # author|committer
    (folder / "index.html").write_text("day 1", encoding="utf-8")
    _git("add", "-A", cwd=folder)
    _git("commit", "-q", "-m", "old, personal", cwd=folder)  # the state before the rule
    assert not commit_and_push(folder, "Site day 1")  # no file change, but re-made
    who = "--format=%an <%ae>|%cn <%ce>"
    assert _git("log", who, BRANCH, cwd=remote).splitlines() == [neutral]
    (folder / "index.html").write_text("day 2", encoding="utf-8")
    assert commit_and_push(folder, "Site day 2")
    assert _git("log", who, BRANCH, cwd=remote).splitlines() == [neutral]
