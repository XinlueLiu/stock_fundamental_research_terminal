"""Push Lue's hosted copy of the site to the `publisher` branch (decision 66).

The folder (default `data/publish/`) is a clone of the project's own private GitHub repo,
checked out on `publisher`: an orphan branch that shares no history with the code branches
and holds only the built site. Cloudflare Pages serves that branch at a link with no
login. `terminal publish` rebuilds the site there with `--no-private` and calls
`commit_and_push`. No database, cache, YAML or portfolio file is ever on that branch.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

BRANCH = "publisher"
# The branch is served from a link anyone may open, so its commit carries no personal git
# identity: author and committer are set on the commit command, never taken from config.
IDENTITY = ("terminal-publish", "terminal-publish@users.noreply.invalid")


class PublishError(RuntimeError):
    pass


def _git(
    folder: Path, *args: str, check: bool = True, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess:
    r = subprocess.run(
        ["git", "-C", str(folder), *args],
        env=None if env is None else {**os.environ, **env},
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and r.returncode:
        detail = (r.stderr or r.stdout).strip()
        raise PublishError(f"git {' '.join(args)} failed: {detail}")
    return r


def ensure_clone(folder: Path) -> None:
    """Fail before anything is built. The clone shares a remote with the code branches and
    the push is forced, so it must be on `publisher`, and that branch must share no history
    with any other branch: one cut from a code branch would carry the code checkout, which
    `add -A` would then commit and publish."""
    setup = "see docs/project/04-operations.md, Publishing"
    if not (folder / ".git").exists():
        raise PublishError(f"{folder} is not a git clone ({setup})")
    branch = _git(folder, "symbolic-ref", "--short", "-q", "HEAD", check=False).stdout.strip()
    if branch != BRANCH:
        raise PublishError(f"{folder} is on '{branch or 'a detached HEAD'}', not '{BRANCH}'")
    if _git(folder, "rev-parse", "--verify", "-q", "HEAD", check=False).returncode:
        return  # fresh orphan, no commit yet
    refs = _git(folder, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes")
    for ref in refs.stdout.split():
        if ref.endswith(f"/{BRANCH}") or ref.endswith("/HEAD"):
            continue
        if _git(folder, "merge-base", "HEAD", ref, check=False).returncode == 0:
            raise PublishError(
                f"'{BRANCH}' in {folder} shares history with {ref}; it must be an orphan ({setup})"
            )


def commit_and_push(folder: Path, message: str) -> bool:
    """Commit everything in `folder` (an `ensure_clone`d clone) as the branch's only commit
    and force-push it to `publisher` and nowhere else.

    The branch holds build output only; its history would grow by the 2 MB data file every
    day and is worth nothing (the code branches have the real history), so each run amends
    the single commit. Pushes even when nothing changed, so a failed push is retried the
    next run. A commit made under another identity is re-made even with no file change, so
    it leaves the branch on the next run. Returns whether there was anything new to commit."""
    _git(folder, "add", "-A")
    changed = bool(_git(folder, "status", "--porcelain").stdout.strip())
    head = _git(folder, "log", "-1", "--format=%an|%ae|%cn|%ce", check=False)
    has_head = head.returncode == 0
    foreign = has_head and head.stdout.strip() != "|".join(IDENTITY * 2)
    if changed or foreign:
        name, email = IDENTITY
        # The environment outranks git config, and any GIT_AUTHOR_* already set.
        who = {"GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": email}
        who |= {"GIT_COMMITTER_NAME": name, "GIT_COMMITTER_EMAIL": email}
        amend = ["--amend", "--reset-author"] if has_head else []
        _git(folder, "commit", "-q", *amend, "-m", message, env=who)
    # An explicit refspec: whatever is checked out, only refs/heads/publisher can move.
    _git(folder, "push", "-q", "--force", "origin", f"HEAD:refs/heads/{BRANCH}")
    return changed
