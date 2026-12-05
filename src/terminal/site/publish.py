"""Push Lue's hosted copy of the site to its own git repo (decision 66).

The folder (default `data/publish/`) is a clone of a separate private GitHub repo that
Cloudflare Pages serves at a link with no login. `terminal publish` rebuilds the site
there with `--no-private` and calls `commit_and_push`. Nothing else from the project is
ever in that repo: no database, cache, YAML or portfolio files.
"""

from __future__ import annotations

import subprocess
from pathlib import Path


class PublishError(RuntimeError):
    pass


def _git(folder: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(
        ["git", "-C", str(folder), *args],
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
    """Fail before anything is built: a site written into a plain folder would also block
    the one-time `git clone` into it."""
    if not (folder / ".git").exists():
        raise PublishError(
            f"{folder} is not a git clone; run `git clone <site repo url> {folder}` once "
            "(docs/project/04-operations.md, Publishing)"
        )


def commit_and_push(folder: Path, message: str) -> bool:
    """Commit everything in `folder` (an `ensure_clone`d clone) as the repo's only commit
    and force-push it.

    The repo holds build output only; its history would grow by the 2 MB data file every
    day and is worth nothing (the project repo has the real history), so each run amends
    the single commit. Pushes even when nothing changed, so a failed push is retried the
    next run. Returns whether there was anything new to commit."""
    _git(folder, "add", "-A")
    changed = bool(_git(folder, "status", "--porcelain").stdout.strip())
    if changed:
        has_head = _git(folder, "rev-parse", "--verify", "-q", "HEAD", check=False).returncode == 0
        _git(folder, "commit", "-q", *(["--amend"] if has_head else []), "-m", message)
    _git(folder, "push", "-q", "--force", "origin", "HEAD")
    return changed
