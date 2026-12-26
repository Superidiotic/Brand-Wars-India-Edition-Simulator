"""Automated test suite validating economic consistency, invariants, reproducibility, and Excel export."""

from __future__ import annotations

import io
import sys
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config.brands import BRAND_IDS
from core.market_engine import create_new_campaign, default_decision_for_brand, simulate_quarter
from core.financial_engine import validate_budget
from core.pricing_engine import compute_pricing_effects
from core.persistence import export_campaign_json, import_campaign_json
from core.excel_engine import generate_campaign_workbook
from core.scoring_engine import compute_final_audit
from core.dna_engine import analyze_strategic_dna


def test_reproducibility_same_seed():
    c1 = create_new_campaign("campus", scenario_overrides={"random_seed": 777})
    c2 = create_new_campaign("campus", scenario_overrides={"random_seed": 777})
    d1 = default_decision_for_brand(c1.brands["campus"], 1)
    d2 = default_decision_for_brand(c2.brands["campus"], 1)

    _, r1 = simulate_quarter(c1, d1)
    _, r2 = simulate_quarter(c2, d2)

    assert r1["brands"]["campus"]["financials"]["revenue_cr"] == r2["brands"]["campus"]["financials"]["revenue_cr"]
    assert r1["unit_market_shares"] == r2["unit_market_shares"]


def test_market_shares_sum_to_one():
    c = create_new_campaign("redtape")
    d = default_decision_for_brand(c.brands["redtape"], 1)
    _, rec = simulate_quarter(c, d)
    unit_sum = sum(rec["unit_market_shares"].values())
    rev_sum = sum(rec["revenue_market_shares"].values())
    assert abs(unit_sum - 1.0) < 1e-6
    assert abs(rev_sum - 1.0) < 1e-6


def test_price_floor_ceiling_and_discount_cap():
    c = create_new_campaign("asian")
    b = c.brands["asian"]
    d = default_decision_for_brand(b, 1)
    d.list_price = 100.0
    d.discount_pct = 0.90
    p = compute_pricing_effects(b, d, c.financial_params)
    assert p["list_price"] >= c.financial_params["min_price_inr"]
    assert p["discount_pct"] <= c.financial_params["max_discount_pct"]


def test_budget_validation_blocks_overspend():
    c = create_new_campaign("campus")
    b = c.brands["campus"]
    d = default_decision_for_brand(b, 1)
    d.marketing_spend = {k: 25.0 for k in d.marketing_spend}
    res = validate_budget(b, d, 0.0, 0.0, 140.0)
    assert res["valid"] is False
    assert len(res["errors"]) >= 1


def test_inventory_prevents_overselling():
    c = create_new_campaign("campus")
    b = c.brands["campus"]
    b.inventory_lakhs = 1.0
    b.in_transit_lakhs = 0.0
    d = default_decision_for_brand(b, 1)
    d.production_order_lakhs = 1.0
    _, rec = simulate_quarter(c, d)
    inv = rec["brands"]["campus"]["inventory"]
    assert inv["units_sold_lakhs"] <= inv["total_available_lakhs"] + 1e-9
    assert inv["stockout_rate"] > 0.0


def test_sensitivity_lower_price_raises_demand():
    c1 = create_new_campaign("asian", scenario_overrides={"random_seed": 2026})
    c2 = create_new_campaign("asian", scenario_overrides={"random_seed": 2026})
    d_high = default_decision_for_brand(c1.brands["asian"], 1)
    d_low = default_decision_for_brand(c2.brands["asian"], 1)
    d_high.list_price = 1599.0
    d_low.list_price = 899.0
    d_high.production_order_lakhs = 60.0
    d_low.production_order_lakhs = 60.0

    _, r_high = simulate_quarter(c1, d_high)
    _, r_low = simulate_quarter(c2, d_low)
    assert r_low["brands"]["asian"]["inventory"]["potential_demand_lakhs"] > r_high["brands"]["asian"]["inventory"]["potential_demand_lakhs"]


def test_full_12_quarter_campaign_and_audit():
    c = create_new_campaign("campus", scenario_overrides={"random_seed": 42})
    for q in range(1, 13):
        d = default_decision_for_brand(c.brands["campus"], q)
        c, _ = simulate_quarter(c, d)
    assert c.completed is True
    assert len(c.history) == 12
    audit = compute_final_audit(c)
    assert audit["ready"] is True
    assert 0.0 <= audit["overall_score"] <= 100.0
    dna = analyze_strategic_dna(c)
    assert 0.0 <= dna["consistency_score"] <= 100.0


def test_json_roundtrip_and_excel_19_sheets():
    c = create_new_campaign("redtape", scenario_overrides={"random_seed": 99})
    for q in range(1, 4):
        d = default_decision_for_brand(c.brands["redtape"], q)
        c, _ = simulate_quarter(c, d)

    # JSON export/import roundtrip
    raw = export_campaign_json(c)
    c2 = import_campaign_json(raw)
    assert c2.campaign_id == c.campaign_id
    assert len(c2.history) == 3

    # Excel workbook has all 19 sheets and reconciles player revenue
    wb_bytes = generate_campaign_workbook(c)
    wb = load_workbook(io.BytesIO(wb_bytes), data_only=False)
    assert len(wb.sheetnames) == 19
    assert "Executive Summary" in wb.sheetnames
    assert "Quarterly Historical Data" in wb.sheetnames
    assert "Source Register" in wb.sheetnames

    # Verify live Excel formulas exist
    ws_exec = wb["Executive Summary"]
    assert str(ws_exec["C7"].value).startswith("=SUMIFS(")
