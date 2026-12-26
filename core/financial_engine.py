"""
Financial engine: P&L, contribution margin, operating profit, cash flow,
working capital, ROAS, Marketing ROI, CAC, LTV, and budget validation.
"""

from __future__ import annotations

from typing import Dict, Any, List
from config.channels import DISTRIBUTION_CHANNEL_IDS
from config.segments import SEGMENTS, SEGMENT_IDS
from core.models import BrandState, QuarterDecision


def validate_budget(
    brand: BrandState,
    decision: QuarterDecision,
    dist_expansion_capex_cr: float,
    intel_cost_cr: float,
    quarterly_budget_cap_cr: float,
) -> Dict[str, Any]:
    product_cr = decision.total_product_invest_cr()
    marketing_cr = decision.total_marketing_cr()
    customer_cr = decision.total_customer_invest_cr()
    pos_cr = max(0.0, decision.positioning_invest_cr)

    # Estimated production working capital commitment (35% upfront cash)
    prod_cash_est_cr = (decision.production_order_lakhs * brand.unit_cogs / 100.0) * 0.35

    total_discretionary_cr = (
        product_cr + marketing_cr + customer_cr + pos_cr + dist_expansion_capex_cr + intel_cost_cr
    )
    total_commitment_cr = total_discretionary_cr + prod_cash_est_cr

    warnings: List[str] = []
    errors: List[str] = []

    if total_discretionary_cr > quarterly_budget_cap_cr:
        errors.append(
            f"Discretionary spend (₹{total_discretionary_cr:.1f} Cr) exceeds quarterly budget cap (₹{quarterly_budget_cap_cr:.1f} Cr)."
        )
    if total_commitment_cr > brand.cash_cr + 35.0:
        errors.append(
            f"Total cash commitment (₹{total_commitment_cr:.1f} Cr) breaches cash + overdraft limit (₹{brand.cash_cr + 35.0:.1f} Cr)."
        )
    elif total_commitment_cr > brand.cash_cr:
        warnings.append(
            f"Projected spend exceeds current cash (₹{brand.cash_cr:.1f} Cr); short-term overdraft interest will apply."
        )
    if decision.discount_pct > 0.30:
        warnings.append("High discount (>30%) may erode brand equity and trigger retailer conflict.")
    if decision.production_order_lakhs < 5.0:
        warnings.append("Very low production order raises high stockout risk.")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "product_cr": product_cr,
        "marketing_cr": marketing_cr,
        "customer_cr": customer_cr,
        "positioning_cr": pos_cr,
        "distribution_capex_cr": dist_expansion_capex_cr,
        "intel_cost_cr": intel_cost_cr,
        "prod_cash_est_cr": prod_cash_est_cr,
        "total_discretionary_cr": total_discretionary_cr,
        "total_commitment_cr": total_commitment_cr,
        "budget_cap_cr": quarterly_budget_cap_cr,
    }


def compute_financials(
    brand: BrandState,
    decision: QuarterDecision,
    pricing_info: Dict[str, Any],
    marketing_info: Dict[str, Any],
    dist_info: Dict[str, Any],
    inv_info: Dict[str, Any],
    segment_brand_shares: Dict[str, Dict[str, float]],
    financial_params: Dict[str, Any],
    event_effects: Dict[str, Any],
    intel_cost_cr: float,
) -> Dict[str, Any]:
    # Determine effective channel mix weighted by brand's segment sales & coverage
    ch_mix_raw = {cid: 0.0 for cid in DISTRIBUTION_CHANNEL_IDS}
    for sid in SEGMENT_IDS:
        seg_w = SEGMENTS[sid]["population_share"] * segment_brand_shares[sid][brand.brand_id]
        pref = SEGMENTS[sid]["channel_preference"]
        for cid in DISTRIBUTION_CHANNEL_IDS:
            ch_mix_raw[cid] += seg_w * pref[cid] * (dist_info["new_coverage"][cid] / 100.0)
    mix_sum = sum(ch_mix_raw.values()) or 1.0
    channel_mix = {cid: v / mix_sum for cid, v in ch_mix_raw.items()}

    # Average selling price (realised net of discounts & bundle)
    asp_inr = pricing_info["effective_base_price"]
    # Slight cannibalisation effective net-realisation drag
    asp_net_inr = asp_inr * (1.0 - dist_info["cannibalisation_pct"] * 0.25)

    # Units sold (lakhs) -> revenue (₹ crore) = lakhs * ₹/pair / 100
    gross_units_lakhs = inv_info["units_sold_lakhs"]
    net_units_lakhs = inv_info["net_units_lakhs"]
    gross_revenue_cr = (gross_units_lakhs * asp_net_inr) / 100.0
    returns_value_cr = ((gross_units_lakhs - net_units_lakhs) * asp_net_inr) / 100.0
    net_revenue_cr = max(0.0, gross_revenue_cr - returns_value_cr)

    # Weighted COGS per pair (affected by raw material shock + quality/sustainability investments)
    cogs_mult = float(event_effects.get("cogs_multiplier", 1.0))
    quality_cogs_delta = (brand.quality - 62.0) * 2.2
    unit_cogs_inr = max(280.0, (brand.unit_cogs + quality_cogs_delta * 0.12) * cogs_mult)
    total_cogs_cr = (net_units_lakhs * unit_cogs_inr) / 100.0

    # Channel commissions, retailer margins & fulfilment
    ch_terms = dist_info["effective_channel_terms"]
    channel_perf: Dict[str, Dict[str, float]] = {}
    total_comm_margin_cr = 0.0
    total_fulfilment_cr = 0.0
    weighted_cac_inr = 0.0

    for cid in DISTRIBUTION_CHANNEL_IDS:
        share = channel_mix[cid]
        c_units = net_units_lakhs * share
        c_rev = net_revenue_cr * share
        t = ch_terms[cid]
        c_comm = c_rev * (t["commission_rate"] + t["retailer_margin"])
        c_fulf = (c_units * t["fulfilment_cost_per_pair"]) / 100.0
        c_cogs = total_cogs_cr * share
        c_contrib = c_rev - c_cogs - c_comm - c_fulf
        total_comm_margin_cr += c_comm
        total_fulfilment_cr += c_fulf
        weighted_cac_inr += t["base_cac_inr"] * share
        channel_perf[cid] = {
            "share": share,
            "units_lakhs": c_units,
            "revenue_cr": c_rev,
            "commission_and_margin_cr": c_comm,
            "fulfilment_cr": c_fulf,
            "cogs_cr": c_cogs,
            "contribution_cr": c_contrib,
            "contribution_margin_pct": (c_contrib / c_rev * 100.0) if c_rev > 0 else 0.0,
        }

    gross_profit_cr = net_revenue_cr - total_cogs_cr
    gross_margin_pct = (gross_profit_cr / net_revenue_cr * 100.0) if net_revenue_cr > 0 else 0.0

    # Contribution = Net Revenue - COGS - Channel commissions/margins - Fulfilment - Marketing - Holding cost
    marketing_cr = marketing_info["total_spend_cr"]
    holding_cost_cr = inv_info["holding_cost_cr"]
    contribution_cr = (
        net_revenue_cr - total_cogs_cr - total_comm_margin_cr - total_fulfilment_cr - marketing_cr - holding_cost_cr
    )
    contribution_margin_pct = (contribution_cr / net_revenue_cr * 100.0) if net_revenue_cr > 0 else 0.0

    # Operating expenses (fixed corp + product R&D + customer retention + dist maintenance + positioning + intel)
    product_cr = decision.total_product_invest_cr()
    customer_cr = decision.total_customer_invest_cr()
    dist_maint_cr = dist_info["maintenance_cost_cr"]
    fixed_opex_cr = float(financial_params["fixed_corporate_opex_cr"])
    pos_cr = max(0.0, decision.positioning_invest_cr)

    total_opex_cr = fixed_opex_cr + product_cr + customer_cr + dist_maint_cr + pos_cr + intel_cost_cr
    operating_profit_cr = contribution_cr - total_opex_cr

    # Interest if cash goes negative
    pre_cash_delta = operating_profit_cr - dist_info["expansion_capex_cr"]
    interest_cr = 0.0
    if brand.cash_cr + pre_cash_delta < 0:
        interest_cr = abs(brand.cash_cr + pre_cash_delta) * float(financial_params["overdraft_interest_rate_q"])

    ebt_cr = operating_profit_cr - interest_cr
    tax_cr = max(0.0, ebt_cr * float(financial_params["tax_rate"]))
    net_profit_cr = ebt_cr - tax_cr

    # Working capital delta estimate (receivables + inventory - payables)
    wc_days_ar = float(financial_params["working_capital_days_receivable"])
    wc_days_ap = float(financial_params["working_capital_days_payable"])
    ar_cr = net_revenue_cr * (wc_days_ar / 90.0)
    ap_cr = total_cogs_cr * (wc_days_ap / 90.0)
    inv_value_cr = (inv_info["ending_inventory_lakhs"] * unit_cogs_inr) / 100.0
    working_capital_cr = ar_cr + inv_value_cr - ap_cr

    prev_inv_val_cr = (inv_info["opening_inventory_lakhs"] * brand.unit_cogs) / 100.0
    wc_change_cr = (inv_value_cr - prev_inv_val_cr) * 0.25  # smooth cash impact

    cash_flow_cr = net_profit_cr - dist_info["expansion_capex_cr"] - wc_change_cr
    ending_cash_cr = brand.cash_cr + cash_flow_cr

    # Marketing & Customer Economics (ROAS != Profit!)
    roas = (net_revenue_cr / marketing_cr) if marketing_cr > 0 else 0.0
    marketing_roi_pct = ((contribution_cr) / marketing_cr * 100.0) if marketing_cr > 0 else 0.0

    # Blended CAC incorporating actual marketing spend per net buyer
    new_cust_share = max(0.25, 1.0 - brand.loyalty / 160.0)
    acquired_lakhs = max(0.05, net_units_lakhs * new_cust_share)
    mkt_cac_inr = (marketing_cr * 100.0) / acquired_lakhs
    blended_cac_inr = 0.55 * weighted_cac_inr + 0.45 * mkt_cac_inr

    # LTV: expected gross contribution per pair * purchase freq * expected retention quarters
    unit_contrib_before_mkt = max(
        60.0,
        (net_revenue_cr - total_cogs_cr - total_comm_margin_cr - total_fulfilment_cr) * 100.0 / max(0.1, net_units_lakhs),
    )
    retention_rate = max(0.25, min(0.88, 0.35 + (brand.loyalty / 100.0) * 0.42 + customer_cr * 0.015))
    expected_quarters = 1.0 / max(0.12, (1.0 - retention_rate))
    ltv_inr = unit_contrib_before_mkt * 0.60 * min(8.0, expected_quarters)
    ltv_cac_ratio = ltv_inr / max(1.0, blended_cac_inr)

    return {
        "asp_inr": asp_net_inr,
        "unit_cogs_inr": unit_cogs_inr,
        "gross_units_lakhs": gross_units_lakhs,
        "net_units_lakhs": net_units_lakhs,
        "gross_revenue_cr": gross_revenue_cr,
        "returns_value_cr": returns_value_cr,
        "revenue_cr": net_revenue_cr,
        "cogs_cr": total_cogs_cr,
        "gross_profit_cr": gross_profit_cr,
        "gross_margin_pct": gross_margin_pct,
        "channel_comm_margin_cr": total_comm_margin_cr,
        "fulfilment_cr": total_fulfilment_cr,
        "marketing_cr": marketing_cr,
        "holding_cost_cr": holding_cost_cr,
        "contribution_cr": contribution_cr,
        "contribution_margin_pct": contribution_margin_pct,
        "product_invest_cr": product_cr,
        "customer_invest_cr": customer_cr,
        "dist_maint_cr": dist_maint_cr,
        "dist_capex_cr": dist_info["expansion_capex_cr"],
        "positioning_invest_cr": pos_cr,
        "intel_cost_cr": intel_cost_cr,
        "fixed_opex_cr": fixed_opex_cr,
        "total_opex_cr": total_opex_cr,
        "operating_profit_cr": operating_profit_cr,
        "interest_cr": interest_cr,
        "tax_cr": tax_cr,
        "net_profit_cr": net_profit_cr,
        "working_capital_cr": working_capital_cr,
        "cash_flow_cr": cash_flow_cr,
        "ending_cash_cr": ending_cash_cr,
        "roas": roas,
        "marketing_roi_pct": marketing_roi_pct,
        "cac_inr": blended_cac_inr,
        "ltv_inr": ltv_inr,
        "ltv_cac_ratio": ltv_cac_ratio,
        "retention_rate": retention_rate,
        "channel_mix": channel_mix,
        "channel_performance": channel_perf,
    }
