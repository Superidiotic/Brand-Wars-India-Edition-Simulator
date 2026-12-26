"""
Consumer choice & market simulation engine.
Uses a transparent weighted-utility model with a softmax choice function.
"""

from __future__ import annotations

import math
from typing import Dict, Any, Tuple
from config.segments import SEGMENTS, SEGMENT_IDS
from config.brands import BRAND_IDS
from core.models import BrandState
from core.pricing_engine import segment_effective_price


def compute_positioning_fit(brand_pos: Dict[str, float], ideal_pos: Dict[str, float]) -> float:
    """Returns fit score in [0, 1] from Euclidean distance across 5 strategic axes."""
    sq_sum = 0.0
    n = 0
    for k, ideal_v in ideal_pos.items():
        b_v = brand_pos.get(k, 50.0)
        sq_sum += ((b_v - ideal_v) / 100.0) ** 2
        n += 1
    dist = math.sqrt(sq_sum / max(1, n))
    return max(0.0, min(1.0, 1.0 - dist * 1.15))


def calculate_segment_demand(
    brands: Dict[str, BrandState],
    pricing_by_brand: Dict[str, Dict[str, Any]],
    marketing_by_brand: Dict[str, Dict[str, Any]],
    distribution_by_brand: Dict[str, Dict[str, Any]],
    segment_shares: Dict[str, float],
    total_consumers_lakhs: float,
    temperature: float,
    event_effects: Dict[str, Any],
) -> Tuple[Dict[str, Dict[str, float]], Dict[str, float], Dict[str, Dict[str, float]]]:
    """
    Returns:
      - segment_brand_shares: {seg_id: {brand_id: share}}
      - total_potential_demand_lakhs: {brand_id: units_lakhs}
      - utility_components: {seg_id: {brand_id: raw_utility}}
    """
    price_sens_boost = float(event_effects.get("price_sensitivity_boost", 0.0))
    quality_w_boost = float(event_effects.get("quality_weight_boost", 0.0))
    fashion_w_boost = float(event_effects.get("fashion_weight_boost", 0.0))
    sustain_w_boost = float(event_effects.get("sustainability_weight_boost", 0.0))

    segment_brand_shares: Dict[str, Dict[str, float]] = {}
    utility_components: Dict[str, Dict[str, float]] = {}
    total_potential_demand: Dict[str, float] = {bid: 0.0 for bid in BRAND_IDS}

    for sid in SEGMENT_IDS:
        seg = SEGMENTS[sid]
        seg_pop = total_consumers_lakhs * segment_shares.get(sid, seg["population_share"])
        seg_volume = seg_pop * seg["purchase_frequency"]

        p_sens = min(1.2, seg["price_sensitivity"] + price_sens_boost)
        q_sens = min(1.2, seg["quality_sensitivity"] + quality_w_boost)
        s_w = min(0.9, seg["sustainability_weight"] + sustain_w_boost)
        ref_price = seg["reference_price"]

        utilities: Dict[str, float] = {}
        for bid in BRAND_IDS:
            b = brands[bid]
            eff_price = segment_effective_price(pricing_by_brand[bid], sid)
            # Price attractiveness: higher when below reference price
            price_ratio = (ref_price - eff_price) / max(100.0, ref_price)
            # Discount response bonus
            disc_bonus = pricing_by_brand[bid]["discount_pct"] * seg["discount_response"] * 0.42
            price_attr = price_ratio * p_sens * 1.45 + disc_bonus

            # Product quality composite (comfort, durability, design, innovation)
            product_score = (
                0.34 * b.quality
                + 0.24 * b.comfort
                + 0.22 * b.durability
                + 0.20 * (b.design * (1.0 + fashion_w_boost) if sid == "fashion_youth" else b.innovation)
            ) / 100.0
            quality_attr = product_score * q_sens * 1.65

            # Brand awareness & equity (threshold penalty if awareness too low)
            aw_ratio = b.awareness / 100.0
            aw_penalty = -0.35 if b.awareness < seg["awareness_threshold"] else 0.0
            brand_attr = aw_ratio * 0.90 + (b.equity / 100.0) * 1.15 + aw_penalty

            # Distribution availability
            avail = distribution_by_brand[bid]["segment_availability"][sid]
            dist_attr = avail * 1.25

            # Marketing boost for segment
            mkt_attr = marketing_by_brand[bid]["segment_marketing_boost"][sid] * 0.95

            # Positioning fit & sustainability
            pos_fit = compute_positioning_fit(b.positioning, seg["ideal_positioning"])
            pos_attr = pos_fit * 1.10
            sustain_attr = (b.sustainability / 100.0) * s_w * 0.48

            # Loyalty / inertia
            loyalty_attr = (b.loyalty / 100.0) * seg["loyalty"] * 0.72 + b.last_segment_shares.get(sid, 0.333) * 0.35

            # Perceived value tie-in
            utility = (
                price_attr
                + quality_attr
                + brand_attr
                + dist_attr
                + mkt_attr
                + pos_attr
                + sustain_attr
                + loyalty_attr
            )
            utilities[bid] = utility

        # Numerically stable Softmax choice function
        max_u = max(utilities.values())
        temp = max(0.25, temperature)
        exps = {bid: math.exp((utilities[bid] - max_u) / temp) for bid in BRAND_IDS}
        sum_exp = sum(exps.values())
        shares = {bid: exps[bid] / sum_exp for bid in BRAND_IDS}

        segment_brand_shares[sid] = shares
        utility_components[sid] = utilities

        for bid in BRAND_IDS:
            total_potential_demand[bid] += seg_volume * shares[bid]

    return segment_brand_shares, total_potential_demand, utility_components


def evolve_segment_shares(
    current_shares: Dict[str, float],
    event_effects: Dict[str, Any],
) -> Dict[str, float]:
    """Applies gradual structural shifts plus event-specific segment growth."""
    growth = event_effects.get("segment_growth", {})
    updated = {}
    for sid in SEGMENT_IDS:
        # Mild organic trend toward fitness & fashion in urbanising India
        organic = 0.002 if sid in ("fitness_performance", "fashion_youth") else -0.001
        delta = organic + float(growth.get(sid, 0.0))
        updated[sid] = max(0.06, current_shares.get(sid, SEGMENTS[sid]["population_share"]) * (1.0 + delta))
    total = sum(updated.values())
    return {sid: v / total for sid, v in updated.items()}
