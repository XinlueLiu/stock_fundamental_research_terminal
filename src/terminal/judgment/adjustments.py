"""One-time items from adjustments.yaml, and the rule that turns them into a clean view.

Sign convention: `amount_pretax_musd` is the item's effect on the line items it sits in
(positive = it raised them, e.g. a fee received; negative = a charge). The clean value
removes it: clean = reported - effect.

Clean values are computed in dependency order: a derived metric's clean value is its
formula applied to its inputs' clean values, minus any adjustment that names the metric
itself in `exclude_from` (and whose line item feeds it). So with exclude_from [fcf], FCF,
FCF ex-SBC and both per-share series lose the fee, while operating cash flow keeps it.
Cash-flow line items carry the pre-tax amount; net income carries the after-tax amount:
`amount_after_tax_musd` when the company files it (Microsoft's OpenAI line states only the
net income effect), else the pre-tax amount times (1 - tax_rate).

An item in operating income also sits in one or more cost lines. Where a filing says which,
`cost_lines` gives the amounts, and those lines (with gross profit) follow in the clean view.
Where none does, only the total moves, and the site's costs chart names the difference.
"""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field, model_validator

# metric -> the metrics it is computed from (one level).
DEPENDS_ON: dict[str, list[str]] = {
    "fcf": ["operating_cash_flow", "capex", "software_spending"],
    "fcf_ex_sbc": ["fcf", "sbc"],
    "fcf_per_share": ["fcf", "diluted_shares"],
    "fcf_ex_sbc_per_share": ["fcf_ex_sbc", "diluted_shares"],
    "owner_net_income": ["net_income"],
    "owner_eps": ["eps_diluted", "owner_net_income", "diluted_shares"],
}

AFTER_TAX_LINE_ITEMS = {"net_income"}

# The cost lines an operating item can be filed in (the parts of the site's costs chart).
COST_LINES = {"cost_of_revenue", "sga", "marketing", "tech_dev", "g_and_a", "personnel"}


def ancestors(metric: str) -> set[str]:
    out = {metric}
    for parent in DEPENDS_ON.get(metric, []):
        out |= ancestors(parent)
    return out


class Adjustment(BaseModel):
    id: str
    period: str  # fiscal quarter, e.g. 2026Q1
    item: str
    label: str | None = None  # short name for the site's Exclude switches (default: item)
    amount_pretax_musd: float
    tax_rate: float | None = None
    # The effect on net income as the company files it; used instead of pre-tax x (1 - rate).
    amount_after_tax_musd: float | None = None
    in_line_items: list[str]
    exclude_from: list[str]
    provenance: str
    decided: date | None = None
    notes: str | None = None
    tags: list[str] = Field(default_factory=list)
    settle: str | None = None  # how to settle an [est] / [cf] input (not-verified list)
    # USD millions at the net income level: the part of this item the company already took
    # out of its diluted EPS numerator (decision 156: Intel's diluted EPS removes the mark on
    # the escrowed shares counted as dilutive). Per-share removals skip that part so it is
    # not taken off twice, and eps_rebuild takes it off net income to rebuild diluted EPS.
    in_diluted_eps_musd: float | None = None
    # Cost line -> its part of amount_pretax_musd (same sign: a charge is negative), only as
    # read in the filing that cost_lines_source names. What the filing does not place is left out.
    cost_lines: dict[str, float] = Field(default_factory=dict)
    cost_lines_source: str | None = None
    # The filing whose income statement prints this whole item as a cost line of its own
    # (Microsoft's "Restructuring"). The site draws such a line in "Other costs", so excluding
    # the item takes it out of there. Not together with cost_lines.
    own_line_source: str | None = None

    @model_validator(mode="after")
    def _cost_lines_fit(self) -> Adjustment:
        operating = "operating_income" in set(self.in_line_items) & set(self.exclude_from)
        if self.own_line_source and (self.cost_lines or not operating):
            raise ValueError(
                f"adjustment {self.id}: own_line_source needs operating_income excluded, "
                "and no cost_lines"
            )
        if not self.cost_lines:
            return self
        if unknown := set(self.cost_lines) - COST_LINES:
            raise ValueError(f"adjustment {self.id}: not a cost line: {sorted(unknown)}")
        if not self.cost_lines_source:
            raise ValueError(f"adjustment {self.id}: cost_lines needs cost_lines_source")
        if not operating:
            raise ValueError(f"adjustment {self.id}: cost_lines needs operating_income excluded")
        placed, whole = sum(self.cost_lines.values()), self.amount_pretax_musd
        if placed * whole < 0 or abs(placed) > abs(whole) + 1e-6:
            raise ValueError(f"adjustment {self.id}: cost_lines add to {placed:g} of {whole:g}")
        return self

    def effect_usd(self, metric: str) -> float | None:
        """The amount this adjustment removes directly from `metric`'s clean value, in USD.

        Returns None when the metric is not excluded, when no input carries the item, or
        when a parent metric is itself excluded (the parent's clean value already carries
        the removal, so applying it again would double count)."""
        if metric in self.cost_lines:
            return -self.cost_lines[metric] * 1e6  # a charge lowers income by raising the cost
        if metric not in self.exclude_from:
            return None
        strict = ancestors(metric) - {metric}
        if strict & set(self.exclude_from):
            return None
        hits = ancestors(metric) & set(self.in_line_items)
        if not hits:
            return None
        if hits <= AFTER_TAX_LINE_ITEMS:
            return self._after_tax(required=False)
        return self.amount_pretax_musd * 1e6

    def _after_tax(self, required: bool, why: str = "") -> float | None:
        if self.amount_after_tax_musd is not None:
            return self.amount_after_tax_musd * 1e6
        if self.tax_rate is None:
            if required:
                raise ValueError(
                    f"adjustment {self.id} needs a tax_rate or amount_after_tax_musd{why}"
                )
            return None
        return self.amount_pretax_musd * (1 - self.tax_rate) * 1e6

    def eps_effect_usd(self) -> float | None:
        """After-tax effect on net income, to take off diluted EPS (divided by diluted
        shares by the caller). Applies when the item is listed for eps_diluted and sits in
        net income; raises when it applies but has no tax rate."""
        if "eps_diluted" not in self.exclude_from or "net_income" not in self.in_line_items:
            return None
        return self._after_tax(required=True, why=" for EPS") - self.diluted_eps_part_usd()

    def diluted_eps_part_usd(self) -> float:
        """The part already out of the filed diluted EPS numerator, in USD (0 when none)."""
        return (self.in_diluted_eps_musd or 0.0) * 1e6

    def owner_effect_usd(self) -> float | None:
        """After-tax effect on net income, for owner EPS. Applies when the item is listed
        for owner_eps and sits in net income. None when it does not apply; raises when it
        applies but has no tax rate (a gap the not-verified list must show, not a zero)."""
        if "owner_eps" not in self.exclude_from or "net_income" not in self.in_line_items:
            return None
        return self._after_tax(required=True, why=" for owner EPS")
