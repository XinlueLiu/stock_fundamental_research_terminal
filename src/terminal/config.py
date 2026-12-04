"""Paths and settings. Everything is relative to the project root (the folder holding
`companies/`), which can be overridden with TERMINAL_HOME."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def find_root(start: Path | None = None) -> Path:
    env = os.environ.get("TERMINAL_HOME")
    if env:
        return Path(env).resolve()
    here = (start or Path.cwd()).resolve()
    for p in [here, *here.parents]:
        if (p / "companies").is_dir() and (p / "pyproject.toml").is_file():
            return p
    return here


@dataclass(frozen=True)
class Paths:
    root: Path

    @property
    def companies(self) -> Path:
        return self.root / "companies"

    @property
    def data(self) -> Path:
        return self.root / "data"

    @property
    def sec_cache(self) -> Path:
        return self.data / "cache" / "sec"

    @property
    def db(self) -> Path:
        return self.data / "terminal.db"

    @property
    def reports(self) -> Path:
        return self.data / "reports"

    @property
    def golden(self) -> Path:
        return self.root / "tests" / "golden"

    @property
    def framework(self) -> Path:
        return self.root / "config" / "framework.yaml"

    @property
    def portfolio(self) -> Path:
        """Private holdings: lots.yaml and portfolio.yaml (git-ignored)."""
        return self.root / "portfolio"

    def company_dir(self, ticker: str) -> Path:
        return self.companies / ticker.upper()


def paths() -> Paths:
    return Paths(find_root())


def sec_user_agent() -> str | None:
    """SEC fair-access policy: a User-Agent naming the requester, "Name email"."""
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    return ua or None
