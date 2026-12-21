"""WM segment and revenue-note tags, based on the Q2 and Q3 2026 filings."""

from datetime import date
from pathlib import Path

from terminal.metrics.kpis import collect, load_config
from terminal.sec.xbrl import Fact

WM = Path(__file__).resolve().parents[1] / "companies" / "WM"
REVENUE = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
PRODUCT = "srt:ProductOrServiceAxis"
SEGMENT = "us-gaap:StatementBusinessSegmentsAxis"
CD = (SEGMENT, "wm:CollectionAndDisposalMember")
GROSS = ("srt:ConsolidationItemsAxis", "us-gaap:OperatingSegmentsMember")


def _fact(value, *dims, month=7):
    return Fact(
        REVENUE,
        value * 1e6,
        "USD",
        date(2026, month, 1),
        date(2026, month + 2, 30),
        tuple(sorted(dims)),
        "-6",
    )


def test_wm_revenue_note_uses_net_with_or_without_the_collection_and_disposal_axis():
    cfg = load_config(WM)
    assert cfg is not None
    lines = [
        ("commercial", "wm:CommercialMember", 1494, 1737),
        ("industrial", "wm:IndustrialMember", 843, 1100),
        ("residential", "wm:ResidentialMember", 926, 945),
        ("other_collection", "wm:OtherCollectionMember", 878, 952),
        ("landfill", "us-gaap:LandfillMember", 1018, 1449),
        ("transfer", "wm:TransferMember", 420, 726),
    ]
    q2 = [
        _fact(1721, (PRODUCT, "wm:CommercialMember"), GROSS, month=4),
        _fact(1485, (PRODUCT, "wm:CommercialMember"), month=4),
    ]
    q3 = [
        fact
        for _, member, net, gross in lines
        for fact in [_fact(gross, (PRODUCT, member), CD, GROSS), _fact(net, (PRODUCT, member), CD)]
    ]
    values = collect(
        [("0001104659-26-088016", "2026-07-29", q2), ("0001628280-26-067830", "2026-10-28", q3)],
        cfg,
    )
    assert values["commercial_revenue"][(q2[1].start, q2[1].end)].value == 1485e6
    q3_span = (q3[0].start, q3[0].end)
    assert [values[f"{name}_cd_revenue"][q3_span].value for name, *_ in lines] == [
        net * 1e6 for _, _, net, _ in lines
    ]
    assert q3_span not in values["commercial_revenue"]


def test_wm_east_tier_member_rename_matches_same_net_definition():
    cfg = load_config(WM)
    assert cfg is not None
    q2 = _fact(2406, (SEGMENT, "wm:EastTierRegionAreasMember"), month=4)
    q3 = _fact(2417, (SEGMENT, "wm:EastTierMember"))
    values = collect(
        [
            ("0001104659-26-088016", "2026-07-29", [q2]),
            ("0001628280-26-067830", "2026-10-28", [q3]),
        ],
        cfg,
    )
    assert [obs.value for obs in values["east_revenue"].values()] == [2406e6, 2417e6]
