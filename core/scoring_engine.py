"""Final Strategy Audit scoring engine with configurable weights and consultant-style report."""

from __future__ import annotations

from typing import Dict, Any
from config.settings import SCORE_LABELS
from core.models import CampaignState
from core.dna_engine import analyze_strategic_dna


def compute_final_audit(campaign: CampaignState) -> Dict[str, Any]:
    pid = campaign.player_brand_id
    history = campaign.history
    weights = campaign.scoring_weights

    if not history:
        return {"ready": False, "message": "Play at least 1 quarter to generate a strategy audit."}

    first = history[0]["brands"][pid]
    latest = history[-1]["brands"][pid]
    dna = analyze_strategic_dna(campaign)

    cum_contrib = sum(r["brands"][pid]["financials"]["contribution_cr"] for r in history)
    avg_contrib = cum_contrib / len(history)
    cum_op_profit = sum(r["brands"][pid]["financials"]["operating_profit_cr"] for r in history)
    cum_rev = sum(r["brands"][pid]["financials"]["revenue_cr"] for r in history)

    # Normalised component scores (0 - 100)
    contrib_score = max(10.0, min(100.0, 45.0 + avg_contrib * 1.15))
    share_delta_pp = (latest["unit_market_share"] - first["unit_market_share"]) * 100.0
    share_score = max(15.0, min(100.0, 50.0 + latest["unit_market_share"] * 85.0 + share_delta_pp * 2.4))
    equity_score = max(15.0, min(100.0, latest["state_after"]["equity"]))
    loyalty_score = max(15.0, min(100.0, latest["state_after"]["loyalty"]))

    avg_roi = sum(r["brands"][pid]["financials"]["marketing_roi_pct"] for r in history) / len(history)
    mkt_eff_score = max(15.0, min(100.0, 40.0 + avg_roi * 0.35))

    consistency_score = dna["consistency_score"]
    ending_cash = latest["state_after"]["cash_cr"]
    avg_stockout = sum(r["brands"][pid]["inventory"]["stockout_rate"] for r in history) / len(history)
    fin_disc_score = max(15.0, min(100.0, 55.0 + (ending_cash - 120.0) * 0.25 - avg_stockout * 140.0))

    journal_scores = [j.prediction_accuracy_score for j in campaign.journal if j.prediction_accuracy_score is not None]
    learning_score = sum(journal_scores) / len(journal_scores) if journal_scores else 55.0

    components = {
        "cumulative_contribution": round(contrib_score, 1),
        "market_share_development": round(share_score, 1),
        "brand_equity": round(equity_score, 1),
        "customer_loyalty_retention": round(loyalty_score, 1),
        "marketing_efficiency": round(mkt_eff_score, 1),
        "strategic_consistency": round(consistency_score, 1),
        "financial_discipline": round(fin_disc_score, 1),
        "decision_quality_learning": round(learning_score, 1),
    }

    total_w = sum(weights.values()) or 1.0
    weighted_total = sum(components[k] * (weights.get(k, 0.0) / total_w) for k in components)

    # Identify best & worst quarters by contribution + operating profit balance
    best_q = max(history, key=lambda r: r["brands"][pid]["financials"]["operating_profit_cr"])
    worst_q = min(history, key=lambda r: r["brands"][pid]["financials"]["operating_profit_cr"])

    breakdown = []
    for k, s in components.items():
        w = weights.get(k, 0.0) / total_w
        breakdown.append({
            "metric": SCORE_LABELS.get(k, k),
            "score": s,
            "weight_pct": round(w * 100.0, 1),
            "weighted_points": round(s * w, 2),
        })

    # Actionable next-quarter recommendations
    recs = []
    if latest["financials"]["contribution_margin_pct"] < 18:
        recs.append("Lift contribution margin by trimming excessive discounts and shifting mix toward D2C/EBO.")
    if latest["state_after"]["equity"] < 68:
        recs.append("Invest in product quality, events/collaborations, and tighter positioning coherence to rebuild equity.")
    if latest["inventory"]["stockout_rate"] > 0.05:
        recs.append("Increase safety stock buffer to eliminate lost sales and protect retailer trust.")
    if latest["financials"]["ltv_cac_ratio"] < 2.2:
        recs.append("Rebalance marketing from pure top-of-funnel spend toward retention, loyalty, and repeat campaigns.")
    if not recs:
        recs.append("Scale high-margin channels cautiously while defending core segments against challenger promotions.")

    return {
        "ready": True,
        "overall_score": round(weighted_total, 1),
        "grade": "A+" if weighted_total >= 85 else ("A" if weighted_total >= 76 else ("B" if weighted_total >= 65 else ("C" if weighted_total >= 52 else "D"))),
        "breakdown": breakdown,
        "cumulative_revenue_cr": round(cum_rev, 2),
        "cumulative_contribution_cr": round(cum_contrib, 2),
        "cumulative_operating_profit_cr": round(cum_op_profit, 2),
        "ending_share_pct": round(latest["unit_market_share"] * 100.0, 1),
        "ending_equity": round(latest["state_after"]["equity"], 1),
        "ending_cash_cr": round(ending_cash, 2),
        "best_quarter": best_q["quarter"],
        "best_quarter_op_profit_cr": round(best_q["brands"][pid]["financials"]["operating_profit_cr"], 2),
        "worst_quarter": worst_q["quarter"],
        "worst_quarter_op_profit_cr": round(worst_q["brands"][pid]["financials"]["operating_profit_cr"], 2),
        "strategic_dna": dna,
        "recommendations": recs,
    }
