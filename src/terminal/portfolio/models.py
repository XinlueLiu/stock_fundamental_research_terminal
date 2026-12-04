"""Private holdings files, under portfolio/ (git-ignored by default):

- lots.yaml: every purchase lot and every sale, in every account (taxable and retirement
  alike: wash-sale rules look across all of them, including a Roth IRA).
- portfolio.yaml: accounts, holdings the terminal does not cover (funds, cash), and fund
  look-through weights (e.g. VOO's holdings file), each with source and date.

Shares and prices are entered as traded, on the share basis of the trade date; the
terminal applies company.yaml splits on read.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, field_validator

ACCOUNT_TYPES = {"taxable", "roth", "traditional", "401k", "hsa"}


class Account(BaseModel):
    id: str
    type: str
    name: str | None = None

    @field_validator("type")
    @classmethod
    def _t(cls, v: str) -> str:
        if v not in ACCOUNT_TYPES:
            raise ValueError(f"account type must be one of {sorted(ACCOUNT_TYPES)}")
        return v

    @property
    def taxable(self) -> bool:
        return self.type == "taxable"


class Lot(BaseModel):
    id: str
    ticker: str
    account: str
    date: date
    shares: float
    cost_per_share: float
    fees: float = 0.0
    note: str | None = None


class LotPick(BaseModel):
    lot: str
    shares: float


class Sale(BaseModel):
    id: str
    ticker: str
    account: str
    date: date
    shares: float
    price: float
    fees: float = 0.0
    lots: list[LotPick] | None = None  # specific identification; default FIFO in the account


class LotsFile(BaseModel):
    lots: list[Lot] = Field(default_factory=list)
    sales: list[Sale] = Field(default_factory=list)


class OtherHolding(BaseModel):
    ticker: str
    value_usd: float
    as_of: date
    kind: str = "fund"  # fund | stock | cash
    tier: int | None = None
    correlation_group: str | None = None
    source: str | None = None


class Lookthrough(BaseModel):
    fund: str
    as_of: date
    source: str
    weights: dict[str, float]  # ticker -> fraction of the fund


class PortfolioFile(BaseModel):
    accounts: list[Account] = Field(default_factory=list)
    other_holdings: list[OtherHolding] = Field(default_factory=list)
    lookthrough: list[Lookthrough] = Field(default_factory=list)


def _read(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else None


def load(folder: Path) -> tuple[PortfolioFile | None, LotsFile | None]:
    p, lots = _read(folder / "portfolio.yaml"), _read(folder / "lots.yaml")
    return (
        PortfolioFile.model_validate(p) if p is not None else None,
        LotsFile.model_validate(lots) if lots is not None else None,
    )
