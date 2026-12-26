"""Distribution engine: 6 channels, commissions, retailer margins, conflict & cannibalisation."""

from __future__ import annotations

from typing import Dict, Any
from config.channels import DISTRIBUTION_CHANNELS, DISTRIBUTION_CHANNEL_IDS
from config.segments import SEGMENTS, SEGMENT_IDS
from core.models import BrandState, QuarterDecision


def compute_distribution_state(
    brand: BrandState,
    decision: QuarterDecision,
    event_effects: Dict[str, Any],
) -> Dict[str, Any]:
    expansion_capex_cr = 0.0
    maintenance_cost_cr = 0.0
    new_coverage: Dict[str, float] = {}

    for cid in DISTRIBUTION_CHANNEL_IDS:
        meta = DISTRIBUTION_CHANNELS[cid]
        current = float(brand.distribution_coverage.get(cid, 30.0))
        delta = float(decision.distribution_invest_pts.get(cid, 0.0))
        delta = max(-5.0, min(12.0, delta))

        target = max(5.0, min(98.0, current + delta))
        actual_delta = target - current
        new_coverage[cid] = target

        if actual_delta > 0:
            # Harder to expand at very high coverage (saturation)
            difficulty = 1.0 + (current / 120.0)
            expansion_capex_cr += actual_delta * meta["expansion_cost_per_pt_cr"] * difficulty
        maintenance_cost_cr += target * meta["fixed_maint_cr"]

    # Channel conflict: rapid D2C or Marketplace discounting annoys offline MBR / Regional retailers
    discount_pct = decision.discount_pct
    online_weight = (new_coverage["d2c_web"] + new_coverage["marketplaces"]) / 200.0
    offline_weight = (new_coverage["mbr"] + new_coverage["regional_dist"] + new_coverage["lfr"]) / 300.0
    conflict_score = max(0.0, (discount_pct * 100.0 - 12.0) * online_weight * offline_weight * 1.4)
    conflict_score += max(0.0, (new_coverage["d2c_web"] - brand.distribution_coverage.get("d2c_web", 40.0)) * 0.35)
    conflict_score = min(100.0, conflict_score)

    # Cannibalisation factor (slight margin drag when overlapping online/offline push simultaneously)
    cannibalisation_pct = min(0.14, 0.015 + conflict_score * 0.0012)

    # Segment availability index (0..1) based on segment channel preferences * brand coverage
    segment_availability: Dict[str, float] = {}
    for sid in SEGMENT_IDS:
        pref = SEGMENTS[sid]["channel_preference"]
        avail = sum(pref[cid] * (new_coverage[cid] / 100.0) for cid in DISTRIBUTION_CHANNEL_IDS)
        segment_availability[sid] = max(0.18, min(1.0, avail))

    # Effective commission & retailer margin per channel (accounting for marketplace hike event)
    mkt_comm_delta = float(event_effects.get("marketplace_commission_delta", 0.0))
    mkt_fulf_delta = float(event_effects.get("marketplace_fulfilment_delta", 0.0))
    fulf_mult = float(event_effects.get("fulfilment_cost_multiplier", 1.0))

    effective_channel_terms: Dict[str, Dict[str, float]] = {}
    for cid in DISTRIBUTION_CHANNEL_IDS:
        meta = DISTRIBUTION_CHANNELS[cid]
        comm = meta["commission_rate"] + (mkt_comm_delta if cid == "marketplaces" else 0.0)
        fulf = (meta["fulfilment_cost_per_pair"] + (mkt_fulf_delta if cid == "marketplaces" else 0.0)) * fulf_mult
        effective_channel_terms[cid] = {
            "commission_rate": comm,
            "retailer_margin": meta["retailer_margin"],
            "fulfilment_cost_per_pair": fulf,
            "base_cac_inr": meta["base_cac_inr"],
            "return_multiplier": meta["return_multiplier"],
            "equity_modifier": meta["equity_modifier"],
        }

    # Weighted brand-wide channel mix for a given brand (from segment weights passed later or baseline)
    return {
        "new_coverage": new_coverage,
        "expansion_capex_cr": expansion_capex_cr,
        "maintenance_cost_cr": maintenance_cost_cr,
        "conflict_score": conflict_score,
        "cannibalisation_pct": cannibalisation_pct,
        "segment_availability": segment_availability,
        "effective_channel_terms": effective_channel_terms,
    }
