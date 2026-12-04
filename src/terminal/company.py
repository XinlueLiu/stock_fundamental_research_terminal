"""Per-company configuration (company.yaml) and the loader for all four company files."""

from __future__ import annotations

import datetime as dt
from datetime import date
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, field_validator

from terminal.judgment.adjustments import Adjustment
from terminal.judgment.kpis import ManualKpi


class Split(BaseModel):
    ratio: float
    effective: date  # the legal effective date; filings filed on/after it are post-split
    source: str

    @field_validator("ratio")
    @classmethod
    def _positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("split ratio must be positive")
        return v


class KpiDefinition(BaseModel):
    id: str
    label: str
    unit: str
    source: str  # where it comes from: xbrl:<concept>, manual, ...


class CompanyConfig(BaseModel):
    ticker: str
    name: str
    cik: str
    fiscal_year_end: str  # MM-DD, informational; periods are keyed by dates in the facts
    currency: str = "USD"
    taxonomy: str = "us-gaap"
    tier: int | None = None
    correlation_group: str | None = None
    coverage_start: str  # first fiscal quarter of the verified (golden) window, e.g. 2021Q4
    history_start: int | None = None  # first fiscal year built; default: coverage year
    splits: list[Split] = Field(default_factory=list)
    concept_overrides: dict[str, list[str]] = Field(default_factory=dict)
    kpis: list[KpiDefinition] = Field(default_factory=list)

    @property
    def coverage_start_year(self) -> int:
        return int(self.coverage_start[:4])

    @property
    def history_start_year(self) -> int:
        return self.history_start or self.coverage_start_year


class Tripwire(BaseModel):
    """A company tripwire: fires when the latest reading of `metric` crosses `threshold`.
    `metric` is a stored metric (quarters table), optionally with a suffix: `_yoy` (growth
    vs the same quarter a year earlier, in %) or `_ttm`. A manual KPI works too."""

    id: str
    text: str
    metric: str
    comparison: str  # < | <= | > | >=  (fires when the reading satisfies it)
    threshold: float
    view: str = "reported"
    next_read: str | None = None


class Premise(BaseModel):
    id: str
    text: str
    status: str = "holding"  # holding | weakening | broken
    evidence: str | None = None
    contradicted_by: list[str] = Field(default_factory=list)  # tripwire ids
    last_reviewed: date | None = None


class Decision(BaseModel):
    date: dt.date
    decision: str
    price: float | None = None
    reason: str


class ThesisFile(BaseModel):
    """Filled at each review. Tripwires and premises are evaluated in Phase 3; debates,
    position, tranches and checkpoints are stored for Phase 5."""

    premises: list[Premise] = Field(default_factory=list)
    debates: list[dict] = Field(default_factory=list)
    tripwires: list[Tripwire] = Field(default_factory=list)
    position: dict | None = None
    tranches: list[dict] = Field(default_factory=list)
    checkpoints: list[dict] = Field(default_factory=list)


class Company(BaseModel):
    config: CompanyConfig
    adjustments: list[Adjustment]
    manual_kpis: list[ManualKpi]
    thesis: ThesisFile
    decisions: list[Decision] = Field(default_factory=list)


def _read_yaml(path: Path):
    if not path.is_file():
        return None
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_company(company_dir: Path) -> Company:
    cfg = _read_yaml(company_dir / "company.yaml")
    if cfg is None:
        raise FileNotFoundError(f"{company_dir / 'company.yaml'} not found")
    adj = _read_yaml(company_dir / "adjustments.yaml") or []
    kpis = _read_yaml(company_dir / "manual_kpis.yaml") or []
    thesis = _read_yaml(company_dir / "thesis.yaml") or {}
    decisions = _read_yaml(company_dir / "decisions.yaml") or []
    return Company(
        decisions=[Decision.model_validate(d) for d in decisions],
        config=CompanyConfig.model_validate(cfg),
        adjustments=[Adjustment.model_validate(a) for a in adj],
        manual_kpis=[ManualKpi.model_validate(k) for k in kpis],
        thesis=ThesisFile.model_validate(thesis),
    )
