from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "companies" / "phase_research"

# companies/phase_research/ is committed, so it carries company research only: nothing
# about the owner (holdings, trades, accounts, record, preferences, job or residence) and
# no unsupported Apple claims. The guard is a backstop for review. Each personal
# pattern needs a context anchor so company facts such as "debt held flat" pass.
PERSONAL = [
    # Accounts, cost, weights, lots, brokers.
    r"\bRoth\b|\b(?:Roth|traditional|rollover)\s+IRA\b|\bin (?:an|the|your) IRA\b",
    r"cost basis (?:of |is |at )?~?\$\s?\d",
    r"\b(?:[Yy]our|[Mm]y|his|[Aa]vg|[Aa]verage) cost (?:basis )?(?:is |of |at )?~?\$\s?\d",
    r"\b(?:[Cc]urrent|[Yy]our|[Mm]y|[Pp]osition) weight\b[^\n]{0,20}?~\s?\d|\bweight ~\s?\d",
    r"\b(?:[Hh]eld|holding|weight|currently)\b:? (?:at )?~\d+(?:\.\d+)?% of (?:the )?sleeve",
    r"[Bb]rokerage snapshot|\b(?:[Yy]our|his|[Hh]oldings) snapshot",
    r"\btax[- ]lots?\b|~\d+% unrealized|unrealized (?:loss|gain) ~\d",
    r"\b(?:confirm with|your|at) (?:Fidelity|Schwab|Vanguard|Robinhood|E\*TRADE)\b",
    # Holding status, trades, record and preferences of the owner.
    r"(?i:\b(?:not held|isn['’]t held|not owned|not bought|held small|held name|"
    r"tranche \d\s*(?:\([^)]*\)\s*)?(?:was (?:then )?)?(?:held|filled)|"
    r"sold earlier|stays sold|re-entry|re-bought|already owned|if (?:ever )?(?:owned|bought)|"
    r"nothing held|none held|held, small|small watcher|watcher position (?:is|was|still)|"
    r"hold the watcher|the position is above|no position|your stated interest)\b)",
    r"(?i:^\s*(?:[-*]\s+)?\**(?:held|holding(?: status)?):\**\s+\S)",
    r"(?i:^\s*\|\s*\**(?:holding status|position)\**\s*\|\s*\**(?:held|sold|none|watcher)\b)",
    r"(?i:\byour (?:record|learnings|stance|call|choice|sleeve|portfolio|holdings|weight"
    r"|universe)\b)",
    r"(?i:\byou (?:sold|bought|owned|logged|chose|agreed)\b)|\bLue\b",
    r"\b[Ww]eakness #?\d|(?i:passed-ideas|admiration (?:flag|check)|grade later|"
    r"your learnings file|cash discomfort|selling winners|decisions needed from you)",
    r"\b[A-Z]{2,5}\b\**\s?\(held\)",  # a ticker marked held; "27.3x (held)" is a multiple
    # Job, residence and reminders about information the assistant never has.
    r"(?i:\byour employer\b|\bworks at\b|\byou work (?:on|in|at)\b|sell-on-vest|pre-clearance)",
    r"\b[A-Z][a-z]+ resident\b|\bMNPI\b|(?i:material non-public|public[- ]information rules|"
    r"public (?:information|facts) only|personal trading.policy)",
    r"(?i:blind spots?|conflict disclosure|compliance flag|your edge|"
    r"^\s*[-#*\s]+edge\b)",
    r"\bfriends at\b|\bDV (?:work|seat|angle|engineer)\b|(?i:design verification)|from inside\b",
    r"[\w.+-]+@[\w-]+\.(?:com|org|net|io)\b",
]
PATTERN = re.compile("|".join(f"(?:{p})" for p in PERSONAL))
APPLE = re.compile(r"\b(?:Apple|AAPL|iPhone|iPad|MacBook|Safari|Siri|iCloud|Cupertino)\b", re.I)
APPLE_RUMOR = re.compile(
    r"\b(?:reportedly|rumou?rs?|sources say|people familiar|anonymous sources|"
    r"supply.chain (?:note|report)|analyst(?:s)? (?:say|note|report))\b",
    re.I,
)
APPLE_SOURCE = re.compile(
    r"\[filed: [^]\n]+ (?:Form )?(?:10-[KQ]|8-K|20-F|6-K)\b[^]\n]*\]"
    r"|\[(?:company|news): [^]\n]+\]\(https://[^)\s]+\)"
    r"|^\s*-\s*\[Apple [^]\n]+ Form 10-K, filed [^]\n]+\]\(https://www\.sec\.gov/[^)\s]+\)",
    re.I,
)
APPLE_IDENTIFIER = re.compile(
    r"^# AAPL — |`(?:AAPL-[A-Za-z0-9-]+\.md|aapl\.py)`",
    re.I,
)


def _unsupported_apple(line: str) -> bool:
    # A title or file reference identifies the subject or model without making a claim.
    if not APPLE.search(APPLE_IDENTIFIER.sub("", line)):
        return False
    return bool(APPLE_RUMOR.search(line) or not APPLE_SOURCE.search(line))


def _hits(text: str) -> list[int]:
    return [
        i for i, line in enumerate(text.splitlines(), 1)
        if PATTERN.search(line) or _unsupported_apple(line)
    ]


def test_phase_research_has_no_personal_data():
    files = sorted(p for p in RESEARCH.rglob("*") if p.is_file())
    hits = [
        f"{p.relative_to(ROOT)}:{n}"
        for p in files
        for n in _hits(p.read_text(encoding="utf-8", errors="replace"))
    ]
    assert not hits, "personal or unsourced content in committed research:\n" + "\n".join(hits)


def test_patterns_catch_personal_lines_and_spare_research():
    # Made-up lines in the shapes the redaction removed; none is a real holding or fact.
    personal = [
        "- Held in the Roth at a cost basis of ~$100; weight ~5% [est].",
        "| Current weight | ~9.9% of the sleeve. Cost basis ~$50 |",
        "| Current | ~2.5% [your snapshot]; avg cost ~$20 |",
        "If yes: 48-hour rule, then size and tax lot.",
        "confirm with Vanguard how the dividends are taxed",
        "- **Tax:** Texas resident.",
        "- **Not held.** Watch list only.",
        "- Sold earlier (two tripwires breached).",
        "| Position | none | tranche 1 filled | |",
        "It is the business type where your record is worst.",
        "- **Admiration check:** logged once.",
        "Weakness #4 applies.",
        "**Held:** established position.",
        "| Holding status | Sold |",
        "ExampleCo's tranche 1 (first stage) was filled.",
        "Grade later against the earlier sale.",
        "- **Your edge:** first-hand DV work on porting.",
        "- **Blind spot:** credit cycles.",
        "**Conflict disclosure:** none.",
        "*Not investment advice. Public information only.*",
        "- **Compliance flag unchanged.**",
        "That would be material non-public information.",
        "Notes from friends at a supplier.",
        "Check the policy of your employer first.",
        "The exposure is shared with ABCD (held) and EFG.",
    ]
    research = [
        "less 21% tax on the disclosed gains only (SpaceX cost basis not disclosed)",
        "Hexagon cost ~$3.0B (3.2M shares + $2.2B cash) for ~$160M of revenue",
        "| Tier 2 | 6–8% of the sleeve |",
        "| A1 | ~1% of sleeve | ≤ $215 | Q4 print: AWS ≥36% growth |",
        "- Consensus: MarketScreener (Oct 9 snapshot), StockAnalysis/S&P, Chartmill",
        "| Deferred tax on unrealized gains (21% × gains) | [derived] |",
        "- **Wash sale:** repurchase in a tax-advantaged retirement account destroys it.",
        "the CEO sold 8,000 trust shares under a 10b5-1 plan [filed Form 4]",
        "debt held flat at ~$1.87B; the FY27 guide was held, not raised",
        "customer vertical integration [filed: Qualcomm 10-K FY2026, 2026-11-04]",
        "| PSR operating discipline | Execution edge | OR worse two quarters |",
        "most leading-edge wafers stay in Taiwan",
        "| Scenario | 22x | 27.3x (held) |",
        "| T-B | Disclosure cut | — | Monthly operating metrics still given | ✅ |",
        "| D3 | Cross-strait conflict, blockade or quarantine | Taiwan |",
        "**Compliance log, one line per trade:** date · ticker · action",
    ]
    assert [s for s in personal if not PATTERN.search(s)] == []
    assert [s for s in research if PATTERN.search(s)] == []


def test_apple_claims_require_an_explicit_source_and_cannot_be_rumors():
    assert _hits("Apple sales were flat [filed].") == [1]
    assert _hits("Apple is reportedly a customer [filed: ExampleCo Form 10-K, Item 1].") == [1]
    assert _hits("A supply-chain note says Apple plans a modem [3P].") == [1]
    assert _hits("ExampleCo says Apple is a customer [filed: ExampleCo Form 10-K, Item 1].") == []
    assert _hits("# AAPL — Phased Research\nModel: `aapl.py`") == []
