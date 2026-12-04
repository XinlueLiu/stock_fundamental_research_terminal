"""Local research dashboard. Run with `terminal dashboard` (or
`streamlit run src/terminal/dashboard/app.py`)."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from terminal.config import paths
from terminal.dashboard import data as D
from terminal.metrics.growth import RANGES

st.set_page_config(page_title="Research terminal", layout="wide")

BLUE, ORANGE, GREY, GREEN, RED = "#2f6fdf", "#e8833a", "#8a8f98", "#2a9d63", "#d64545"


def bar_with_growth(df: pd.DataFrame, metric: str, title: str, color: str = BLUE):
    k, unit = D.scale(metric)
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    vals = df["value"] / k
    fig.add_bar(
        x=df["period"],
        y=vals,
        name=unit,
        marker_color=color,
        hovertemplate="%{x}<br>%{y:,.3f} " + unit + "<extra></extra>",
    )
    yoy = df["yoy"].astype(float) * 100
    fig.add_scatter(
        x=df["period"],
        y=yoy,
        name="YoY %",
        mode="lines+markers",
        line={"color": ORANGE, "width": 2},
        secondary_y=True,
        connectgaps=False,
        hovertemplate="%{x}<br>YoY %{y:+.1f}%<extra></extra>",
    )
    held = df[df["held"].notna()]
    if not held.empty:
        fig.add_scatter(
            x=held["period"],
            y=[0] * len(held),
            mode="markers",
            name="held",
            marker={"symbol": "x", "color": RED, "size": 10},
            text=held["held"],
            hovertemplate="%{x}: %{text}<extra></extra>",
        )
    fig.update_layout(
        title={"text": title, "font": {"size": 15}},
        height=300,
        margin={"l": 10, "r": 10, "t": 40, "b": 10},
        showlegend=False,
        bargap=0.25,
    )
    fig.update_yaxes(title_text=unit, secondary_y=False)
    fig.update_yaxes(title_text="YoY %", secondary_y=True, showgrid=False, zeroline=True)
    return fig


def growth_caption(g: dict, view: str) -> str:
    if g and g.get("reason"):
        return g["reason"]
    if not g or g.get("change") is None:
        return "Not enough periods in range for growth."
    parts = [f"{g['from']} → {g['to']}: {D.fmt_pct(g['change'])}"]
    if g.get("cagr") is not None:
        parts.append(f"CAGR {D.fmt_pct(g['cagr'])}")
    if g.get("latest_yoy") is not None:
        lag = "vs prior year" if view == "annual" else "vs same period a year earlier"
        parts.append(f"latest YoY {D.fmt_pct(g['latest_yoy'])} ({lag})")
    return " · ".join(parts)


def chart(d, metric, view, clean, rng, conv, title=None, color=BLUE):
    df = D.series(d, metric, view, clean, rng, conv)
    st.plotly_chart(
        bar_with_growth(df, metric, title or D.label(metric), color),
        width="stretch",
        config={"displayModeBar": False},
    )
    st.caption(growth_caption(D.range_growth(df, view), view))


def multi_chart(d, metrics: dict[str, str], view, clean, rng, title, kind="bar", pct_of=None):
    fig = go.Figure()
    colors = [BLUE, ORANGE, GREEN, GREY, RED]
    for i, (m, name) in enumerate(metrics.items()):
        df = D.series(d, m, view, clean, rng)
        y = df["value"]
        if pct_of:
            base = D.series(d, pct_of, view, clean, rng)["value"]
            y = y / base * 100
        else:
            y = y / D.scale(m)[0]
        if kind in ("bar", "stack"):
            fig.add_bar(x=df["period"], y=y, name=name, marker_color=colors[i % 5])
        else:
            fig.add_scatter(
                x=df["period"], y=y, name=name, mode="lines+markers", line={"color": colors[i % 5]}
            )
    fig.update_layout(
        title={"text": title, "font": {"size": 15}},
        height=300,
        barmode="stack" if kind == "stack" else "group",
        margin={"l": 10, "r": 10, "t": 40, "b": 10},
        legend={"orientation": "h", "y": -0.2},
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


# ---- sidebar --------------------------------------------------------------------------
P = paths()
tickers = D.companies(P)
if not tickers:
    st.error("No companies found. Run from the project folder.")
    st.stop()
with st.sidebar:
    st.header("Research terminal")
    ticker = st.selectbox("Company", tickers)
    view_label = st.radio("Fundamentals view", list(D.VIEWS), index=1, horizontal=True)
    basis = st.radio(
        "Basis",
        ["As reported", "Clean"],
        horizontal=True,
        help="Clean removes the one-time items in adjustments.yaml.",
    )
    conv = st.radio(
        "Per-share TTM convention",
        ["a", "b"],
        horizontal=True,
        help="a: sum of quarterly per-share values on diluted shares. "
        "b: TTM total / cover-page shares (Qualtrim).",
    )
    st.caption(
        "Prices are daily closes, split-adjusted. 1D is the last close against the close before it."
    )

view = D.VIEWS[view_label]
clean = basis == "Clean"
d = D.load(P, ticker)
cfg = d.ctx.company.config
if not D.is_built(d):
    st.warning(
        f"No built data for {ticker} yet. In the project folder run "
        f"`uv run terminal run {ticker}` (fetch + build + Treasury + prices + check), then "
        "reload this page."
    )
    st.stop()
rng = st.segmented_control("Range", RANGES, default="5Y", label_visibility="collapsed") or "5Y"

# ---- header ---------------------------------------------------------------------------
px, pchg = D.prices(d, rng)
chk = D.check_summary(d)
h1, h2, h3, h4 = st.columns([3, 2, 2, 2])
h1.subheader(f"{cfg.name} ({cfg.ticker})")
if not px.empty:
    h2.metric(
        f"Close {px['date'].iloc[-1]}",
        f"${px['close'].iloc[-1]:,.2f}",
        D.fmt_pct(pchg.get("change"), 2) + f" ({rng})",
    )
    h3.metric(
        f"CAGR ({rng})" if pchg.get("cagr") is not None else "CAGR",
        D.fmt_pct(pchg.get("cagr")) if pchg.get("cagr") is not None else "—",
    )
else:
    h2.info(f"No prices yet: set TIINGO_API_KEY and run `terminal prices {cfg.ticker}`.")
with h4:
    if chk["status"] == "PASS":
        st.success(f"**Checks pass** · {chk['flags']} flags to review", icon="✅")
    elif chk["status"] == "FAIL":
        st.error(f"**{chk['fails']} checks fail**; {chk['held']} values held back", icon="⛔")
    else:
        st.warning("Checks not run: `terminal check`")
    st.caption(f"Last check run {chk['run_id'] or '—'}")

tab_over, tab_fin, tab_val, tab_fw, tab_chk = st.tabs(
    ["Overview", "Financials", "Valuation", "Framework", "Checks"]
)

# ---- overview -------------------------------------------------------------------------
with tab_over:
    left, right = st.columns([3, 2])
    with left:
        if not px.empty:
            fig = go.Figure()
            fig.add_scatter(
                x=px["date"],
                y=px["close"],
                mode="lines",
                name="Close",
                line={"color": BLUE, "width": 2},
                customdata=px["open"],
                hovertemplate="%{x}<br>Close $%{y:,.2f}<br>Open $%{customdata:,.2f}<extra></extra>",
            )
            fig.update_layout(
                height=360,
                margin={"l": 10, "r": 10, "t": 30, "b": 10},
                title=f"Price, {rng} ({D.fmt_pct(pchg.get('change'), 2)})",
            )
            if rng in ("1D", "1W"):
                # A few daily closes: one tick per trading day, no intraday hours.
                fig.update_traces(mode="lines+markers")
                fig.update_xaxes(
                    type="category",
                    tickvals=list(px["date"]),
                    ticktext=[f"{x:%b %d}" for x in px["date"]],
                )
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        else:
            st.info("Price chart appears once prices are loaded.")
        tre, tchg = D.treasury(d, rng)
        if not tre.empty:
            fig = go.Figure()
            fig.add_scatter(
                x=tre["date"],
                y=tre["yield"],
                mode="lines",
                line={"color": GREY, "width": 2},
                hovertemplate="%{x}<br>%{y:.2f}%<extra></extra>",
            )
            fig.update_layout(
                height=220,
                margin={"l": 10, "r": 10, "t": 30, "b": 10},
                title=f"10-year Treasury (FRED DGS10): {tchg['latest']:.2f}% "
                f"on {tchg['latest_date']}, {tchg['change_bp']:+.0f} bp "
                f"over {rng}",
            )
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        else:
            st.info(
                "No 10-year Treasury data loaded yet. In the project folder run "
                "`uv run terminal treasury` (no key needed), then reload this page."
            )
    with right:
        snap = D.snapshot(d, clean)
        st.markdown("**Metrics**" + (" (clean)" if clean else ""))
        if snap is None:
            st.info(
                "Valuation metrics need prices. Margins, growth and balance sheet are "
                "in Financials."
            )
        else:
            st.caption(
                f"As of {snap['date']}, fundamentals from {snap['basis_quarter']} "
                f"(filed {snap['basis_filed']}). TTM P/E uses reported EPS in both "
                "views; owner EPS arrives in Phase 3."
            )
            rows = [
                ("Market cap", D.fmt_money(snap["market_cap"])),
                ("Enterprise value", D.fmt_money(snap["enterprise_value"])),
                ("P/E (TTM)", D.fmt_x(snap["pe_ttm"])),
                ("P/S (TTM)", D.fmt_x(snap["ps_ttm"])),
                ("EV/EBITDA (TTM)", D.fmt_x(snap["ev_ebitda_ttm"])),
                ("P/B", D.fmt_x(snap["pb"])),
                ("FCF yield", D.fmt_pct(snap["fcf_yield"], 2).lstrip("+")),
                ("SBC-adjusted FCF yield", D.fmt_pct(snap["sbc_adj_fcf_yield"], 2).lstrip("+")),
                ("SBC as % of FCF", D.fmt_pct(snap["sbc_pct_fcf"]).lstrip("+")),
                ("Operating margin (TTM)", D.fmt_pct(snap["operating_margin"]).lstrip("+")),
                ("Net margin (TTM)", D.fmt_pct(snap["net_margin"]).lstrip("+")),
                ("Revenue growth (Q, YoY)", D.fmt_pct(snap["revenue_yoy_q"])),
                ("Earnings growth (Q, YoY)", D.fmt_pct(snap["earnings_yoy_q"])),
                ("Cash", D.fmt_money(snap["cash"])),
                ("Total debt", D.fmt_money(snap["total_debt"])),
                ("Net cash (debt)", D.fmt_money(snap["net_cash"])),
                ("10-year Treasury", D.fmt_pct(snap["treasury_10y"], 2).lstrip("+")),
                ("SBC-adj. FCF yield − 10Y", D.fmt_pct(snap["sbc_adj_fcf_yield_minus_10y"], 2)),
            ]
            st.dataframe(
                pd.DataFrame(rows, columns=["Metric", "Value"]),
                hide_index=True,
                width="stretch",
                height=36 * len(rows) + 38,
            )
        st.markdown("**Qualtrim reconciliation**")
        rec = D.reconciliation(d)
        st.dataframe(
            rec.style.format({"TTM FCF ex-SBC per share": "${:.4f}"}, na_rep="—"),
            hide_index=True,
            width="stretch",
        )
        st.caption(
            "Qualtrim uses convention b on reported numbers. Clean removes the "
            "one-time items in adjustments.yaml."
        )

# ---- financials -----------------------------------------------------------------------
with tab_fin:
    st.caption(
        f"{view_label}, {basis.lower()}, per-share convention {conv}. Ranges under "
        "a year show the last year of filings. Bars: value; line: YoY growth. "
        "A red × marks a value held back by a failing check."
    )
    specs = [
        ("revenue", "Revenue", BLUE),
        ("ebitda", "EBITDA (operating income + D&A)", BLUE),
        ("operating_income", "Operating income", BLUE),
        ("net_income", "Net income", BLUE),
        ("eps_diluted", "Diluted EPS", GREEN),
        ("fcf", "Free cash flow", GREEN),
        ("fcf_ex_sbc", "FCF ex-SBC", GREEN),
        ("fcf_ex_sbc_per_share", "FCF ex-SBC per share", GREEN),
        ("sbc", "Stock-based compensation", ORANGE),
        ("buybacks", "Buybacks", ORANGE),
        ("dividends", "Dividends", ORANGE),
        ("diluted_shares", "Diluted weighted-average shares", GREY),
        ("shares_outstanding", "Shares outstanding (cover page)", GREY),
        ("total_costs", "Total costs and expenses", GREY),
    ]
    for i in range(0, len(specs), 2):
        cols = st.columns(2)
        for col, (m, title, color) in zip(cols, specs[i : i + 2], strict=False):
            with col:
                chart(d, m, view, clean, rng, conv, title, color)
    c1, c2 = st.columns(2)
    with c1:
        multi_chart(
            d, {"cash": "Cash", "total_debt": "Total debt"}, view, clean, rng, "Cash vs debt ($M)"
        )
    with c2:
        multi_chart(
            d,
            {
                "cost_of_revenue": "Cost of revenue",
                "marketing": "Marketing",
                "tech_dev": "Technology & development",
                "g_and_a": "General & administrative",
            },
            view,
            clean,
            rng,
            "Operating expenses ($M)",
            kind="stack",
        )
    multi_chart(
        d,
        {
            "gross_profit": "Gross margin",
            "operating_income": "Operating margin",
            "net_income": "Net margin",
            "fcf": "FCF margin",
        },
        view,
        clean,
        rng,
        "Margins (%)",
        kind="line",
        pct_of="revenue",
    )
    with st.expander("Values and provenance"):
        m = st.selectbox("Metric", sorted(D.UNITS), index=sorted(D.UNITS).index("fcf"))
        df = D.series(d, m, view, clean, rng, conv)
        k, unit = D.scale(m)
        show = df.assign(value=df["value"] / k, yoy=df["yoy"].astype(float) * 100)
        cols = ["period", "end", "value", "yoy", "status", "formula", "held", "null_reason"]
        tbl = show[cols].rename(columns={"value": unit, "yoy": "YoY %"})
        tbl["end"] = pd.to_datetime(tbl["end"]).dt.strftime("%Y-%m-%d")
        st.dataframe(
            tbl.style.format(na_rep="—").format({unit: "{:,.2f}", "YoY %": "{:+.1f}"}, na_rep="—"),
            hide_index=True,
            width="stretch",
        )

# ---- valuation ------------------------------------------------------------------------
with tab_val:
    mh = D.multiples(d, clean, rng)
    if mh.empty:
        st.info("Historical multiples need prices.")
    else:
        st.caption("Point in time: each day uses the latest quarter already filed that day.")
        specs_v = [
            ("pe_ttm", "P/E (TTM)"),
            ("p_fcf_ttm", "P/FCF (TTM)"),
            ("ps_ttm", "P/S (TTM)"),
            ("ev_ebitda_ttm", "EV/EBITDA (TTM)"),
        ]
        for i in range(0, 4, 2):
            cols = st.columns(2)
            for col, (k_, title) in zip(cols, specs_v[i : i + 2], strict=True):
                ser = mh[k_].astype(float)
                fig = go.Figure()
                fig.add_scatter(
                    x=mh["date"],
                    y=ser,
                    mode="lines",
                    line={"color": BLUE},
                    hovertemplate="%{x}<br>%{y:.1f}x<extra></extra>",
                )
                cur, med = ser.dropna().iloc[-1:], ser.median()
                if not pd.isna(med):
                    fig.add_hline(
                        y=med,
                        line_dash="dot",
                        line_color=GREY,
                        annotation_text=f"median {med:.1f}x",
                    )
                now = f"{cur.iloc[0]:.1f}x" if len(cur) else "—"
                vals = ser.dropna()
                if len(vals) > 20:
                    lo, hi = vals.quantile(0.02), vals.quantile(0.98)
                    if vals.max() > 1.5 * hi:
                        # A near-zero denominator (2022 FCF) gives multiples in the
                        # thousands; clip the axis so the rest of the history stays readable.
                        fig.update_yaxes(range=[min(0.0, lo), hi * 1.15])
                        fig.add_annotation(
                            text=f"axis clipped; peak {vals.max():,.0f}x (hover for values)",
                            xref="paper",
                            yref="paper",
                            x=1,
                            y=1,
                            showarrow=False,
                            font={"size": 10, "color": GREY},
                            xanchor="right",
                        )
                fig.update_layout(
                    title=f"{title}: {now}", height=280, margin={"l": 10, "r": 10, "t": 40, "b": 10}
                )
                col.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.caption("A multiple is blank where its denominator is zero or negative.")
        fig = go.Figure()
        fig.add_scatter(
            x=mh["date"],
            y=mh["sbc_adj_fcf_yield"] * 100,
            name="SBC-adj FCF yield",
            line={"color": GREEN},
        )
        fig.add_scatter(
            x=mh["date"], y=mh["treasury_10y"] * 100, name="10-year Treasury", line={"color": GREY}
        )
        fig.update_layout(
            title="SBC-adjusted FCF yield vs 10-year Treasury (%)",
            height=320,
            margin={"l": 10, "r": 10, "t": 40, "b": 10},
            legend={"orientation": "h", "y": -0.2},
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

# ---- framework (Phase 3) --------------------------------------------------------------
STATUS_ICON = {"pass": "✅", "fail": "❌", "report": "ℹ️", "n/a": "⚪"}
with tab_fw:
    fw = D.framework(d)
    st.caption(
        "Your framework, computed: rules from config/framework.yaml, judgment from "
        f"companies/{ticker}/ (adjustments, thesis, manual KPIs, decisions)."
    )
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Owner EPS** (diluted EPS minus after-tax one-offs; sum of quarters)")
        rows = []
        for oy in fw["owner_years"]:
            for q in oy.quarters:
                rows.append(
                    {
                        "period": q.fiscal_period,
                        "EPS": q.eps,
                        "one-offs / sh": q.one_offs,
                        "owner EPS": q.owner_eps,
                        "status": q.status,
                        "source": q.source if q.status == "est" else "",
                    }
                )
            rows.append(
                {
                    "period": f"FY{oy.year}" + (" (est)" if oy.estimated else ""),
                    "EPS": oy.reported_eps,
                    "one-offs / sh": None
                    if oy.owner_eps is None
                    else oy.reported_eps - oy.owner_eps,
                    "owner EPS": oy.owner_eps,
                    "status": "open: needs consensus EPS for " + ", ".join(oy.missing)
                    if oy.missing
                    else "",
                    "source": "",
                }
            )
        st.dataframe(
            pd.DataFrame(rows).style.format(
                {"EPS": "{:.3f}", "one-offs / sh": "{:+.3f}", "owner EPS": "{:.3f}"}, na_rep="—"
            ),
            hide_index=True,
            width="stretch",
        )
    with c2:
        st.markdown("**Quality gates**")
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "": STATUS_ICON.get(g.status, ""),
                        "gate": g.label,
                        "value": "—" if g.value is None else f"{g.value:,.2f}",
                        "limit": "" if g.threshold is None else f"{g.comparison} {g.threshold:g}",
                        "basis": g.basis + (f"; {g.detail}" if g.detail else ""),
                    }
                    for g in fw["gates"]
                ]
            ),
            hide_index=True,
            width="stretch",
        )
    sp = fw["spread"]
    st.markdown("**Spread rule**: real FCF yield (clean TTM FCF minus SBC) minus the 10-year")
    if sp["current"] is None:
        st.info("Needs prices and Treasury data: `uv run terminal prices` and `terminal treasury`.")
    else:
        fig = go.Figure()
        xs, ys = zip(*sp["series"], strict=True)
        fig.add_scatter(x=xs, y=ys, mode="lines", name="spread", line={"color": BLUE})
        fig.add_hline(
            y=sp["average"],
            line_dash="dot",
            line_color=GREY,
            annotation_text=f"average {sp['average']:+.2f}",
        )
        for k, col in (("entry", GREEN), ("add", ORANGE)):
            if sp[k] is not None:
                fig.add_hline(y=sp[k], line_color=col, annotation_text=f"{k} {sp[k]:+.1f}")
        fig.update_layout(
            title=f"{sp['current']:+.2f} pts on {sp['date']}: {sp['status']} (tier {sp['tier']})",
            height=300,
            margin={"l": 10, "r": 10, "t": 40, "b": 10},
            yaxis_title="points",
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    st.markdown("**Buybacks**")
    bb = pd.DataFrame(fw["buybacks"]).tail(12)
    if not bb.empty:
        bb_show = pd.DataFrame(
            {
                "period": bb["period"],
                "spent ($B)": bb["dollars"] / 1e9,
                "shares (M)": bb["shares_repurchased"] / 1e6,
                "avg price": bb["avg_price"],
                "% of FCF": bb["pct_fcf"] * 100,
                "% of clean FCF": bb["pct_fcf_clean"] * 100,
                "diluted shares YoY %": bb["diluted_shares_yoy"] * 100,
            }
        )
        st.dataframe(
            bb_show.style.format(
                {
                    "spent ($B)": "{:,.2f}",
                    "shares (M)": "{:,.1f}",
                    "avg price": "${:,.2f}",
                    "% of FCF": "{:,.0f}",
                    "% of clean FCF": "{:,.0f}",
                    "diluted shares YoY %": "{:+.1f}",
                },
                na_rep="—",
            ),
            hide_index=True,
            width="stretch",
        )
        st.caption(
            "Average price = cash paid / shares repurchased in the quarter (cash timing "
            "can differ from trade dates)."
        )
    t1, t2 = st.columns(2)
    with t1:
        tr = fw["trend"]
        st.markdown(f"**Trend tripwire A** ({tr['metric']} YoY): **{tr['status']}**")
        st.caption(
            " → ".join(f"{fp} {v:.1f}%" for fp, v in tr["readings"])
            + (
                f". Rule: {tr['quarters']} straight decelerations totalling at least "
                f"{tr['threshold']:g} points (here {tr['total_points']:.1f})."
                if "total_points" in tr
                else ""
            )
        )
        st.markdown("**Company tripwires**")
        if fw["tripwires"]:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "status": r.status,
                            "tripwire": r.text,
                            "reading": r.reading,
                            "rule": f"{r.metric} {r.comparison} {r.threshold:g}",
                            "period": r.period,
                            "next read": r.next_read,
                        }
                        for r in fw["tripwires"]
                    ]
                ).style.format({"reading": "{:,.2f}"}, na_rep="—"),
                hide_index=True,
                width="stretch",
            )
        else:
            st.caption(f"None yet: add them to companies/{ticker}/thesis.yaml.")
        st.markdown("**Premises**")
        if fw["premises"]:
            for p in fw["premises"]:
                warn = (
                    f" ⚠️ contradicted by {', '.join(p['contradiction'])}"
                    if p["contradiction"]
                    else ""
                )
                st.markdown(f"- **{p['id']}** [{p['status']}]: {p['text']}{warn}")
        else:
            st.caption(f"None yet: add them to companies/{ticker}/thesis.yaml.")
    with t2:
        st.markdown(f"**Not verified** ({len(fw['not_verified'])})")
        if fw["not_verified"]:
            st.dataframe(pd.DataFrame(fw["not_verified"]), hide_index=True, width="stretch")
        st.markdown("**Decision log**")
        if fw["decisions"]:
            st.dataframe(
                pd.DataFrame([x.model_dump() for x in fw["decisions"]]),
                hide_index=True,
                width="stretch",
            )
        else:
            st.caption(
                f"None yet: `uv run terminal decide {ticker} --decision hold --price 63.95 "
                '--reason "..."`'
            )
        st.markdown("**Manual KPIs**")
        st.dataframe(
            pd.DataFrame([k.model_dump() for k in fw["manual_kpis"]]),
            hide_index=True,
            width="stretch",
        )

# ---- checks ---------------------------------------------------------------------------
with tab_chk:
    txt = D.report_text(d)
    st.markdown(txt or "No check report yet: run `terminal check`.")
