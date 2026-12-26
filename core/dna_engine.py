"""
Strategic DNA consistency tracker and Decision Journal evaluator.
Detects inconsistencies between stated positioning/strategy and actual execution.
"""

from __future__ import annotations

from typing import Dict, Any, List
from core.models import CampaignState


def analyze_strategic_dna(campaign: CampaignState) -> Dict[str, Any]:
    pid = campaign.player_brand_id
    history = campaign.history
    flags: List[Dict[str, str]] = []
    score = 100.0

    if not history:
        return {
            "consistency_score": 100.0,
            "flags": [],
            "archetype_summary": "Complete Q1 to start building your Strategic DNA profile.",
        }

    premium_discount_q = []
    awareness_low_quality_q = []
    dist_stockout_q = []
    acq_no_retention_q = []
    margin_erosion_q = []

    for rec in history:
        q = rec["quarter"]
        b = rec["brands"][pid]
        dec = b["decision"]
        st = b["state_after"]
        fin = b["financials"]
        inv = b["inventory"]

        if st["positioning"].get("affordability_vs_premium", 50.0) >= 58 and dec["discount_pct"] >= 0.16:
            premium_discount_q.append(q)
        if b["marketing"]["total_spend_cr"] >= 32.0 and st["quality"] < 62:
            awareness_low_quality_q.append(q)
        if sum(max(0.0, v) for v in dec["distribution_invest_pts"].values()) >= 4.0 and inv["stockout_rate"] > 0.08:
            dist_stockout_q.append(q)
        if b["marketing"]["total_spend_cr"] >= 26.0 and (dec["loyalty_program_cr"] + dec["repeat_campaign_cr"] + dec["customer_service_cr"]) < 1.8:
            acq_no_retention_q.append(q)
        if fin["contribution_margin_pct"] < 14.0 and b["unit_market_share"] > 0.34:
            margin_erosion_q.append(q)

    if premium_discount_q:
        score -= min(22.0, 9.0 * len(premium_discount_q))
        flags.append({
            "severity": "High",
            "pattern": "Premium Positioning vs Heavy Discounting",
            "evidence": f"Occurred in Q{', Q'.join(map(str, premium_discount_q))}: Brand positioned premium (>=58) while discounting >=16%.",
            "impact": "Erodes perceived aspiration and trains shoppers to wait for deals.",
        })
    if awareness_low_quality_q:
        score -= min(18.0, 7.0 * len(awareness_low_quality_q))
        flags.append({
            "severity": "Medium",
            "pattern": "Awareness Spend Outpacing Product Quality",
            "evidence": f"Occurred in Q{', Q'.join(map(str, awareness_low_quality_q))}: Heavy marketing (>=₹32 Cr) with product quality <62.",
            "impact": "Trial without satisfaction accelerates returns and suppresses repeat demand.",
        })
    if dist_stockout_q:
        score -= min(20.0, 8.0 * len(dist_stockout_q))
        flags.append({
            "severity": "High",
            "pattern": "Distribution Expansion Without Inventory Backing",
            "evidence": f"Occurred in Q{', Q'.join(map(str, dist_stockout_q))}: Expanded reach >=4 pts while stockout rate exceeded 8%.",
            "impact": "Annoyed retailers and lost sales handed directly to competitors.",
        })
    if acq_no_retention_q:
        score -= min(16.0, 6.0 * len(acq_no_retention_q))
        flags.append({
            "severity": "Medium",
            "pattern": "Acquisition-Heavy, Retention-Starved",
            "evidence": f"Occurred in Q{', Q'.join(map(str, acq_no_retention_q))}: High ad spend (>=₹26 Cr) but <₹1.8 Cr invested in retention/service.",
            "impact": "Inflates CAC and lowers LTV/CAC efficiency over time.",
        })
    if margin_erosion_q:
        score -= min(15.0, 6.0 * len(margin_erosion_q))
        flags.append({
            "severity": "Medium",
            "pattern": "Volume Share Chasing at Thin Contribution",
            "evidence": f"Occurred in Q{', Q'.join(map(str, margin_erosion_q))}: Share >34% while contribution margin slipped below 14%.",
            "impact": "Confuses market share with sustainable profitability.",
        })

    score = max(20.0, min(100.0, score))
    if score >= 85:
        archetype = "Coherent Brand Architect — Strategy and execution remain tightly aligned."
    elif score >= 68:
        archetype = "Adaptive Tactician — Mostly aligned with occasional short-term trade-offs."
    else:
        archetype = "Reactive Fire-Fighter — Frequent tension between stated positioning and execution."

    return {
        "consistency_score": round(score, 1),
        "flags": flags,
        "archetype_summary": archetype,
    }


def evaluate_journal_accuracy(
    expected_rev: float,
    actual_rev: float,
    expected_share_pct: float,
    actual_share_pct: float,
    expected_contrib: float,
    actual_contrib: float,
) -> float:
    rev_err = abs(actual_rev - expected_rev) / max(10.0, abs(actual_rev))
    share_err = abs(actual_share_pct - expected_share_pct) / max(5.0, abs(actual_share_pct))
    contrib_err = abs(actual_contrib - expected_contrib) / max(8.0, abs(actual_contrib))
    avg_err = (rev_err + share_err + contrib_err) / 3.0
    return round(max(10.0, min(100.0, (1.0 - avg_err) * 100.0)), 1)
