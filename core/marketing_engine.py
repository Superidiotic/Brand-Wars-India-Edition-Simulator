"""Marketing engine: 9 channels with diminishing returns, reach, awareness & equity."""

from __future__ import annotations

import math
from typing import Dict, Any
from config.channels import MARKETING_CHANNELS, MARKETING_CHANNEL_IDS
from config.segments import SEGMENTS, SEGMENT_IDS
from core.models import BrandState, QuarterDecision


def compute_marketing_effects(
    brand: BrandState,
    decision: QuarterDecision,
    event_effects: Dict[str, Any],
) -> Dict[str, Any]:
    digital_channels = {"instagram", "youtube", "influencer", "search", "marketplace_ads"}
    digital_mult = float(event_effects.get("digital_ad_cost_multiplier", 1.0))
    ch_eff_mults = event_effects.get("channel_eff_multiplier", {})

    total_spend = 0.0
    channel_details: Dict[str, Dict[str, float]] = {}
    awareness_signal = 0.0
    equity_signal = 0.0
    conversion_signal = 0.0

    for cid in MARKETING_CHANNEL_IDS:
        meta = MARKETING_CHANNELS[cid]
        spend = max(0.0, float(decision.marketing_spend.get(cid, 0.0)))
        total_spend += spend

        # Effective spend adjusted for inflation shock
        cost_factor = digital_mult if cid in digital_channels else 1.0
        eff_spend = spend / cost_factor

        # Diminishing returns via concave exponential saturation: 1 - exp(-spend / sat)
        sat = meta["saturation_cr"]
        saturation_response = 1.0 - math.exp(-eff_spend / max(0.5, sat))
        event_ch_mult = float(ch_eff_mults.get(cid, 1.0))
        effective_power = saturation_response * event_ch_mult

        marginal_return = (1.0 / sat) * math.exp(-eff_spend / max(0.5, sat)) * event_ch_mult

        awareness_signal += effective_power * meta["awareness_eff"]
        equity_signal += effective_power * meta["equity_eff"]
        conversion_signal += effective_power * meta["conversion_eff"]

        channel_details[cid] = {
            "spend_cr": spend,
            "effective_spend_cr": eff_spend,
            "response": effective_power,
            "marginal_efficiency": marginal_return,
            "saturation_pct": min(100.0, saturation_response * 100.0),
        }

    # Segment-specific marketing resonance score (0..1+)
    segment_marketing_boost: Dict[str, float] = {}
    for sid in SEGMENT_IDS:
        seg = SEGMENTS[sid]
        aff = seg["media_affinity"]
        weighted_resp = sum(
            channel_details[cid]["response"] * aff.get(cid, 0.5)
            for cid in MARKETING_CHANNEL_IDS
        )
        # Normalise roughly to 0..1.5
        segment_marketing_boost[sid] = (weighted_resp / 4.2) * seg["ad_responsiveness"]

    # Influencer backlash penalty check
    influencer_share = channel_details["influencer"]["spend_cr"] / max(1.0, total_spend)
    rep_penalty = 0.0
    if "equity_risk_high_influencer" in event_effects and influencer_share > 0.22:
        rep_penalty = float(event_effects["equity_risk_high_influencer"])

    # Awareness & equity evolution deltas
    # Natural decay prevents staying high without maintenance spend
    awareness_decay = 0.045 * brand.awareness
    awareness_gain = 4.6 * awareness_signal
    awareness_delta = awareness_gain - awareness_decay

    # Equity depends on quality support! Awareness without quality erodes trust.
    quality_support = (brand.quality - 58.0) / 40.0
    equity_decay = 0.03 * brand.equity
    equity_gain = 3.2 * equity_signal + 1.4 * quality_support
    equity_delta = equity_gain - equity_decay + rep_penalty

    return {
        "total_spend_cr": total_spend,
        "channel_details": channel_details,
        "awareness_delta": awareness_delta,
        "equity_delta": equity_delta,
        "conversion_signal": conversion_signal,
        "segment_marketing_boost": segment_marketing_boost,
        "reputation_penalty": rep_penalty,
        "influencer_share": influencer_share,
    }
