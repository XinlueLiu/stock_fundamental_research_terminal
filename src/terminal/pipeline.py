"""The steps the CLI runs: fetch, build, check."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from terminal.checks import breadth_checks, framework_checks, market, report, rules
from terminal.company import Company, load_company
from terminal.config import Paths, sec_user_agent
from terminal.normalize.build import (
    Builder,
    FactIndex,
    load_manual_inputs,
    write,
    write_reported_currency,
)
from terminal.sec.client import SecClient
from terminal.sec.facts import fetch_companyfacts, store_facts
from terminal.store import connect


@dataclass
class Context:
    paths: Paths
    company: Company
    conn: sqlite3.Connection

    @property
    def ticker(self) -> str:
        return self.company.config.ticker


def open_context(paths: Paths, ticker: str) -> Context:
    company = load_company(paths.company_dir(ticker))
    return Context(paths, company, connect(paths.db))


def fetch(ctx: Context, refresh: bool = False, client: SecClient | None = None) -> dict:
    if not ctx.company.config.sec_filer:
        # Nothing on EDGAR (decision 121): the facts are the typed ones `build` loads.
        out = {"seen": 0, "new": 0, "total": 0, "network_calls": 0, "cache_hits": 0}
        out["note"] = "no SEC filer: figures come from filed_quarters.yaml"
    else:
        client = client or SecClient(ctx.paths.sec_cache, sec_user_agent())
        cfg = ctx.company.config
        payload = fetch_companyfacts(client, cfg.cik, refresh=refresh)
        counts = store_facts(ctx.conn, ctx.ticker, payload)
        for extra in cfg.fact_ciks:
            # The same entity under another CIK: one fact per period still wins (latest by
            # filing date), and only facts on the company's own basis are read (decision 270)
            more = fetch_companyfacts(client, extra, refresh=refresh)
            c = store_facts(ctx.conn, ctx.ticker, more, (cfg.taxonomy, "dei"))
            counts = {"seen": counts["seen"] + c["seen"], "new": counts["new"] + c["new"]}
            counts["total"] = c["total"]
        out = {**counts, "network_calls": client.network_calls, "cache_hits": client.cache_hits}
    if ctx.company.config.fx_series:
        import httpx

        from terminal.prices.treasury import TreasuryAccessError

        try:
            out["fx"] = fx_rates(ctx, refresh=refresh)
        except (TreasuryAccessError, httpx.HTTPError) as e:
            # FRED's URL is fixed, so a failure is on FRED's side (a 403 to GitHub's runners
            # since 2026-12-19): the SEC facts above are stored and the stored rates are kept
            out["fx_error"] = f"{ctx.company.config.fx_series}: {e}"
    return out


def fx_rates(ctx: Context, refresh: bool = False, transport=None) -> dict:
    """The FRED daily exchange rate a foreign filer is translated with (decision 109),
    stored beside the Treasury series (same table, own series id)."""
    from terminal.prices import treasury as tr
    from terminal.prices.store import save_treasury

    series = ctx.company.config.fx_series
    text, net = tr.fetch_csv(
        ctx.paths.data / "cache" / "fred", series=series, refresh=refresh, transport=transport
    )
    rows = tr.parse(text, series)
    save_treasury(ctx.conn, series, rows, "FRED")
    return {"series": series, "rows": len(rows), "last": rows[-1] if rows else None}


def build(ctx: Context) -> dict:
    from terminal.judgment.estimates import load_into_manual_inputs

    n_manual = load_manual_inputs(ctx.conn, ctx.company)
    n_manual += load_into_manual_inputs(ctx.conn, ctx.ticker, ctx.company.estimates)
    from terminal.sec.facts import store_archive_facts

    cfg = ctx.company.config
    if cfg.sec_filer:
        store_archive_facts(  # company-specific concepts (decisions 100 and 204)
            ctx.conn, ctx.ticker, cfg.cik, ctx.paths.sec_cache, cfg.archive_concepts()
        )
    from terminal.sec.typed import store_typed_facts

    store_typed_facts(  # quarters typed from reports without XBRL (TSMC; decision 110)
        ctx.conn,
        ctx.ticker,
        ctx.paths.company_dir(ctx.ticker) / "filed_quarters.yaml",
        cfg.currency,
        cfg.fiscal_year_end,
        cfg.taxonomy,
        typed_first=bool(cfg.typed_first),
    )
    idx = FactIndex(ctx.conn, ctx.ticker, cfg.fact_exclusions)
    result = Builder(idx, ctx.company).build()
    local = result if cfg.currency != "USD" else None
    if local is not None:
        result = _translated(ctx, result)
    n = write(ctx.conn, ctx.ticker, result)
    write_reported_currency(ctx.conn, ctx.ticker, local, cfg.currency)
    from terminal.judgment.thesis import load_decisions

    load_decisions(ctx.conn, ctx.company)
    return {
        "rows": n,
        "quarters": len(result.quarters),
        "manual_inputs": n_manual,
        "restatements": len(result.restatements),
    }


def _translated(ctx: Context, result):
    """A foreign filer's build in US$ per ADR (decision 109). The rates come from `fetch`."""
    from terminal.normalize.fx import Rates, translate
    from terminal.prices.store import load_treasury

    cfg = ctx.company.config
    rows = load_treasury(ctx.conn, cfg.fx_series)
    if not rows:
        raise RuntimeError(
            f"{ctx.ticker} reports in {cfg.currency}: no {cfg.fx_series} rates stored; "
            f"run `terminal fetch {ctx.ticker}` first"
        )
    if cfg.fx_inverted:  # quoted US$ per unit (DEXUSEU; decision 123): units per US$
        rows = [(d, 1 / v) for d, v in rows if v]
    return translate(result, Rates.of(cfg.fx_series, rows), cfg.currency, cfg.adr_ratio)


def framework(ctx: Context) -> dict:
    from terminal.metrics.framework import load_framework

    return load_framework(ctx.paths.framework)


def golden_path(paths: Paths, ticker: str) -> Path:
    return paths.golden / f"{ticker.lower()}.yaml"


def check(ctx: Context) -> tuple[str, list[rules.CheckResult], Path]:
    gold = rules.load_golden(golden_path(ctx.paths, ctx.ticker))
    results = rules.run_all(
        ctx.conn,
        ctx.ticker,
        gold,
        ctx.company.config.rounding_tolerances,
        ctx.company.config.bases,
        in_diluted_eps(ctx.company),
        ctx.company.config.fact_exclusions,
    )
    results += market.price_checks(ctx.conn, ctx.company)
    results += market.treasury_checks(ctx.conn)
    results += market.marketwatch_checks(
        ctx.conn,
        ctx.company,
        ctx.paths.data,
        (framework(ctx).get("verification") or {}).get("tolerance", 0.005),
    )
    results += framework_checks.owner_eps_rebuild(
        ctx.conn, ctx.ticker, ctx.company.config.rounding_tolerances, in_diluted_eps(ctx.company)
    )
    results += framework_checks.buyback_price_range(ctx.conn, ctx.ticker)
    results += framework_checks.tax_rate_tieout(
        ctx.conn,
        ctx.ticker,
        ctx.company.config.bases,
        ctx.company.config.fact_exclusions,
        ctx.company.config.concept_overrides,
    )
    results += exclusion_results(ctx)
    results += framework_checks.golden_phase3(ctx.conn, ctx.company, gold, framework(ctx))
    results += framework_checks.golden_phase4(gold, valuation_view(ctx))
    results += breadth_check_results(ctx, gold)
    results += verification(ctx)["results"]
    run_id = report.new_run_id()
    report.log(ctx.conn, run_id, ctx.ticker, results)
    text = report.render(ctx.ticker, run_id, results)
    path = report.write_report(ctx.paths.reports, ctx.ticker, run_id, text)
    return run_id, results, path


def in_diluted_eps(company: Company) -> dict[str, float]:
    """Fiscal period -> USD that adjustments.yaml says the company already took out of net
    income for its diluted EPS numerator (in_diluted_eps_musd, decision 156)."""
    out: dict[str, float] = {}
    for a in company.adjustments:
        if a.in_diluted_eps_musd:
            out[a.period] = out.get(a.period, 0.0) + a.diluted_eps_part_usd()
    return out


def exclusion_results(ctx: Context) -> list[rules.CheckResult]:
    """One row per company.yaml fact exclusion: pass when it matches a filed fact (so the
    build left that fact out), flag when nothing matches any more (stale or mistyped)."""
    ex = ctx.company.config.fact_exclusions
    if not ex:
        return []
    hit = {id(e) for e, _ in FactIndex(ctx.conn, ctx.ticker, ex).excluded}
    out = []
    for e in ex:
        period = f"{e.start}..{e.end}" if e.start else str(e.end)
        out.append(
            rules.CheckResult(
                "verify_fact_exclusion",
                e.concept,
                None,
                e.value,
                None,
                "pass" if id(e) in hit else "flag",
                (
                    f"{e.concept} {period} = {e.value:,.0f} "
                    + (
                        "(re-filed) left out, first-filed value kept "
                        if e.first_filed
                        else "excluded from the build "
                    )
                    + f"(company.yaml, {e.decided or 'undated'}): {e.reason}"
                )
                if id(e) in hit
                else f"exclusion matches no filed fact ({e.concept} {period} = {e.value:,.0f})",
            )
        )
    return out


# Daily prices start on Jan 1 this many years back, whatever year the fundamentals start:
# enough for a 10-year price CAGR on any day of the year (decision 256). A stock listed later
# starts at its listing (Tiingo returns what it has).
PRICE_HISTORY_YEARS = 11


def price_start(today: date) -> date:
    return date(today.year - PRICE_HISTORY_YEARS, 1, 1)


def prices(ctx: Context, refresh: bool = False, provider=None) -> dict:
    from terminal.prices.store import save_prices
    from terminal.prices.tiingo import Tiingo

    provider = provider or Tiingo(ctx.paths.data / "cache" / "prices" / "tiingo")
    calls_before = getattr(provider, "network_calls", 0)  # `update` shares one session
    start = price_start(_today())
    bars = provider.daily(ctx.ticker, start, refresh=refresh)
    n = save_prices(ctx.conn, ctx.ticker, bars, provider.name)
    bench = (framework(ctx).get("benchmark") or {}).get("ticker")
    if bench and bench != ctx.ticker:  # for beta
        save_prices(ctx.conn, bench, provider.daily(bench, start, refresh=refresh), provider.name)
    return {
        "bars": n,
        "first": bars[0].date if bars else None,
        "last": bars[-1].date if bars else None,
        "network_calls": getattr(provider, "network_calls", 0) - calls_before,
    }


def treasury(ctx: Context, refresh: bool = False, transport=None) -> dict:
    from terminal.prices import treasury as tr
    from terminal.prices.store import save_treasury

    text, net = tr.fetch_csv(
        ctx.paths.data / "cache" / "fred", refresh=refresh, transport=transport
    )
    rows = tr.parse(text)
    save_treasury(ctx.conn, tr.SERIES, rows, "FRED")
    return {"rows": len(rows), "last": rows[-1] if rows else None, "network": net}


def framework_view(ctx: Context) -> dict:
    """Everything Phase 3 computes for one company, for the CLI and the dashboard."""
    from terminal.judgment import thesis as th
    from terminal.metrics import framework as fw
    from terminal.metrics import valuation
    from terminal.prices.store import adjusted

    rules_ = framework(ctx)
    px = adjusted(ctx.conn, ctx.ticker)
    price = px[-1][1] if px else None
    lq = fw.latest_quarter(ctx.conn, ctx.ticker)
    year = int(lq[:4]) if lq else None
    readings = th.tripwires(ctx.conn, ctx.company)
    return {
        "price": price,
        "price_date": px[-1][0] if px else None,
        "owner_years": [fw.owner_eps_year(ctx.conn, ctx.company, y) for y in (year - 1, year)]
        if year
        else [],
        "gates": fw.quality_gates(ctx.conn, ctx.company, rules_, price),
        "spread": fw.spread_rule(
            valuation.history(
                ctx.conn, ctx.ticker, clean=True, start=ctx.company.config.multiples_start
            )
            if px
            else [],
            ctx.company,
            rules_,
        ),
        "buybacks": fw.buybacks(ctx.conn, ctx.ticker),
        "trend": fw.trend_tripwire(ctx.conn, ctx.ticker, rules_),
        "tripwires": readings,
        "premises": th.premises(ctx.company, readings),
        # graded against the latest close: process and outcome are logged separately, so
        # passes can be graded for over-caution as well as buys for mistakes
        "decisions": [
            {
                **d.model_dump(),
                "since": price / d.price - 1 if price and d.price else None,
            }
            for d in ctx.company.decisions
        ],
        "not_verified": th.not_verified(ctx.conn, ctx.company),
        "manual_kpis": ctx.company.manual_kpis,
    }


def valuation_view(ctx: Context) -> dict | None:
    """Phase 4 engine output, or None when the company has no scenarios.yaml."""
    from terminal.valuation.scenarios import load_scenarios, run

    sf = load_scenarios(ctx.paths.company_dir(ctx.ticker))
    if sf is None:
        return None
    return run(ctx.conn, ctx.company, sf, framework(ctx))


def technicals_view(ctx: Context, today: date | None = None) -> dict | None:
    """Technical map (framework 7.3) from the stored daily bars; None without prices."""
    from terminal.judgment.position import releases
    from terminal.metrics import technicals
    from terminal.prices.store import load_bars

    bars = load_bars(ctx.conn, ctx.ticker)
    if not bars:
        return None
    return technicals.compute(
        bars,
        [(s.effective, s.ratio) for s in ctx.company.config.splits],
        framework(ctx).get("technicals"),
        valuation_view(ctx),
        ctx.company.thesis.tranches,
        releases(ctx.conn, ctx.ticker),
        today or _today(),
    )


# What the SEC steps return for a company with nothing on EDGAR (decision 121).
_NO_SEC = {"network_calls": 0, "cache_hits": 0, "note": "no SEC filer: skipped"}


def _form4_indexes(
    ctx: Context, client: SecClient, cik: str, rows: list[dict], refresh: bool
) -> list[tuple[str, list[dict]]]:
    """The filing indexes Form 4s are read from: the company's own, then each of
    `form4_ciks` (the issuer CIK after a re-domicile; BN's new parent, whose insiders file
    under 0002161815 while its 40-F history stays under 0001001085). Only Form 4s are taken
    from the extra indexes; news and print dates keep to the company's own."""
    from terminal.sec import archive as ar
    from terminal.sec import filings as fl

    out = [(cik, rows)]
    for extra in ctx.company.config.form4_ciks:
        payload = fl.fetch_submissions(client, extra, refresh=refresh)
        out.append((extra, ar.all_filing_rows(client, payload)))
    return out


def filings(
    ctx: Context,
    refresh_index: bool = True,
    client: SecClient | None = None,
    since: date | None = None,
) -> dict:
    """Phase 5 filings pass: the EDGAR filing index (re-fetched: it grows with each filing),
    every Form 4 since `since` (default: `insiders.years` in framework.yaml), and the
    headcount sentence from the latest annual report (10-K, 20-F or 40-F). Filed documents are
    cached forever."""
    from datetime import timedelta

    from terminal.sec import archive as ar
    from terminal.sec import filings as fl
    from terminal.sec import form4, sixk

    if not ctx.company.config.sec_filer:
        nothing = {"filings": 0, "form4_docs": 0, "insider_lines": 0, "headcount": None}
        return {**_NO_SEC, **nothing, "earnings_6k": 0, "unread_6k": []}
    client = client or SecClient(ctx.paths.sec_cache, sec_user_agent())
    cik = ctx.company.config.cik
    payload = fl.fetch_submissions(client, cik, refresh=refresh_index)
    # The full index, not only the `recent` block: for heavy Form 4 filers that block ends a
    # year or two back (GOOGL 2023-11), which cut the earnings markers and news short.
    rows = ar.all_filing_rows(client, payload)
    fl.store_filings(ctx.conn, ctx.ticker, rows)
    years = (framework(ctx).get("insiders") or {}).get("years", 3)
    since = since or (_today() - timedelta(days=round(365.25 * years)))
    ctx.conn.execute("DELETE FROM insider_trades WHERE ticker=?", (ctx.ticker,))
    ctx.conn.execute(
        "DELETE FROM filing_text_facts WHERE ticker=? AND key='form4_other_issuer'", (ctx.ticker,)
    )
    n_docs = n_lines = 0
    for f4_cik, f4_rows in _form4_indexes(ctx, client, cik, rows, refresh_index):
        for f in f4_rows:
            if f["form"] not in ("4", "4/A") or date.fromisoformat(f["filed"]) < since:
                continue
            body = fl.fetch_doc(client, f4_cik, f["accession"], f["primary_doc"])
            trades = form4.parse(body, f["accession"], f["filed"], issuer_cik=f4_cik)
            # Kept so an empty insider list can say why (BAM: every one is BAM as an owner).
            if not trades and (other := form4.other_issuer(body, f4_cik)):
                key, acc = "form4_other_issuer", f["accession"]
                fl.store_text_fact(ctx.conn, ctx.ticker, key, None, other, acc, f["filed"])
            n_lines += form4.store(ctx.conn, ctx.ticker, trades)
            n_docs += 1
    annual = max(
        (f for f in rows if f["form"] in fl.ANNUAL_FORMS), key=lambda f: f["filed"], default=None
    )
    hc = None
    if annual:
        hc = fl.annual_headcount(client, cik, annual)
        ctx.conn.execute(
            "DELETE FROM filing_text_facts WHERE ticker=? AND key='headcount'", (ctx.ticker,)
        )
        if hc:
            fl.store_text_fact(
                ctx.conn,
                ctx.ticker,
                "headcount",
                hc[0],
                hc[1],
                annual["accession"],
                annual["filed"],
            )
    # A 6-K names no items, so a foreign issuer's earnings releases are read from their own
    # words, over the price window the earnings reactions use (sec/sixk.py).
    unread: list[str] = []
    releases = sixk.releases(
        client, cik, rows, price_start(_today()), ctx.company.config.fiscal_year_end, unread
    )
    sixk.store(ctx.conn, ctx.ticker, releases)
    # Commit whatever this pass changed, whether or not a 10-K or a Form 4 was found: the
    # insider_trades delete above opens a write transaction, and left open it held the lock,
    # so the next step of `terminal run` failed with "database is locked" (MSFT with no
    # headcount sentence; ASML, a 20-F filer with no 10-K and no Form 4s; decision 164).
    ctx.conn.commit()
    return {
        "filings": len(rows),
        "form4_docs": n_docs,
        "insider_lines": n_lines,
        "headcount": hc[0] if hc else None,
        "earnings_6k": len(releases),
        "unread_6k": unread,
        "network_calls": client.network_calls,
        "cache_hits": client.cache_hits,
    }


def archive(
    ctx: Context,
    client: SecClient | None = None,
    since: date | None = None,
    refresh_index: bool = True,
) -> dict:
    """Phase 6: download every 10-K, 10-Q and earnings 8-K since `since` (default:
    `archive.years` in framework.yaml) that the archive does not hold yet, then read the
    operating KPIs from the archived XBRL instances."""
    from datetime import timedelta

    from terminal.metrics import kpis
    from terminal.sec import archive as ar
    from terminal.sec import filings as fl

    if not ctx.company.config.sec_filer:
        return {
            **_NO_SEC,
            **dict.fromkeys(
                ("new_filings", "refilled", "new_documents", "filings", "documents"), 0
            ),
            "megabytes": 0,
            "kpis": 0,
            "text_kpis": 0,
        }
    client = client or SecClient(ctx.paths.sec_cache, sec_user_agent())
    cik = ctx.company.config.cik
    payload = fl.fetch_submissions(client, cik, refresh=refresh_index)
    rows = ar.all_filing_rows(client, payload)
    years = (framework(ctx).get("archive") or {}).get("years", 10)
    since = since or (_today() - timedelta(days=round(365.25 * years)))
    counts = ar.update(client, ctx.conn, ctx.ticker, cik, rows, since)
    from terminal.metrics import textkpis

    cfg = kpis.load_config(ctx.paths.company_dir(ctx.ticker))
    counts["kpis"] = kpis.build(ctx.conn, ctx.paths.sec_cache, ctx.ticker, cik, cfg)
    tm = cfg.text_metrics if cfg else []
    counts["text_kpis"] = textkpis.build(ctx.conn, ctx.paths.sec_cache, ctx.ticker, cik, tm)
    counts["network_calls"] = client.network_calls
    counts["cache_hits"] = client.cache_hits
    return counts


def verification(ctx: Context) -> dict:
    """Phase 6: filing tie-out, identities and third-party cross-checks."""
    from terminal.checks import verify
    from terminal.normalize.shares import split_factor

    cik = ctx.company.config.cik
    splits = ctx.company.config.splits
    tie = []  # no SEC filer (decision 121): typed figures are tied out by their own tests
    if ctx.company.config.sec_filer:
        tie = verify.filing_tieout(
            ctx.conn,
            ctx.paths.sec_cache,
            ctx.ticker,
            cik,
            lambda d: split_factor(d, splits),
            ctx.company.config.bases,
            ctx.company.config.fact_exclusions,
            ctx.company.config.concept_overrides,
        )
    ident = verify.identities(ctx.conn, ctx.ticker)
    rows = []
    for doc in verify.load_crosschecks(ctx.paths.company_dir(ctx.ticker)):
        rows += verify.compare(doc, ctx.conn, ctx.ticker)
    archive_n = ctx.conn.execute(
        "SELECT COUNT(DISTINCT accession), MIN(filed), MAX(filed) FROM archive WHERE ticker=?",
        (ctx.ticker,),
    ).fetchone()
    return {
        "results": tie + ident + verify.crosscheck_results(rows),
        "crosscheck": rows,
        "archive": {"filings": archive_n[0], "first": archive_n[1], "last": archive_n[2]},
    }


def _today() -> date:
    """Today, or TERMINAL_TODAY (YYYY-MM-DD) to reproduce a past run or pin tests."""
    import os

    env = os.environ.get("TERMINAL_TODAY")
    return date.fromisoformat(env) if env else date.today()


def company_view(ctx: Context, today: date | None = None) -> dict:
    """Phase 5, public part: profile, estimates, insiders, news. Nothing private."""
    from datetime import timedelta

    from terminal.judgment import estimates as est
    from terminal.judgment import news
    from terminal.metrics import profile
    from terminal.prices.store import adjusted
    from terminal.sec import form4

    today = today or _today()
    rules_ = framework(ctx)
    px = adjusted(ctx.conn, ctx.ticker)
    price = px[-1][1] if px else None
    ins_cfg = rules_.get("insiders") or {}
    cfg = ctx.company.config
    rows = form4.trades(ctx.conn, ctx.ticker, adr_ratio=cfg.adr_ratio, names=cfg.insider_names)
    as_of = date.fromisoformat(rows[0]["filed"]) if rows else today
    heads = news.headlines(
        ctx.conn,
        ctx.ticker,
        ctx.company.config.cik,
        news.load_manual(ctx.paths.company_dir(ctx.ticker)),
    )
    return {
        "profile": profile.view(ctx.conn, ctx.company, ctx.paths.sec_cache, rules_),
        "estimates": est.view(
            ctx.conn,
            ctx.ticker,
            ctx.company.estimates,
            rules_,
            price,
            today,
            ctx.company.config.bases,
        ),
        "insiders": {
            "summary": form4.summary(rows, max(as_of, today), ins_cfg.get("summary_days", 365)),
            "trades": [
                r for r in rows if date.fromisoformat(r["date"]) >= today - timedelta(days=3 * 366)
            ],
            "codes": form4.CODES,
            "reason": None
            if rows
            else form4.empty_reason(ctx.conn, ctx.ticker, cfg.sec_filer, ins_cfg.get("years", 3)),
        },
        "news": heads,
        "news_reason": None if heads else news.empty_reason(ctx.company.config.sec_filer),
    }


def _companies(paths: Paths) -> dict:
    out = {}
    for d in sorted(paths.companies.iterdir()):
        if (d / "company.yaml").is_file():
            out[d.name] = load_company(d)
    return out


def portfolio_view(ctx: Context, today: date | None = None) -> dict | None:
    from terminal.portfolio import models
    from terminal.portfolio.view import portfolio

    pf, lf = models.load(ctx.paths.portfolio)
    return portfolio(ctx.conn, _companies(ctx.paths), pf, lf, today or _today())


def position_view(ctx: Context, today: date | None = None, company_v: dict | None = None) -> dict:
    """Phase 5, private part: position card, tranches, debates, calendar, tax layer and
    the portfolio. Reads portfolio/ (git-ignored)."""
    from terminal.judgment import position as pos
    from terminal.portfolio import models, tax
    from terminal.portfolio.view import last_close, splits_of

    today = today or _today()
    rules_ = framework(ctx)
    t = ctx.ticker
    price, _ = last_close(ctx.conn, t)
    pf, lf = models.load(ctx.paths.portfolio)
    port = portfolio_view(ctx, today)
    weight = next(
        (h["weight"] for h in (port or {}).get("holdings", []) if h["ticker"] == t),
        0.0 if port else None,
    )
    taxv = wash = None
    if lf is not None and any(x.ticker == t for x in lf.lots):
        accts = pf.accounts if pf else []
        taxv = tax.position(lf, accts, t, splits_of(ctx.conn, t), price, today)
        planned = [
            tr.not_before
            for tr in ctx.company.thesis.tranches
            if tr.action == "buy" and tr.status == "planned" and tr.not_before
        ]
        wash = tax.wash_sale(lf, accts, t, splits_of(ctx.conn, t), planned, today)
    est_v = (company_v or {}).get("estimates")
    return {
        "today": today.isoformat(),
        "price": price,
        "card": pos.card(ctx.company, rules_, price, weight, today),
        "debates": pos.debates(ctx.company, today),
        "calendar": pos.calendar(ctx.conn, ctx.company, rules_, today, est_v, wash),
        "next_print": pos.next_print(ctx.conn, t, today),
        "tax": taxv,
        "wash_sale": wash,
        "portfolio": port,
        "has_private_files": pf is not None or lf is not None,
    }


def breadth_check_results(ctx: Context, gold: dict | None, today: date | None = None) -> list:
    from terminal.portfolio import models
    from terminal.portfolio.view import splits_of
    from terminal.sec import form4

    today = today or _today()
    comp = company_view(ctx, today)
    pos = position_view(ctx, today, comp)
    pf, lf = models.load(ctx.paths.portfolio)
    out = breadth_checks.insider_checks(
        ctx.conn,
        ctx.ticker,
        form4.trades(ctx.conn, ctx.ticker, adr_ratio=ctx.company.config.adr_ratio),
        ctx.company.config.adr_ratio,
    )
    out += breadth_checks.estimate_checks(ctx.company, comp["estimates"])
    out += breadth_checks.lot_checks(lf, pf, [ctx.ticker], lambda t: splits_of(ctx.conn, t), today)
    out += breadth_checks.staleness(ctx.conn, ctx.company)
    g5 = (gold or {}).get("phase5") or {}
    if "next_print" in g5 and g5["next_print"].get("as_of"):
        from terminal.judgment.position import next_print

        # the golden print date is a snapshot: evaluate it as of the spec's date
        pos = pos | {"next_print": next_print(ctx.conn, ctx.ticker, g5["next_print"]["as_of"])}
    out += breadth_checks.golden_phase5(gold, ctx.company, comp, pos)
    return out
