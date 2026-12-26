"""Inventory & Operations engine: replenishment, lead times, stockouts, returns & holding cost."""

from __future__ import annotations

from typing import Dict, Any
from core.models import BrandState, QuarterDecision


def compute_inventory_and_fulfilment(
    brand: BrandState,
    decision: QuarterDecision,
    potential_demand_lakhs: float,
    financial_params: Dict[str, Any],
    event_effects: Dict[str, Any],
    weighted_return_mult: float,
) -> Dict[str, Any]:
    lead_share = float(financial_params["replenishment_lead_time_share"])
    repl_mult = float(event_effects.get("replenishment_multiplier", 1.0))

    order_qty = max(0.0, float(decision.production_order_lakhs))
    arrived_from_order = order_qty * lead_share * repl_mult
    next_in_transit = max(0.0, order_qty - arrived_from_order)

    opening_inv = max(0.0, brand.inventory_lakhs)
    total_available = opening_inv + brand.in_transit_lakhs + arrived_from_order

    # Forecast accuracy & actual fulfilled sales
    units_sold_lakhs = min(total_available, potential_demand_lakhs)
    stockout_lakhs = max(0.0, potential_demand_lakhs - total_available)
    stockout_rate = (stockout_lakhs / potential_demand_lakhs) if potential_demand_lakhs > 0 else 0.0

    ending_inv_lakhs = max(0.0, total_available - units_sold_lakhs)
    avg_inv_lakhs = max(0.1, (opening_inv + ending_inv_lakhs) / 2.0)

    # Inventory turnover (quarterly annualised)
    inv_turnover = (units_sold_lakhs * 4.0) / avg_inv_lakhs

    # Holding cost in ₹ crore: lakhs * 1e5 pairs * ₹/pair / 1e7 = lakhs * ₹/pair / 100
    holding_cost_per_pair = float(financial_params["inventory_holding_cost_per_pair_q"])
    holding_cost_cr = (ending_inv_lakhs * holding_cost_per_pair) / 100.0

    # Defect rate & return rate respond to defect_control investment & quality
    defect_ctrl_eff = min(0.018, decision.defect_control_invest_cr * 0.0045)
    new_defect_rate = max(0.012, min(0.075, brand.defect_rate * 1.02 - defect_ctrl_eff + (0.002 if decision.new_launches > 2 else 0.0)))

    base_return = 0.045 + new_defect_rate * 0.72
    effective_return_rate = max(0.025, min(0.18, base_return * weighted_return_mult))
    returned_units_lakhs = units_sold_lakhs * effective_return_rate
    net_units_lakhs = max(0.0, units_sold_lakhs - returned_units_lakhs * 0.55)  # 45% resalable

    # Forecast error (comparing player's order vs realised demand)
    forecast_error_pct = (
        abs(order_qty - potential_demand_lakhs) / max(0.1, potential_demand_lakhs)
    ) * 100.0

    return {
        "opening_inventory_lakhs": opening_inv,
        "in_transit_received_lakhs": brand.in_transit_lakhs,
        "arrived_from_order_lakhs": arrived_from_order,
        "new_in_transit_lakhs": next_in_transit,
        "total_available_lakhs": total_available,
        "potential_demand_lakhs": potential_demand_lakhs,
        "units_sold_lakhs": units_sold_lakhs,
        "stockout_lakhs": stockout_lakhs,
        "stockout_rate": stockout_rate,
        "ending_inventory_lakhs": ending_inv_lakhs,
        "inventory_turnover": inv_turnover,
        "holding_cost_cr": holding_cost_cr,
        "defect_rate": new_defect_rate,
        "return_rate": effective_return_rate,
        "returned_units_lakhs": returned_units_lakhs,
        "net_units_lakhs": net_units_lakhs,
        "forecast_error_pct": forecast_error_pct,
    }
