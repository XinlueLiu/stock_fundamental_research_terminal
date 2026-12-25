"""Phase 4 valuation engine: scenarios to FY+N owner EPS, IRR grid, entry prices, exit-
multiple rules, reverse DCF, trim and sell-most lines, stress cases.

Inputs are judgment and live in companies/<TICKER>/scenarios.yaml. Each scenario either
projects owner EPS from drivers that move together (revenue growth, operating margin,
net income / operating income, FCF / net income, buybacks funded from FCF at a drifting
price, SBC dilution), or states its FY+N owner EPS directly (an [L] input, e.g. a number
from an earlier report, kept until its drivers are entered). Nothing is solved backwards.

Return math (decision 111): cash in is the dividends of years 1..N plus the exit price
(exit multiple x FY+N owner EPS) at year N; the IRR is the rate that discounts them to the
entry price, and the entry price for a target return is their value at that rate. Each
year's dividend = payout x that year's owner EPS (a driver scenario's own path, else a
constant-growth path from FY0 to FY+N), or cash stated in the file: base.dividend_per_share
every year, or base.dividend_path, one amount for each of the N years. Only one of the three
may be given. With a base path, a case may state its own (scenario.dividend_path, e.g. a cut
in a bear case); stress rows, the reverse DCF, the sensitivity grid and the site's own-inputs
case have no path of their own and use the base one.
The payout is base.dividend_payout, else TTM dividends paid / diluted shares / FY0 owner
EPS from the filings. With no dividends the IRR is (exit price / entry price)^(1/N) - 1.
"""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path
from typing import Annotated, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from terminal.company import Company
from terminal.metrics import framework as fw
from terminal.metrics.series import Store, ttm
from terminal.prices.store import adjusted, load_treasury

DRIVERS = (
    "revenue_growth",
    "operating_margin",
    "ni_to_oi",
    "fcf_to_ni",
    "buyback_pct_fcf",
)
# The standard case set, in display order (decision 259); any other id is an extra case.
CASES = {"bear": "Bear", "base": "Base", "bull": "Bull"}
NOT_IN_RESEARCH = "Not in research"
NO_PROBABILITIES = "No probabilities in research"
# Cash dividends a share for years 1..N.
CashPath = list[Annotated[float, Field(ge=0, allow_inf_nan=False)]]


class Drivers(BaseModel):
    """Per-year paths (a list of N values) or one value for every year."""

    revenue_growth: list[float] | float
    operating_margin: list[float] | float
    ni_to_oi: list[float] | float
    fcf_to_ni: list[float] | float
    buyback_pct_fcf: list[float] | float = 0.0
    buyback_price_drift: float = 0.0  # annual change of the price buybacks are made at
    sbc_dilution: float = 0.0  # annual gross share issuance from SBC, as a fraction

    def path(self, name: str, n: int) -> list[float]:
        v = getattr(self, name)
        if isinstance(v, list):
            if len(v) != n:
                raise ValueError(f"{name}: {len(v)} values for {n} years")
            return v
        return [v] * n


class Scenario(BaseModel):
    id: str
    label: str | None = None
    probability: float | None = None
    excluded_from_weighting: bool = Field(default=False, strict=True)
    exit_multiple: float | None = None  # before the exit-multiple rules
    # Value a share at the exit when a multiple means nothing (a loss; decision 291).
    exit_price: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    drivers: Drivers | None = None
    fy_end_owner_eps: float | None = None  # direct [L] input when drivers are not entered
    # Value a share outside owner EPS for this case; None -> base.non_core_per_share.
    # Zero is a real override (decision 125; per-case stakes, decision 294).
    non_core_per_share: float | None = None
    dividend_path: CashPath | None = None  # this case's own; None -> the base's dividends
    source: str | None = None

    @model_validator(mode="after")
    def _validate_inputs(self):
        if self.drivers is None and self.fy_end_owner_eps is None:
            raise ValueError(f"scenario {self.id}: give drivers or fy_end_owner_eps")
        if self.exit_price is not None and self.exit_multiple is not None:
            raise ValueError(f"scenario {self.id}: give exit_multiple or exit_price, not both")
        if self.excluded_from_weighting and self.probability is not None:
            raise ValueError(f"scenario {self.id}: cannot specify probability when excluded")
        return self


class Base(BaseModel):
    owner_eps: float | None = None  # FY0 owner EPS; None -> Phase 3 (needs a full FY0)
    revenue_musd: float | None = None  # FY0 revenue; None -> latest TTM revenue [derived]
    diluted_shares_m: float | None = None  # None -> latest diluted shares [cf]
    # share of owner EPS paid as dividends; None -> TTM dividends / shares / FY0 owner EPS
    dividend_payout: float | None = None
    dividend_per_share: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    dividend_path: CashPath | None = None  # when the dividend and owner EPS grow apart
    # Value per share outside owner EPS, held flat to the exit unless non_core_grows (Tencent's
    # listed and unlisted stakes after haircuts; decision 125): the exit price is multiple x owner
    # EPS plus this, and today's multiple is (price - this) / owner EPS. None or 0: no change.
    non_core_per_share: float | None = None
    # True when that value grows: base.non_core_per_share is then today's figure, used for today's
    # multiple and the gate, and every case states its own at the exit (BRK-B, decision 306).
    non_core_grows: bool = Field(default=False, strict=True)
    source: str | None = None

    @model_validator(mode="after")
    def _one_dividend_model(self):
        given = (self.dividend_payout, self.dividend_per_share, self.dividend_path)
        if sum(x is not None for x in given) > 1:
            raise ValueError("give dividend_payout or dividend_per_share or dividend_path, not two")
        return self


class Rules(BaseModel):
    exit_multiples: list[float] = Field(default_factory=lambda: list(range(16, 26)))
    own_history_cap: float | None = None
    dead_anchor_cap: float | None = None  # applies while the trend tripwire is met
    re_rating_test: float | None = None
    target_return: float = 0.15
    trim_spread: float = 0.03  # trim where expected return = Treasury + this
    required_returns: list[float] = Field(default_factory=lambda: [0.10, 0.15])
    line_multiples: list[float] = Field(default_factory=lambda: [18.0, 20.0])


class Stress(BaseModel):
    id: str
    label: str
    eps_change: float | None = None  # FY+N owner EPS = FY0 x (1 + eps_change)
    scenario: str | None = None  # or a scenario's FY+N owner EPS


class ScenarioPresentationBasis(BaseModel):
    """Display names for a per-share valuation input and the price multiple on it."""

    model_config = ConfigDict(extra="forbid")

    per_share: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    multiple: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class ScenarioFile(BaseModel):
    as_of: date | None = None
    entry_price: float | None = None  # None -> latest close
    treasury_10y: float | None = None  # percent; None -> DGS10 on as_of (or latest)
    base_year: int
    horizon_years: int = 5
    base: Base = Field(default_factory=Base)
    rules: Rules = Field(default_factory=Rules)
    scenarios: list[Scenario]
    stress: list[Stress] = Field(default_factory=list)
    stress_multiples: list[float] = Field(default_factory=lambda: [18.0, 20.0])
    source: str | None = None
    presentation_basis: ScenarioPresentationBasis | None = None

    @model_validator(mode="after")
    def _dividend_paths_fit(self) -> Self:
        for name, path in [("base", self.base.dividend_path)] + [
            (f"scenario {s.id}", s.dividend_path) for s in self.scenarios
        ]:
            if path is None:
                continue
            if self.base.dividend_path is None:
                raise ValueError(f"{name}: dividend_path needs a base.dividend_path")
            if len(path) != self.horizon_years:
                raise ValueError(
                    f"{name}: dividend_path has {len(path)} values for {self.horizon_years} years"
                )
        return self

    @model_validator(mode="after")
    def _growing_non_core_is_stated(self) -> Self:
        if self.base.non_core_grows and any(
            x.non_core_per_share is None for x in (self.base, *self.scenarios)
        ):
            raise ValueError("non_core_grows needs non_core_per_share in base and in every case")
        return self

    def cash_dividends(self, scenario: Scenario | None = None) -> list[float] | None:
        """Stated cash dividends for years 1..N; None when dividends follow a payout."""
        if scenario is not None and scenario.dividend_path is not None:
            return scenario.dividend_path
        if self.base.dividend_per_share is not None:
            return [self.base.dividend_per_share] * self.horizon_years
        return self.base.dividend_path


def load_scenarios(company_dir: Path) -> ScenarioFile | None:
    p = company_dir / "scenarios.yaml"
    if not p.is_file():
        return None
    return ScenarioFile.model_validate(yaml.safe_load(p.read_text(encoding="utf-8")))


# ---- math --------------------------------------------------------------------------------
def exit_value(scenario: dict, non_core: float = 0.0) -> float | None:
    """The case's price at the exit: its stated value, else multiple x owner EPS + stakes."""
    if scenario.get("exit_price") is not None:
        return scenario["exit_price"]
    if scenario["applied_multiple"] and scenario["fy_end_owner_eps"]:
        return scenario["applied_multiple"] * scenario["fy_end_owner_eps"] + non_core
    return None


def eps_path(eps0: float | None, eps_n: float, years: int) -> list[float]:
    """Owner EPS for years 1..N ending at eps_n: constant growth from FY0 when both are
    positive, else a straight line (a loss year has no growth rate)."""
    if eps0 and eps0 > 0 and eps_n > 0:
        g = (eps_n / eps0) ** (1 / years)
        return [eps0 * g ** (y + 1) for y in range(years - 1)] + [eps_n]
    start = eps0 or 0.0
    return [start + (eps_n - start) * (y + 1) / years for y in range(years)]


def dividends(
    payout: float | None, path: list[float | None], *, cash: list[float] | None = None
) -> list[float]:
    """Dividend per share by year: stated cash, or payout x positive owner EPS."""
    if cash is not None:
        return list(cash)
    if not payout:
        return []
    return [payout * e if e and e > 0 else 0.0 for e in path]


def price_for_return(exit_price: float, r: float, years: int, divs=None) -> float:
    """The price that earns r a year: the exit price and each year's dividend discounted."""
    return exit_price / (1 + r) ** years + sum(
        d / (1 + r) ** (y + 1) for y, d in enumerate(divs or [])
    )


def _solve(f, lo: float, hi: float) -> float | None:
    """Root of a function that falls from lo to hi (bisection)."""
    if f(lo) < 0 or f(hi) > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def irr(entry: float, exit_price: float, years: int, divs=None) -> float | None:
    if not entry or entry <= 0 or exit_price is None or exit_price <= 0:
        return None
    if not any(divs or []):
        return (exit_price / entry) ** (1 / years) - 1
    return _solve(lambda r: price_for_return(exit_price, r, years, divs) - entry, -0.99, 10.0)


def implied_growth(
    price,
    r,
    multiple,
    eps0,
    years,
    payout: float | None = 0.0,
    non_core: float = 0.0,
    *,
    cash: list[float] | None = None,
):
    """Owner-EPS growth a year that makes `price` earn r at the exit multiple (exit price =
    multiple x owner EPS + `non_core`, decision 125)."""
    if eps0 <= 0:
        return None
    if cash is not None or not payout:
        dividend_pv = price_for_return(0, r, years, cash)
        core = (price - dividend_pv) * (1 + r) ** years - non_core
        if core <= 0:
            return None
        return (core / multiple / eps0) ** (1 / years) - 1

    def value(g):
        path = [eps0 * (1 + g) ** (y + 1) for y in range(years)]
        return price_for_return(multiple * path[-1] + non_core, r, years, dividends(payout, path))

    return _solve(lambda g: price - value(g), -0.99, 10.0)


def payout_ratio(store: Store, eps0: float | None, override: float | None) -> tuple[float, str]:
    """Share of owner EPS paid as dividends: the scenarios file's figure, else the filings'
    TTM dividends paid / latest diluted shares / FY0 owner EPS [derived]."""
    if override is not None:
        return override, "[L] scenarios.yaml base.dividend_payout"
    divs = [p for p in ttm(store, "dividends") if p.value]
    sh = [p for p in store.series("diluted_shares") if p.value]
    if not divs:
        return 0.0, "no dividends paid in the filings (TTM): payout 0"
    if not (sh and eps0 and eps0 > 0):
        return 0.0, "payout 0: needs diluted shares and a positive FY0 owner EPS"
    dps = divs[-1].value / sh[-1].value
    return dps / eps0, (
        f"[derived] TTM dividends to {divs[-1].fiscal_period} / diluted shares "
        f"{sh[-1].fiscal_period} = ${dps:.2f} a share / FY0 owner EPS {eps0:.2f}"
    )


def project(drv: Drivers, base_rev: float, base_shares: float, entry: float, n: int) -> list:
    """Year-by-year projection. Shares: start-of-year count plus SBC issuance minus shares
    bought back with buyback_pct_fcf x FCF at entry x (1 + drift)^year. EPS = net income /
    end-of-year shares (owner basis: no one-offs are projected)."""
    rev, sh, out = base_rev, base_shares, []
    paths = {k: drv.path(k, n) for k in DRIVERS}
    for y in range(n):
        rev = rev * (1 + paths["revenue_growth"][y])
        oi = rev * paths["operating_margin"][y]
        ni = oi * paths["ni_to_oi"][y]
        fcf = ni * paths["fcf_to_ni"][y]
        bb = fcf * paths["buyback_pct_fcf"][y]
        px = entry * (1 + drv.buyback_price_drift) ** (y + 1)
        sh = sh * (1 + drv.sbc_dilution) - (bb / px if px else 0)
        out.append(
            {
                "year": y + 1,
                "revenue": rev,
                "operating_income": oi,
                "net_income": ni,
                "fcf": fcf,
                "buybacks": bb,
                "buyback_price": px,
                "shares": sh,
                "owner_eps": ni / sh if sh > 0 else None,
            }
        )
    return out


# ---- at today's price: expected return (sell side) and the gate ------------------------
def expected_return(price, eps0, eps_n, multiple, n, dividend_yield=0.0) -> dict | None:
    """5-year expected return at `price` (framework 4.4.2): owner-EPS growth + dividend
    yield + the yearly effect of the multiple moving from today's (price / FY0 owner EPS)
    to the exit multiple. The total is exact: (1+g)(1+m) - 1 + dividend yield, with g
    and m compounded yearly; the parts are shown separately."""
    if not (price and eps0 and eps_n and multiple) or price <= 0 or eps0 <= 0 or eps_n <= 0:
        return None
    g = (eps_n / eps0) ** (1 / n) - 1
    cur = price / eps0
    m = (multiple / cur) ** (1 / n) - 1
    return {
        "total": (1 + g) * (1 + m) - 1 + dividend_yield,
        "eps_growth": g,
        "dividend_yield": dividend_yield,
        "multiple_effect": m,
        "current_multiple": cur,
        "exit_multiple": multiple,
    }


def cash_return(price, eps0, scenario, n, non_core, total, non_core_today=None) -> dict | None:
    """Whole-share IRR with a breakdown that includes the effect of the stakes. They are held flat
    unless `non_core_today` gives a different value now."""
    if total is None:
        return None
    eps_n, multiple = scenario["fy_end_owner_eps"], scenario["applied_multiple"]
    growth = irr(eps0, eps_n, n)
    # The whole cash-flow IRR can be available without a price-only CAGR.
    exit_price = multiple * eps_n + non_core if multiple is not None and eps_n is not None else None
    price_growth = irr(price, exit_price, n)
    core = price - (non_core if non_core_today is None else non_core_today)
    return {
        "total": total,
        "eps_growth": growth,
        "dividend_effect": total - price_growth if price_growth is not None else None,
        "multiple_effect": (
            price_growth - growth if price_growth is not None and growth is not None else None
        ),
        "current_multiple": core / eps0 if price and eps0 and eps0 > 0 else None,
        "exit_multiple": multiple,
    }


def gate(
    price, eps0, growth_pct, cfg: dict, *, presentation: ScenarioPresentationBasis | None = None
) -> dict:
    """Gate screen (framework 4.2.5), veto only. Owner P/E = price / FY0 owner EPS; PEG =
    owner P/E / min(growth %, cap). 25-30x passes only with growth >= high_growth_min."""
    if not cfg:
        return {"status": "n/a", "detail": "no valuation_gate in config/framework.yaml"}
    if not (price and eps0) or eps0 <= 0:
        measure = presentation.per_share if presentation else "owner EPS"
        return {"status": "n/a", "detail": f"needs a price and a positive FY0 {measure}"}
    pe = price / eps0
    rows = []
    std, hard, hg = cfg["owner_pe_max"], cfg["owner_pe_abs_max"], cfg["high_growth_min"]
    if pe <= std:
        pe_ok, why = True, f"{pe:.1f}x <= {std:g}x"
    elif pe <= hard:
        pe_ok = growth_pct is not None and growth_pct >= hg
        why = f"{pe:.1f}x is between {std:g}x and {hard:g}x: passes only with growth >= {hg:g}%"
    else:
        pe_ok, why = False, f"{pe:.1f}x > {hard:g}x absolute cap"
    multiple = presentation.multiple if presentation else "Owner P/E"
    ratio = "Multiple / growth" if presentation else "PEG"
    rows.append({"id": "owner_pe", "label": multiple, "value": pe, "ok": pe_ok, "detail": why})
    peg = None
    if growth_pct is not None and growth_pct > 0:
        peg = pe / min(growth_pct, cfg["peg_growth_cap"])
        rows.append(
            {
                "id": "peg",
                "label": ratio,
                "value": peg,
                "ok": peg <= cfg["peg_max"],
                "detail": f"{pe:.1f}x / min({growth_pct:.1f}, {cfg['peg_growth_cap']:g}) = "
                f"{peg:.2f} vs {cfg['peg_max']:g}",
            }
        )
    else:
        rows.append(
            {
                "id": "peg",
                "label": ratio,
                "value": None,
                "ok": False,
                "detail": (
                    f"{presentation.per_share} growth not positive: the ratio is undefined, "
                    "the gate vetoes"
                    if presentation
                    else "owner-EPS growth not positive: PEG undefined, the gate vetoes"
                ),
            }
        )
    return {
        "status": "pass" if all(r["ok"] for r in rows) else "fail",
        "owner_pe": pe,
        "growth_pct": growth_pct,
        "peg": peg,
        "rows": rows,
        "detail": "veto only: a pass authorizes nothing",
    }


def today_view(conn, ticker, store, eps0, scen, sf, rules_fw, base_nc, w=None) -> dict | None:
    px = adjusted(conn, ticker)
    if not px:
        return None
    d, price = px[-1]
    # The gate uses Base's core price, but returns use the whole price (decisions 125, 265).
    base = next((s for s in scen if s["id"] == "base"), None)
    today_nc = sf.base.non_core_per_share if sf.base.non_core_grows else None
    core_price = price - (base_nc if today_nc is None else today_nc)
    n = sf.horizon_years
    # each case's IRR bought at today's close, as the Scenarios tiles show it
    now = {
        s["id"]: irr(
            price,
            exit_value(s, s["non_core_per_share"]),
            n,
            s["dividends"],
        )
        for s in scen
    }
    tre = load_treasury(conn)
    tsy = tre[-1] if tre else None
    cash = sf.cash_dividends()
    # Keep the trailing yield for payout models; stated dividends use the first year's cash.
    divs = [p for p in ttm(store, "dividends") if p.value is not None]
    sh = [p for p in store.series("diluted_shares") if p.value]
    if cash is not None:
        dy = cash[0] / price if price > 0 else None
        which = "first year's" if sf.base.dividend_path is not None else "annual"
        dy_note = f"modeled {which} cash dividend / whole-share price (needs a positive price)"
    elif divs and divs[-1].value and sh and price:
        dy = divs[-1].value / (price * sh[-1].value)
        dy_note = f"TTM dividends to {divs[-1].fiscal_period} / (price x diluted shares)"
    else:
        dy, dy_note = 0.0, "no dividends paid in the filings (TTM): yield 0"
    # One basis for the breakdown, the status and the tiles: with stakes or stated cash, the
    # whole-share cash-flow IRR (stakes once in the exit, price not reduced; decisions 125,
    # 265). Only a payout model without stakes keeps the framework's growth x multiple +
    # trailing-yield total, where the two agree closely and the legacy figures are kept.
    cash_basis = cash is not None or any(s["non_core_per_share"] for s in scen)
    rows = []
    for s in scen:
        case_nc = s["non_core_per_share"]
        if cash_basis:
            er = cash_return(price, eps0, s, n, case_nc, now[s["id"]], today_nc)
        else:
            er = expected_return(
                core_price, eps0, s["fy_end_owner_eps"], s["applied_multiple"], n, dy
            )
        # A stated exit value has a return but no multiple. A case with neither only feeds a
        # stress row; say so rather than show blanks.
        if s.get("exit_price") is not None:
            blank = {"total": now[s["id"]], "exit_price": s["exit_price"]}
        else:
            blank = {"total": None, **({"no_exit": True} if s["applied_multiple"] is None else {})}
        rows.append({"id": s["id"], "label": s["label"], "case": s["case"], **(er or blank)})
    cfg = rules_fw.get("expected_return") or {}
    spread = cfg.get("trim_spread", sf.rules.trim_spread)
    lines = None
    status = "n/a"
    b = next((r for r in rows if r["id"] == "base"), None)
    if tsy:
        lines = {"trim": tsy[1] / 100 + spread, "sell_most": tsy[1] / 100, "treasury_date": tsy[0]}
        if b and b["total"] is not None:
            status = (
                "sell most"
                if b["total"] < lines["sell_most"]
                else "trim"
                if b["total"] < lines["trim"]
                else "hold"
            )
    growth_pct = base["eps_cagr"] * 100 if base and base.get("eps_cagr") is not None else None
    return {
        "date": d,
        "price": price,
        "dividend_yield": dy,
        "dividend_note": dy_note,
        **({"return_basis": "cash_flow_irr"} if cash_basis else {}),
        "scenarios": rows,
        "weighted_irr": weighted_return(w, now),
        "lines": lines,
        "status": status,
        "status_detail": "base case vs the lines (framework 4.4.2); a holder's test, it "
        "starts a written review, never a trade",
        "gate": gate(
            core_price,
            eps0,
            growth_pct,
            rules_fw.get("valuation_gate") or {},
            presentation=sf.presentation_basis,
        ),
    }


def sensitivity(
    eps0,
    entry,
    n,
    target,
    cfg: dict,
    payout: float | None = 0.0,
    non_core: float = 0.0,
    *,
    cash: list[float] | None = None,
) -> dict | None:
    """IRR and the target-return entry price for owner-EPS growth x exit multiple, from FY0
    owner EPS (framework 4.2.9): exit = multiple x EPS0 x (1 + g)^n (+ `non_core`, decision
    122), dividends on the way."""
    gs, ms = cfg.get("growth"), cfg.get("multiples")
    if not (gs and ms and eps0 and entry) or eps0 <= 0:
        return None
    paths = {g: [eps0 * (1 + g) ** (y + 1) for y in range(n)] for g in gs}
    divs = {g: dividends(payout, paths[g], cash=cash) for g in gs}
    return {
        "growth": gs,
        "multiples": ms,
        "irr": [[irr(entry, m * paths[g][-1] + non_core, n, divs[g]) for m in ms] for g in gs],
        "entry": [
            [price_for_return(m * paths[g][-1] + non_core, target, n, divs[g]) for m in ms]
            for g in gs
        ],
        "eps0": eps0,
        "entry_price": entry,
        "target": target,
    }


# ---- the engine --------------------------------------------------------------------------
def ordered(scenarios: list[Scenario]) -> list[Scenario]:
    """Bear, base and bull (by id) first in that order, then the extra cases in file order."""
    rank = list(CASES)
    return sorted(scenarios, key=lambda s: rank.index(s.id) if s.id in CASES else len(rank))


def missing_cases(scenarios: list[Scenario]) -> list[dict]:
    """The standard cases the research does not give: shown as placeholders, never valued."""
    ids = {s.id for s in scenarios}
    return [
        {"id": k, "label": v, "note": NOT_IN_RESEARCH} for k, v in CASES.items() if k not in ids
    ]


def weights(scen: list[dict]) -> tuple[dict | None, str | None]:
    """Probability by case id, or None and the reason. Weights come only from the research:
    an extra case without one counts 0 (decision 248); a standard case without one, while
    others have one, leaves the set unweighted rather than guessing its share. Cases
    explicitly outside the research distribution have no entry in the weight map."""
    scen = [s for s in scen if not s.get("excluded_from_weighting")]
    given = {s["id"]: s["probability"] for s in scen if s["probability"] is not None}
    if not given:
        return None, NO_PROBABILITIES
    unweighted = [s["label"] for s in scen if s["id"] in CASES and s["id"] not in given]
    if unweighted:
        return None, f"No probability in research for {', '.join(unweighted)}"
    total = sum(given.values())
    if abs(total - 1) > 1e-6:
        return None, f"scenario probabilities sum to {total:.3f}, not 1"
    return {s["id"]: given.get(s["id"], 0.0) for s in scen}, None


def weighted_return(w: dict | None, returns: dict) -> float | None:
    """Probability-weighted return; None when unweighted or a weighted case has no return."""
    if w is None or any(returns.get(case_id) is None for case_id, weight in w.items() if weight):
        return None
    return sum(weight * returns[case_id] for case_id, weight in w.items() if weight)


def _asof(rows, d):
    best = None
    for x, v in rows:
        if d is None or x <= d:
            best = (x, v)
    return best


def run(conn: sqlite3.Connection, company: Company, sf: ScenarioFile, rules_fw: dict) -> dict:
    t = company.config.ticker
    n = sf.horizon_years
    notes: list[str] = []
    store = Store(conn, t)

    # entry price, Treasury
    if sf.entry_price is not None:
        entry, entry_src = sf.entry_price, f"[L] scenarios.yaml (as of {sf.as_of})"
    else:
        px = _asof(adjusted(conn, t), sf.as_of)
        entry, entry_src = (px[1], f"close {px[0]}") if px else (None, "no price")
    if sf.treasury_10y is not None:
        tsy, tsy_src = sf.treasury_10y / 100, "[L] scenarios.yaml"
    else:
        row = _asof(load_treasury(conn), sf.as_of)
        if row and sf.as_of and (sf.as_of - row[0]).days > 10:
            row = None  # a stale yield would silently move the lines
        tsy, tsy_src = (
            (row[1] / 100, f"FRED DGS10 {row[0]}")
            if row
            else (None, f"no DGS10 within 10 days of {sf.as_of}: run `terminal treasury`")
        )

    # FY0 base
    eps0, eps0_src = sf.base.owner_eps, sf.base.source or "[L] scenarios.yaml"
    if eps0 is None:
        oy = fw.owner_eps_year(conn, company, sf.base_year)
        eps0 = oy.owner_eps
        eps0_src = (
            f"Phase 3 FY{sf.base_year} owner EPS"
            + (" (includes estimates)" if oy.estimated else "")
            if eps0 is not None
            else f"open: FY{sf.base_year} needs consensus EPS for {', '.join(oy.missing)}"
        )
    flat, cash = sf.base.dividend_per_share, sf.cash_dividends()
    cash_field = "dividend_path" if flat is None else "dividend_per_share"
    payout, payout_src = (
        (None, f"[L] scenarios.yaml base.{cash_field}")
        if cash is not None
        else payout_ratio(store, eps0, sf.base.dividend_payout)
    )
    default_nc = sf.base.non_core_per_share or 0.0
    uses_drivers = any(x.drivers is not None for x in sf.scenarios)
    rev0 = sf.base.revenue_musd * 1e6 if sf.base.revenue_musd else None
    if rev0 is None:
        p = [x for x in ttm(store, "revenue") if x.value is not None]
        rev0 = p[-1].value if p else None
        if p and uses_drivers:
            notes.append(f"FY0 revenue = TTM revenue to {p[-1].fiscal_period} [derived]")
    sh0 = sf.base.diluted_shares_m * 1e6 if sf.base.diluted_shares_m else None
    if sh0 is None:
        p = [x for x in store.series("diluted_shares") if x.value]
        sh0 = p[-1].value if p else None
        if p and uses_drivers:
            notes.append(f"FY0 shares = diluted shares {p[-1].fiscal_period} [cf]")

    # exit-multiple rules
    trend = fw.trend_tripwire(conn, t, rules_fw)
    caps = []
    if sf.rules.own_history_cap is not None:
        caps.append((sf.rules.own_history_cap, "own-history cap"))
    if sf.rules.dead_anchor_cap is not None and trend.get("status") == "met":
        caps.append((sf.rules.dead_anchor_cap, "dead-anchor cap (trend tripwire met)"))

    def applied(m):
        if m is None:
            return None, ""
        why = ""
        for c, name in caps:
            if m > c:
                m, why = c, name
        return m, why

    scen = []
    for s in ordered(sf.scenarios):
        path = None
        if s.drivers is not None:
            if rev0 is None or sh0 is None or entry is None:
                eps_n, src = None, "drivers need FY0 revenue, shares and an entry price"
            else:
                path = project(s.drivers, rev0, sh0, entry, n)
                eps_n, src = path[-1]["owner_eps"], "drivers"
        else:
            eps_n, src = s.fy_end_owner_eps, s.source or "[L] direct input"
        m, why = applied(s.exit_multiple)
        case_cash = sf.cash_dividends(s)
        if path is not None:
            divs = dividends(payout, [y["owner_eps"] for y in path], cash=case_cash)
        else:
            divs = dividends(payout, eps_path(eps0, eps_n, n), cash=case_cash) if eps_n else []
        # Resolve once for every consumer; zero deliberately does not inherit (decision 294).
        case_nc = default_nc if s.non_core_per_share is None else s.non_core_per_share
        grid = {
            str(int(x) if float(x).is_integer() else x): irr(
                entry, x * eps_n + case_nc, n, divs
            )
            if eps_n and entry
            else None
            for x in sf.rules.exit_multiples
        }
        stated = {"exit_price": s.exit_price} if s.exit_price is not None else {}
        value = exit_value(
            {"applied_multiple": m, "fy_end_owner_eps": eps_n, **stated}, case_nc
        )
        scen.append(
            {
                "id": s.id,
                "label": s.label or s.id,
                "case": CASES.get(s.id),
                "probability": s.probability,
                **({"excluded_from_weighting": True} if s.excluded_from_weighting else {}),
                "fy_end_owner_eps": eps_n,
                "non_core_per_share": case_nc,
                "eps_source": src,
                "eps_cagr": irr(eps0, eps_n, n) if eps0 and eps_n else None,
                "exit_multiple": s.exit_multiple,
                "applied_multiple": m,
                **stated,
                "cap": why,
                "dividends": divs,
                **({"own_dividends": True} if s.dividend_path is not None else {}),
                "irr": irr(entry, value, n, divs),
                "irr_grid": grid,
                "entry_for_target": {
                    k: price_for_return(
                        float(k) * eps_n + case_nc, sf.rules.target_return, n, divs
                    )
                    for k in grid
                }
                if eps_n
                else {},
                "re_rating_irr": irr(
                    entry, sf.rules.re_rating_test * eps_n + case_nc, n, divs
                )
                if sf.rules.re_rating_test and eps_n and entry
                else None,
                "path": path,
            }
        )
    w, probability_note = weights(scen)
    if probability_note and probability_note != NO_PROBABILITIES:
        notes.append(probability_note)
    weighted = weighted_return(w, {s["id"]: s["irr"] for s in scen})

    base = next((s for s in scen if s["id"] == "base"), None)
    base_case_nc = base["non_core_per_share"] if base else default_nc
    if any(s["non_core_per_share"] for s in scen):
        held = "at the exit" if sf.base.non_core_grows else "held flat"
        notes.append(f"exit price = multiple x owner EPS + each case's stakes per share {held}")
    lines = {}
    if base and base["fy_end_owner_eps"] and tsy is not None:
        for m in sf.rules.line_multiples:
            ex = m * base["fy_end_owner_eps"] + base_case_nc
            lines[str(int(m) if float(m).is_integer() else m)] = {
                "trim": price_for_return(ex, tsy + sf.rules.trim_spread, n, base["dividends"]),
                "sell_most": price_for_return(ex, tsy, n, base["dividends"]),
            }
    reverse = []
    if entry and eps0:
        for r in sf.rules.required_returns:
            for m in sf.rules.line_multiples:
                reverse.append(
                    {
                        "required_return": r,
                        "multiple": m,
                        "implied_eps_cagr": implied_growth(
                            entry, r, m, eps0, n, payout, base_case_nc, cash=cash
                        ),
                    }
                )
    stress = []
    by_id = {s["id"]: s for s in scen}
    for st in sf.stress:
        if st.scenario:
            eps_n = by_id.get(st.scenario, {}).get("fy_end_owner_eps")
        else:
            eps_n = eps0 * (1 + (st.eps_change or 0.0)) if eps0 else None
        sdivs = dividends(payout, eps_path(eps0, eps_n, n), cash=cash) if eps_n else []
        stress.append(
            {
                "id": st.id,
                "label": st.label,
                "fy_end_owner_eps": eps_n,
                "irr": {
                    str(int(m) if float(m).is_integer() else m): irr(
                        entry, m * eps_n + base_case_nc, n, sdivs
                    )
                    if eps_n and entry
                    else None
                    for m in sf.stress_multiples
                },
            }
        )
    today = today_view(conn, t, store, eps0, scen, sf, rules_fw, base_case_nc, w)
    sens = sensitivity(
        eps0,
        entry,
        n,
        sf.rules.target_return,
        rules_fw.get("sensitivity") or {},
        payout,
        base_case_nc,
        cash=cash,
    )
    return {
        **(
            {"presentation_basis": sf.presentation_basis.model_dump()}
            if sf.presentation_basis
            else {}
        ),
        "today": today,
        "sensitivity": sens,
        "as_of": sf.as_of,
        "base_year": sf.base_year,
        "end_year": sf.base_year + n,
        "horizon": n,
        "entry_price": entry,
        "entry_source": entry_src,
        "treasury": tsy,
        "treasury_source": tsy_src,
        "eps0": eps0,
        "eps0_source": eps0_src,
        "dividend_payout": payout,
        **({"dividend_per_share": flat} if flat is not None else {}),
        **({"dividend_path": sf.base.dividend_path} if sf.base.dividend_path is not None else {}),
        "dividend_source": payout_src,
        "non_core_per_share": base_case_nc,
        **({"non_core_today_per_share": default_nc} if sf.base.non_core_grows else {}),
        "trend_status": trend.get("status"),
        "rules": sf.rules.model_dump(),
        "scenarios": scen,
        "missing_cases": missing_cases(sf.scenarios),
        "weighted_irr": weighted,
        "probability_note": probability_note,
        "lines": lines,
        "reverse_dcf": reverse,
        "stress": stress,
        "notes": notes,
        "source": sf.source,
    }
