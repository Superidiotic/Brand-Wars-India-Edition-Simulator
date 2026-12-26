"""Pricing engine: list/promo pricing, discounts, bundles, elasticity & equity impact."""

from __future__ import annotations

from typing import Dict, Any
from core.models import BrandState, QuarterDecision


def compute_pricing_effects(
    brand: BrandState,
    decision: QuarterDecision,
    financial_params: Dict[str, Any],
) -> Dict[str, Any]:
    min_p = financial_params["min_price_inr"]
    max_p = financial_params["max_price_inr"]
    max_disc = financial_params["max_discount_pct"]

    list_price = max(min_p, min(max_p, float(decision.list_price)))
    discount_pct = max(0.0, min(max_disc, float(decision.discount_pct)))
    bundle_discount = 0.03 if decision.bundle_offer else 0.0

    effective_base = list_price * (1.0 - discount_pct - bundle_discount)
    effective_base = max(min_p * 0.85, effective_base)

    # Discounting harms premium equity when repeated or excessive
    is_premium_positioned = brand.positioning.get("affordability_vs_premium", 50.0) >= 55.0
    promo_equity_penalty = 0.0
    if discount_pct > 0.15:
        promo_equity_penalty -= (discount_pct - 0.15) * 14.0
    if is_premium_positioned and discount_pct > 0.12:
        promo_equity_penalty -= (discount_pct - 0.12) * 16.0
    if brand.consecutive_discount_quarters >= 2 and discount_pct > 0.15:
        promo_equity_penalty -= 1.8

    # Gentle premiumisation boost if price moves up with sufficient quality
    price_delta_pct = (list_price - brand.list_price) / max(1.0, brand.list_price)
    if price_delta_pct > 0.04 and brand.quality >= 65:
        promo_equity_penalty += min(1.2, price_delta_pct * 8.0)

    # Segment-specific extra offer
    segment_discounts: Dict[str, float] = {}
    if decision.segment_offer_target and decision.segment_offer_target != "none":
        seg_disc = max(0.0, min(0.15, float(decision.segment_offer_discount_pct)))
        segment_discounts[decision.segment_offer_target] = seg_disc

    return {
        "list_price": list_price,
        "discount_pct": discount_pct,
        "bundle_discount_pct": bundle_discount,
        "effective_base_price": effective_base,
        "segment_discounts": segment_discounts,
        "promo_equity_penalty": promo_equity_penalty,
        "price_delta_pct": price_delta_pct,
    }


def segment_effective_price(pricing_info: Dict[str, Any], segment_id: str) -> float:
    extra = pricing_info["segment_discounts"].get(segment_id, 0.0)
    return pricing_info["effective_base_price"] * (1.0 - extra)
