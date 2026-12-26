"""
Master market orchestration engine.
Creates new campaigns, clones states cleanly for What-If Lab, and executes full reproducible quarters.
"""

from __future__ import annotations

import copy
import uuid
from typing import Dict, Any, Optional, Tuple

from config.brands import BRANDS, BRAND_IDS
from config.segments import SEGMENTS, SEGMENT_IDS
from config.channels import MARKETING_CHANNEL_IDS, DISTRIBUTION_CHANNEL_IDS
from config.settings import (
    DEFAULT_SCENARIO_CONFIG,
    DEFAULT_FINANCIAL_PARAMS,
    DEFAULT_SCORING_WEIGHTS,
)
from core.models import BrandState, QuarterDecision, CampaignState
from core.pricing_engine import compute_pricing_effects
from core.marketing_engine import compute_marketing_effects
from core.distribution_engine import compute_distribution_state
from core.inventory_engine import compute_inventory_and_fulfilment
from core.consumer_engine import calculate_segment_demand, evolve_segment_shares
from core.financial_engine import compute_financials, validate_budget
from core.competitor_engine import generate_competitor_decision
from core.events_engine import select_quarter_event


def create_new_campaign(
    player_brand_id: str,
    scenario_overrides: Optional[Dict[str, Any]] = None,
    brand_overrides: Optional[Dict[str, Any]] = None,
) -> CampaignState:
    cfg = copy.deepcopy(DEFAULT_SCENARIO_CONFIG)
    if scenario_overrides:
        cfg.update(scenario_overrides)

    fin = copy.deepcopy(DEFAULT_FINANCIAL_PARAMS)
    weights = copy.deepcopy(DEFAULT_SCORING_WEIGHTS)

    brands: Dict[str, BrandState] = {}
    for bid in BRAND_IDS:
        bdata = BRANDS[bid]
        a = copy.deepcopy(bdata["assumptions"])
        if bid == player_brand_id and brand_overrides:
            a.update(brand_overrides)

        brands[bid] = BrandState(
            brand_id=bid,
            name=bdata["name"],
            quarter=0,
            awareness=float(a["starting_awareness"]),
            equity=float(a["starting_equity"]),
            quality=float(a["starting_quality"]),
            design=float(a["starting_design"]),
            innovation=float(a["starting_innovation"]),
            comfort=float(a["starting_comfort"]),
            durability=float(a["starting_durability"]),
            sustainability=float(a["starting_sustainability"]),
            list_price=float(a["starting_list_price"]),
            effective_price=float(a["starting_list_price"] * 0.94),
            unit_cogs=float(a["starting_unit_cogs"]),
            cash_cr=float(a["starting_cash_cr"]),
            inventory_lakhs=float(a["starting_inventory_lakhs"]),
            in_transit_lakhs=0.0,
            retailer_satisfaction=float(a["starting_retailer_satisfaction"]),
            loyalty=float(a["starting_loyalty"]),
            defect_rate=float(a["starting_defect_rate"]),
            return_rate=float(a["starting_return_rate"]),
            active_variants=14 if bid != "redtape" else 16,
            positioning=dict(a["positioning"]),
            target_positioning=dict(a["positioning"]),
            distribution_coverage=dict(a["distribution_coverage"]),
            last_market_share=0.333,
            last_segment_shares={sid: 0.333 for sid in SEGMENT_IDS},
            last_marketing_total_cr=24.0,
        )

    seg_shares = {sid: SEGMENTS[sid]["population_share"] for sid in SEGMENT_IDS}
    first_event = select_quarter_event(1, cfg["random_seed"], cfg["enable_market_shocks"])

    return CampaignState(
        campaign_id=str(uuid.uuid4())[:8],
        player_brand_id=player_brand_id,
        current_quarter=1,
        total_quarters=int(cfg["total_quarters"]),
        scenario_config=cfg,
        financial_params=fin,
        scoring_weights=weights,
        brands=brands,
        segment_shares_state=seg_shares,
        pending_event_id=first_event["id"],
    )


def default_decision_for_brand(brand: BrandState, quarter: int) -> QuarterDecision:
    return QuarterDecision(
        brand_id=brand.brand_id,
        quarter=quarter,
        list_price=brand.list_price,
        discount_pct=0.08,
        bundle_offer=False,
        segment_offer_target="none",
        segment_offer_discount_pct=0.0,
        quality_invest_cr=2.2,
        design_invest_cr=1.6,
        innovation_invest_cr=1.6,
        comfort_durability_invest_cr=1.6,
        sustainability_invest_cr=0.8,
        defect_control_invest_cr=1.0,
        new_launches=1,
        variant_delta=0,
        marketing_spend={
            "instagram": 5.0,
            "youtube": 4.5,
            "influencer": 3.0,
            "search": 2.5,
            "marketplace_ads": 4.0,
            "offline": 3.0,
            "events": 1.8,
            "retail_visibility": 2.7,
            "collaborations": 1.5,
        },
        distribution_invest_pts={cid: 0.0 for cid in DISTRIBUTION_CHANNEL_IDS},
        loyalty_program_cr=0.9,
        repeat_campaign_cr=0.7,
        customer_service_cr=0.7,
        influencer_community_cr=0.5,
        referral_program_cr=0.4,
        production_order_lakhs=round(max(18.0, brand.last_units_sold_lakhs or 22.0), 1),
        target_positioning=dict(brand.positioning),
        positioning_invest_cr=0.6,
        intelligence_tier="basic",
    )


def simulate_quarter(
    campaign: CampaignState,
    player_decision: QuarterDecision,
    override_event_id: Optional[str] = None,
    mutate_campaign: bool = True,
) -> Tuple[CampaignState, Dict[str, Any]]:
    """
    Runs one complete reproducible quarter.
    If mutate_campaign=False, runs on a deep clone (used by What-If Lab).
    """
    state = campaign if mutate_campaign else copy.deepcopy(campaign)
    q = state.current_quarter
    cfg = state.scenario_config
    fin_params = state.financial_params
    seed = int(cfg["random_seed"])

    event = select_quarter_event(
        q,
        seed,
        bool(cfg.get("enable_market_shocks", True)),
        override_event_id=override_event_id or state.pending_event_id,
    )
    ev_effects = event.get("effects", {})

    # Market size & growth
    base_consumers = float(cfg["base_market_consumers_lakhs"])
    q_growth = float(cfg["base_quarterly_market_growth"]) + float(ev_effects.get("market_growth_delta", 0.0))
    total_consumers_lakhs = base_consumers * ((1.0 + q_growth) ** (q - 1))

    # Build decisions for all 3 brands
    decisions: Dict[str, QuarterDecision] = {state.player_brand_id: player_decision}
    comp_explanations: Dict[str, Any] = {}
    player_state = state.brands[state.player_brand_id]

    for bid in BRAND_IDS:
        if bid == state.player_brand_id:
            continue
        c_dec, c_expl = generate_competitor_decision(
            state.brands[bid],
            player_state,
            player_decision,
            q,
            event,
            float(cfg["competitor_aggressiveness"]),
            seed,
        )
        decisions[bid] = c_dec
        comp_explanations[bid] = c_expl

    # 1. Pricing, Marketing & Distribution effects for each brand
    pricing_by_brand = {}
    marketing_by_brand = {}
    dist_by_brand = {}
    for bid in BRAND_IDS:
        b = state.brands[bid]
        d = decisions[bid]
        pricing_by_brand[bid] = compute_pricing_effects(b, d, fin_params)
        marketing_by_brand[bid] = compute_marketing_effects(b, d, ev_effects)
        dist_by_brand[bid] = compute_distribution_state(b, d, ev_effects)

    # 2. Segment demand via Softmax choice model
    seg_shares, potential_demand_lakhs, utility_comps = calculate_segment_demand(
        state.brands,
        pricing_by_brand,
        marketing_by_brand,
        dist_by_brand,
        state.segment_shares_state,
        total_consumers_lakhs,
        float(cfg["softmax_temperature"]),
        ev_effects,
    )

    # 3. Inventory & Financials for each brand
    inv_by_brand = {}
    fin_by_brand = {}
    intel_costs = cfg["intelligence_tier_costs_cr"]

    for bid in BRAND_IDS:
        b = state.brands[bid]
        d = decisions[bid]
        intel_cost = float(intel_costs.get(d.intelligence_tier, 0.0)) if bid == state.player_brand_id else 0.0

        # Estimate weighted return multiplier from channel coverage
        d_terms = dist_by_brand[bid]["effective_channel_terms"]
        cov = dist_by_brand[bid]["new_coverage"]
        cov_sum = sum(cov.values()) or 1.0
        w_ret_mult = sum((cov[cid] / cov_sum) * d_terms[cid]["return_multiplier"] for cid in DISTRIBUTION_CHANNEL_IDS)

        inv_info = compute_inventory_and_fulfilment(
            b, d, potential_demand_lakhs[bid], fin_params, ev_effects, w_ret_mult
        )
        fin_info = compute_financials(
            b, d, pricing_by_brand[bid], marketing_by_brand[bid],
            dist_by_brand[bid], inv_info, seg_shares, fin_params, ev_effects, intel_cost
        )
        inv_by_brand[bid] = inv_info
        fin_by_brand[bid] = fin_info

    # Realised market shares based on actual net units sold
    total_units_sold = sum(fin_by_brand[bid]["net_units_lakhs"] for bid in BRAND_IDS) or 1.0
    total_rev = sum(fin_by_brand[bid]["revenue_cr"] for bid in BRAND_IDS) or 1.0
    unit_market_shares = {bid: fin_by_brand[bid]["net_units_lakhs"] / total_units_sold for bid in BRAND_IDS}
    rev_market_shares = {bid: fin_by_brand[bid]["revenue_cr"] / total_rev for bid in BRAND_IDS}

    # 4. Update brand states (product attributes, equity, loyalty, positioning inertia, cash, inventory)
    brand_snapshots: Dict[str, Any] = {}
    for bid in BRAND_IDS:
        b = state.brands[bid]
        d = decisions[bid]
        p_info = pricing_by_brand[bid]
        m_info = marketing_by_brand[bid]
        d_info = dist_by_brand[bid]
        i_info = inv_by_brand[bid]
        f_info = fin_by_brand[bid]

        # Product quality/design/innovation/comfort/sustainability gradual updates
        b.quality = max(25.0, min(98.0, b.quality + d.quality_invest_cr * 0.65 - 0.55))
        b.design = max(25.0, min(98.0, b.design + d.design_invest_cr * 0.72 + d.new_launches * 0.45 - 0.65))
        b.innovation = max(25.0, min(98.0, b.innovation + d.innovation_invest_cr * 0.75 + d.new_launches * 0.4 - 0.6))
        b.comfort = max(25.0, min(98.0, b.comfort + d.comfort_durability_invest_cr * 0.60 - 0.45))
        b.durability = max(25.0, min(98.0, b.durability + d.comfort_durability_invest_cr * 0.55 - 0.40))
        b.sustainability = max(20.0, min(98.0, b.sustainability + d.sustainability_invest_cr * 1.15 - 0.35))
        b.active_variants = max(6, min(40, b.active_variants + d.variant_delta))

        # Awareness & equity
        b.awareness = max(15.0, min(98.0, b.awareness + m_info["awareness_delta"]))
        eco_bonus = float(ev_effects.get("equity_bonus_sustainable", 0.0)) if b.sustainability >= 55 else 0.0
        stockout_eq_hit = -i_info["stockout_rate"] * 6.5
        b.equity = max(
            15.0,
            min(98.0, b.equity + m_info["equity_delta"] + p_info["promo_equity_penalty"] + eco_bonus + stockout_eq_hit),
        )

        # Loyalty
        loyalty_gain = (d.loyalty_program_cr * 0.85 + d.repeat_campaign_cr * 0.65 + d.customer_service_cr * 0.70 + d.referral_program_cr * 0.50)
        b.loyalty = max(20.0, min(95.0, b.loyalty + loyalty_gain - 1.35 - i_info["stockout_rate"] * 8.0))

        # Retailer satisfaction
        ret_sat_delta = -d_info["conflict_score"] * 0.08 - i_info["stockout_rate"] * 18.0 * float(fin_params["stockout_penalty_rate"]) * 4.0 + 0.8
        b.retailer_satisfaction = max(15.0, min(98.0, b.retailer_satisfaction + ret_sat_delta))

        # Positioning inertia (cannot jump instantly; requires investment & time)
        move_speed = min(0.32, 0.08 + d.positioning_invest_cr * 0.08)
        for ax, target_val in d.target_positioning.items():
            cur_val = b.positioning.get(ax, 50.0)
            b.positioning[ax] = cur_val + (float(target_val) - cur_val) * move_speed
        b.target_positioning = dict(d.target_positioning)

        # Financial & Ops state
        b.quarter = q
        b.list_price = p_info["list_price"]
        b.effective_price = p_info["effective_base_price"]
        b.unit_cogs = f_info["unit_cogs_inr"]
        b.cash_cr = f_info["ending_cash_cr"]
        b.inventory_lakhs = i_info["ending_inventory_lakhs"]
        b.in_transit_lakhs = i_info["new_in_transit_lakhs"]
        b.defect_rate = i_info["defect_rate"]
        b.return_rate = i_info["return_rate"]
        b.distribution_coverage = d_info["new_coverage"]
        b.last_units_sold_lakhs = f_info["net_units_lakhs"]
        b.last_revenue_cr = f_info["revenue_cr"]
        b.last_contribution_cr = f_info["contribution_cr"]
        b.last_operating_profit_cr = f_info["operating_profit_cr"]
        b.last_market_share = unit_market_shares[bid]
        b.last_channel_shares = f_info["channel_mix"]
        b.last_segment_shares = {sid: seg_shares[sid][bid] for sid in SEGMENT_IDS}
        b.last_marketing_total_cr = m_info["total_spend_cr"]
        if d.discount_pct >= 0.15:
            b.consecutive_discount_quarters += 1
        else:
            b.consecutive_discount_quarters = 0

        brand_snapshots[bid] = {
            "decision": d.to_dict(),
            "pricing": p_info,
            "marketing": m_info,
            "distribution": d_info,
            "inventory": i_info,
            "financials": f_info,
            "unit_market_share": unit_market_shares[bid],
            "revenue_market_share": rev_market_shares[bid],
            "state_after": b.to_dict(),
        }

    # Evolve customer segment shares
    state.segment_shares_state = evolve_segment_shares(state.segment_shares_state, ev_effects)

    quarter_record = {
        "quarter": q,
        "event": event,
        "total_consumers_lakhs": total_consumers_lakhs,
        "segment_shares": dict(state.segment_shares_state),
        "segment_brand_shares": seg_shares,
        "utility_components": utility_comps,
        "brands": brand_snapshots,
        "competitor_explanations": comp_explanations,
        "unit_market_shares": unit_market_shares,
        "revenue_market_shares": rev_market_shares,
    }

    state.history.append(quarter_record)
    state.current_quarter = q + 1
    if state.current_quarter > state.total_quarters:
        state.completed = True
        state.pending_event_id = None
    else:
        next_ev = select_quarter_event(state.current_quarter, seed, bool(cfg.get("enable_market_shocks", True)))
        state.pending_event_id = next_ev["id"]

    return state, quarter_record
