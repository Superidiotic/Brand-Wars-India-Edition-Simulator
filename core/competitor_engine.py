"""
Adaptive rule-based competitor agent engine + imperfect competitive intelligence.
Two independent competitors react to player moves, market shocks, and their own constraints.
"""

from __future__ import annotations

import random
from typing import Dict, Any, List, Tuple
from config.brands import BRANDS
from config.channels import MARKETING_CHANNEL_IDS, DISTRIBUTION_CHANNEL_IDS
from core.models import BrandState, QuarterDecision


def generate_competitor_decision(
    comp: BrandState,
    player_state: BrandState,
    player_decision: QuarterDecision,
    quarter: int,
    event: Dict[str, Any],
    competitor_aggressiveness: float,
    seed: int,
) -> Tuple[QuarterDecision, Dict[str, Any]]:
    profile = BRANDS[comp.brand_id]["competitor_profile"]
    rng = random.Random(seed + quarter * 31 + hash(comp.brand_id) % 997)
    agg = max(0.2, min(1.3, profile["base_aggressiveness"] * (competitor_aggressiveness / 0.62)))
    ev_effects = event.get("effects", {})

    reasons: List[str] = []
    target_segments = [profile["preferred_segment"], profile["secondary_segment"]]

    # --- 1. Pricing reaction ---
    base_list_price = comp.list_price
    disc = 0.06 if comp.brand_id == "redtape" else (0.10 if comp.brand_id == "asian" else 0.08)

    if player_decision.discount_pct > 0.14:
        # React defensively to heavy player discounting
        match_factor = 0.45 * agg if comp.brand_id == "redtape" else (0.75 * agg if comp.brand_id == "asian" else 0.60 * agg)
        disc = min(0.28, disc + (player_decision.discount_pct - 0.10) * match_factor)
        reasons.append(
            f"Responded to rival's aggressive discounting ({player_decision.discount_pct*100:.0f}%) with a tactical {disc*100:.0f}% promo."
        )

    # Cost inflation reaction
    if ev_effects.get("cogs_multiplier", 1.0) > 1.05:
        hike = 0.045 if comp.brand_id != "asian" else 0.025
        base_list_price = round(base_list_price * (1.0 + hike), 0)
        reasons.append(f"Adjusted MRP upward by +{hike*100:.1f}% to absorb raw material cost inflation.")

    # Margin protection if previous quarter operating profit was negative
    if comp.last_operating_profit_cr < 0 and quarter > 1:
        disc = max(0.02, disc - 0.04)
        base_list_price = round(base_list_price * 1.03, 0)
        reasons.append("Tightened discounting and nudged MRP upward to restore operating margin.")

    # --- 2. Budget envelope constrained by cash ---
    cash_factor = min(1.0, max(0.45, comp.cash_cr / 120.0))
    total_mkt_budget = (26.0 if comp.brand_id == "asian" else (34.0 if comp.brand_id == "campus" else 36.0)) * cash_factor * (0.9 + 0.18 * agg)
    pref_channels = profile["marketing_preference"]

    mkt_spend = {cid: 0.0 for cid in MARKETING_CHANNEL_IDS}
    for cid in MARKETING_CHANNEL_IDS:
        weight = 1.9 if cid in pref_channels else 0.65
        # React to influencer controversy
        if cid == "influencer" and ev_effects.get("channel_eff_multiplier", {}).get("influencer", 1.0) < 0.9:
            weight *= 0.45
        # Shift slightly offline if digital ad inflation hits
        if cid in ("offline", "retail_visibility") and ev_effects.get("digital_ad_cost_multiplier", 1.0) > 1.1:
            weight *= 1.45
        mkt_spend[cid] = round(weight * (0.92 + rng.random() * 0.16), 2)

    raw_sum = sum(mkt_spend.values()) or 1.0
    mkt_spend = {cid: round(v / raw_sum * total_mkt_budget, 2) for cid, v in mkt_spend.items()}

    if ev_effects.get("digital_ad_cost_multiplier", 1.0) > 1.1:
        reasons.append("Rebalanced media mix toward offline/retail visibility amid rising digital ad CPMs.")
    if ev_effects.get("channel_eff_multiplier", {}).get("influencer", 1.0) < 0.9:
        reasons.append("Pulled back influencer allocation following category creator credibility backlash.")

    # --- 3. Product & Launches ---
    q_inv = 2.2 * cash_factor
    d_inv = (2.8 if comp.brand_id == "redtape" else 1.8) * cash_factor
    inn_inv = (2.2 if comp.brand_id == "campus" else 1.4) * cash_factor
    sustain_inv = (1.6 if ev_effects.get("sustainability_weight_boost", 0.0) > 0 else 0.7) * cash_factor
    launches = 2 if (player_decision.new_launches >= 2 and agg > 0.55) else 1
    if launches >= 2:
        reasons.append("Accelerated new product launches to counter rival innovation cadence.")

    # --- 4. Distribution ---
    dist_pts = {cid: 0.0 for cid in DISTRIBUTION_CHANNEL_IDS}
    if ev_effects.get("marketplace_commission_delta", 0.0) > 0:
        dist_pts["d2c_web"] = 2.0 * cash_factor
        dist_pts["mbr"] = 1.0 * cash_factor
        reasons.append("Expanded D2C/offline coverage to reduce exposure to marketplace fee hike.")
    elif comp.brand_id == "redtape":
        dist_pts["ebo"] = 1.8 * cash_factor
        dist_pts["d2c_web"] = 1.2 * cash_factor
    elif comp.brand_id == "campus":
        dist_pts["ebo"] = 1.2 * cash_factor
        dist_pts["mbr"] = 1.2 * cash_factor
        dist_pts["d2c_web"] = 1.0 * cash_factor
    else:
        dist_pts["marketplaces"] = 1.5 * cash_factor
        dist_pts["regional_dist"] = 1.4 * cash_factor

    # --- 5. Production Order (smart forecast around last units + growth) ---
    base_demand = comp.last_units_sold_lakhs if comp.last_units_sold_lakhs > 1.0 else (24.0 if comp.brand_id != "redtape" else 19.0)
    target_inv = base_demand * 0.35
    order_qty = max(6.0, base_demand * (1.03 + 0.08 * disc) + (target_inv - comp.inventory_lakhs) * 0.55)

    if not reasons:
        reasons.append(f"Executed steady {profile['archetype']} playbook focused on core segments.")

    decision = QuarterDecision(
        brand_id=comp.brand_id,
        quarter=quarter,
        list_price=max(649.0, min(3299.0, base_list_price)),
        discount_pct=round(disc, 3),
        bundle_offer=(disc > 0.12 and comp.brand_id == "asian"),
        quality_invest_cr=round(q_inv, 2),
        design_invest_cr=round(d_inv, 2),
        innovation_invest_cr=round(inn_inv, 2),
        comfort_durability_invest_cr=round(1.6 * cash_factor, 2),
        sustainability_invest_cr=round(sustain_inv, 2),
        defect_control_invest_cr=round(0.9 * cash_factor, 2),
        new_launches=launches,
        marketing_spend=mkt_spend,
        distribution_invest_pts=dist_pts,
        loyalty_program_cr=round(0.8 * cash_factor, 2),
        repeat_campaign_cr=round(0.7 * cash_factor, 2),
        customer_service_cr=round(0.7 * cash_factor, 2),
        influencer_community_cr=round(0.4 * cash_factor, 2),
        referral_program_cr=round(0.4 * cash_factor, 2),
        production_order_lakhs=round(order_qty, 2),
        target_positioning=dict(comp.positioning),
        positioning_invest_cr=0.4,
    )

    explanation = {
        "brand_id": comp.brand_id,
        "brand_name": comp.name,
        "archetype": profile["archetype"],
        "summary_reasons": reasons,
        "affected_segments": target_segments,
        "player_impact": (
            "Heightens price competition in value/youth tiers."
            if disc >= 0.14
            else "Strengthens brand equity and mid-term retention pressure."
        ),
        "observable_signals": {
            "price_signal": "Discount Push" if disc >= 0.14 else ("Price Hike" if base_list_price > comp.list_price else "Stable MRP"),
            "launch_signal": f"{launches} new drop(s) spotted",
            "channel_signal": "Expanding " + ", ".join([k.upper() for k, v in dist_pts.items() if v >= 1.2]) if any(v >= 1.2 for v in dist_pts.values()) else "Steady footprint",
        },
    }
    return decision, explanation


def generate_imperfect_intelligence(
    competitors: List[BrandState],
    last_quarter_record: Dict[str, Any] | None,
    tier: str,
    error_std_map: Dict[str, float],
    seed: int,
    quarter: int,
) -> List[Dict[str, Any]]:
    """
    Produces noisy competitive estimates based on purchased intelligence tier.
    Never reveals exact internal competitor numbers.
    """
    std = float(error_std_map.get(tier, 0.22))
    conf_label = "High (85–92%)" if tier == "deep" else ("Medium (72–82%)" if tier == "standard" else "Low (55–68%)")
    conf_pct = 89 if tier == "deep" else (77 if tier == "standard" else 61)

    intel_rows: List[Dict[str, Any]] = []
    for c in competitors:
        rng = random.Random(seed + quarter * 53 + hash(c.brand_id) % 503)
        def noisy(val: float, min_v: float = 0.0) -> float:
            err = rng.gauss(0.0, std)
            return max(min_v, val * (1.0 + err))

        est_price = round(noisy(c.effective_price, 500.0), 0)
        est_mkt = round(noisy(max(12.0, c.last_marketing_total_cr or 26.0), 5.0), 1)
        est_share = round(min(0.85, noisy(c.last_market_share, 0.05)) * 100.0, 1)
        est_equity = round(min(99.0, noisy(c.equity, 20.0)), 1)

        signals = {}
        if last_quarter_record:
            comp_expl = last_quarter_record.get("competitor_explanations", {}).get(c.brand_id, {})
            signals = comp_expl.get("observable_signals", {})

        intel_rows.append({
            "brand_id": c.brand_id,
            "name": c.name,
            "tier_used": tier.title(),
            "confidence_label": conf_label,
            "confidence_pct": conf_pct,
            "est_effective_price_inr": est_price,
            "est_marketing_intensity_cr": est_mkt,
            "est_market_share_pct": est_share,
            "est_brand_equity": est_equity,
            "price_band": f"₹{round(est_price*(1-std), -1):.0f} – ₹{round(est_price*(1+std), -1):.0f}",
            "positioning": dict(c.positioning),
            "observable_signals": signals or {
                "price_signal": "No major promo wave detected",
                "launch_signal": "Baseline seasonal refresh",
                "channel_signal": "Steady distribution",
            },
            "strongest_segment": max(c.last_segment_shares.items(), key=lambda x: x[1])[0] if c.last_segment_shares else "everyday_urban",
        })
    return intel_rows
