"""Manual KPI entries (values not in XBRL), each with source and date."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, field_validator

# stated: said by management on the record (earnings call, slides), not in a filing; [mgmt]
STATUSES = {"filed", "derived", "est", "cf", "stated"}
SOURCE_CLASSES = {"M", "C", "L"}


class ManualKpi(BaseModel):
    metric: str
    period: str  # 2025Q1 or 2025FY
    value: float
    unit: str  # USD_millions | USD | shares | pct | ...
    status: str
    source_class: str
    source: str
    source_date: date
    settle: str | None = None  # for est / cf values: how to confirm it (not-verified list)
    notes: str | None = None

    @field_validator("status")
    @classmethod
    def _status(cls, v: str) -> str:
        if v not in STATUSES:
            raise ValueError(f"status must be one of {sorted(STATUSES)}")
        return v

    @field_validator("source_class")
    @classmethod
    def _cls(cls, v: str) -> str:
        if v not in SOURCE_CLASSES:
            raise ValueError(f"source_class must be one of {sorted(SOURCE_CLASSES)}")
        return v

    def value_in_base_units(self) -> float:
        return self.value * 1e6 if self.unit == "USD_millions" else self.value
