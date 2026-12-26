"""Boardroom Mode challenge generator (Q4, Q8, Q12) and evidence-based evaluator."""

from __future__ import annotations

from typing import Dict, Any, List
from core.models import CampaignState
from core.dna_engine import analyze_strategic_dna


def generate_boardroom_questions(campaign: CampaignState, milestone_q: int) -> List[Dict[str, Any]]:
    pid = campaign.player_brand_id
    history = [r for r in campaign.history if r["quarter"] <= milestone_q]
    if not history:
        return []

    first = history[0]["brands"][pid]
    latest = history[-1]["brands"][pid]
    dna = analyze_strategic_dna(campaign)

    share_delta = (latest["unit_market_share"] - first["unit_market_share"]) * 100.0
    rev_delta = latest["financials"]["revenue_cr"] - first["financials"]["revenue_cr"]
    contrib_delta = latest["financials"]["contribution_cr"] - first["financials"]["contribution_cr"]
    cac_delta = latest["financials"]["cac_inr"] - first["financials"]["cac_inr"]
    ret_sat = latest["state_after"]["retailer_satisfaction"]

    questions = []
    questions.append({
        "id": f"q{milestone_q}_share_profit",
        "title": "Growth vs. Contribution Trade-off",
        "question": (
            f"Since Q1, your unit market share moved by {share_delta:+.1f} pp, revenue moved by ₹{rev_delta:+.1f} Cr, "
            f"and contribution moved by ₹{contrib_delta:+.1f} Cr. Should the board prioritise share growth or margin recovery next?"
        ),
        "evidence": f"Latest ASP: ₹{latest['financials']['asp_inr']:.0f} | Contribution Margin: {latest['financials']['contribution_margin_pct']:.1f}% | Op. Profit: ₹{latest['financials']['operating_profit_cr']:.1f} Cr",
        "options": [
            "Defend contribution margin via tighter discounting and channel mix discipline",
            "Invest aggressively in awareness and volume share even at lower short-term margin",
            "Balance growth and margin through product quality upgrades and targeted segment offers",
        ],
    })
    questions.append({
        "id": f"q{milestone_q}_cac_channel",
        "title": "Customer Acquisition & Channel Health",
        "question": (
            f"Your blended CAC shifted by ₹{cac_delta:+.0f} (now ₹{latest['financials']['cac_inr']:.0f}) and retailer satisfaction stands at {ret_sat:.1f}/100. "
            "How will you justify your current marketing and distribution allocation?"
        ),
        "evidence": f"LTV/CAC: {latest['financials']['ltv_cac_ratio']:.2f}x | Stockout Rate: {latest['inventory']['stockout_rate']*100:.1f}% | Return Rate: {latest['inventory']['return_rate']*100:.1f}%",
        "options": [
            "Reallocate ad spend toward higher-intent channels and retention programmes",
            "Expand inventory buffer and reduce online/offline price conflict to win back retailers",
            "Push harder on marketplace velocity to absorb fixed brand overhead",
        ],
    })
    questions.append({
        "id": f"q{milestone_q}_dna",
        "title": "Strategic Positioning Coherence",
        "question": (
            f"Our Strategic DNA audit scores your consistency at {dna['consistency_score']:.1f}/100 with {len(dna['flags'])} flagged tension(s). "
            "What is your primary course correction for the next phase?"
        ),
        "evidence": dna["archetype_summary"],
        "options": [
            "Align pricing, product quality, and media messaging strictly to our core positioning",
            "Deliberately reposition the brand over 3–4 quarters with dedicated investment",
            "Keep tactical flexibility to react aggressively to competitor promos",
        ],
    })
    return questions


def evaluate_boardroom_submission(
    campaign: CampaignState,
    milestone_q: int,
    answers: Dict[str, str],
    rationale: str,
) -> Dict[str, Any]:
    pid = campaign.player_brand_id
    history = [r for r in campaign.history if r["quarter"] <= milestone_q]
    latest = history[-1]["brands"][pid]
    dna = analyze_strategic_dna(campaign)

    fin_score = 72.0
    if latest["financials"]["contribution_margin_pct"] >= 20:
        fin_score += 18.0
    elif latest["financials"]["contribution_margin_pct"] < 12:
        fin_score -= 15.0
    if latest["financials"]["operating_profit_cr"] > 0:
        fin_score += 8.0

    # Reward substantive strategic reasoning (not merely picking one option)
    word_count = len((rationale or "").split())
    reasoning_score = min(98.0, 52.0 + word_count * 1.4)

    overall = round(
        0.35 * min(100.0, max(25.0, fin_score))
        + 0.35 * dna["consistency_score"]
        + 0.30 * reasoning_score,
        1,
    )

    trade_off_notes = [
        "Growth-first strategies boost share but require careful cash and margin protection against competitor retaliation.",
        "Margin-first strategies preserve contribution but risk ceding youth awareness if competitors launch aggressively.",
        "Consistent execution compounds brand equity; frequent pivoting wastes repositioning capital.",
    ]

    return {
        "milestone_quarter": milestone_q,
        "overall_score": overall,
        "financial_readiness": round(min(100.0, max(25.0, fin_score)), 1),
        "consistency_score": dna["consistency_score"],
        "reasoning_depth": round(reasoning_score, 1),
        "answers": answers,
        "rationale": rationale,
        "trade_offs": trade_off_notes,
        "verdict": (
            "Strong Board Confidence — Evidence-backed, financially disciplined strategy."
            if overall >= 78
            else ("Conditional Support — Tighten trade-offs between margin, share, and execution." if overall >= 62 else "Board Concerned — Address strategic inconsistencies and unit economics urgently.")
        ),
    }
