"""Page 10: Finance and Operations."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from core.models import CampaignState, QuarterDecision
from ui.theme import render_masthead, render_kpi_strip, render_analyst_note, render_data_badges
from ui.charts import chart_contribution_waterfall


def render_finance_operations(campaign: CampaignState, draft: QuarterDecision, mode: str) -> None:
    pid = campaign.player_brand_id
    b = campaign.brands[pid]

    render_masthead(
        f"FINANCE & OPERATIONS / Q{min(campaign.current_quarter, campaign.total_quarters):02d}",
        "Unit Economics, Cash Flow & Inventory",
        f"CASH BALANCE: ₹{b.cash_cr:.1f} Cr",
    )
    render_data_badges(show_output=True)

    st.markdown("### Next-Quarter Production Order Planning")
    est_demand = max(12.0, b.last_units_sold_lakhs or 22.0)
    draft.production_order_lakhs = st.slider(
        f"Production Order Quantity (Lakh pairs) — Opening Inv: {b.inventory_lakhs:.1f} L | In-Transit: {b.in_transit_lakhs:.1f} L",
        4.0, 75.0, float(draft.production_order_lakhs), 0.5,
    )
    st.caption(
        f"85% of ordered stock arrives in the same quarter (subject to supply-chain shocks); 15% remains in transit. "
        f"Estimated working capital upfront: ₹{(draft.production_order_lakhs * b.unit_cogs / 100.0) * 0.35:.1f} Cr. Reference last demand: {est_demand:.1f} L."
    )

    if not campaign.history:
        st.info("Close Q01 from the Executive War Room to view the full P&L waterfall, cash flow, and inventory turnover.")
        return

    latest = campaign.history[-1]["brands"][pid]
    f = latest["financials"]
    inv = latest["inventory"]

    render_kpi_strip([
        ("Gross Margin", f"{f['gross_margin_pct']:.1f}%", f"₹{f['gross_profit_cr']:.1f} Cr"),
        ("Contribution Margin", f"{f['contribution_margin_pct']:.1f}%", f"₹{f['contribution_cr']:.1f} Cr"),
        ("Operating Profit", f"₹{f['operating_profit_cr']:.1f} Cr", f"Net Profit: ₹{f['net_profit_cr']:.1f} Cr"),
        ("ROAS vs Mkt ROI", f"{f['roas']:.2f}x", f"ROI: {f['marketing_roi_pct']:.1f}%"),
        ("LTV / CAC", f"{f['ltv_cac_ratio']:.2f}x", f"CAC: ₹{f['cac_inr']:.0f} · LTV: ₹{f['ltv_inr']:.0f}"),
        ("Stockout / Returns", f"{inv['stockout_rate']*100:.1f}%", f"Returns: {inv['return_rate']*100:.1f}%"),
    ])

    st.plotly_chart(
        chart_contribution_waterfall(f, mode, f"Q{campaign.history[-1]['quarter']:02d} Profit Bridge — Net Revenue to Operating Profit (₹ Cr)"),
        use_container_width=True,
    )

    # Full Historical P&L Table
    rows = []
    for rec in campaign.history:
        rf = rec["brands"][pid]["financials"]
        ri = rec["brands"][pid]["inventory"]
        rows.append({
            "Q": f"Q{rec['quarter']:02d}",
            "Net Rev (₹Cr)": round(rf["revenue_cr"], 2),
            "COGS (₹Cr)": round(rf["cogs_cr"], 2),
            "Contribution (₹Cr)": round(rf["contribution_cr"], 2),
            "Op Profit (₹Cr)": round(rf["operating_profit_cr"], 2),
            "Cash Flow (₹Cr)": round(rf["cash_flow_cr"], 2),
            "End Cash (₹Cr)": round(rf["ending_cash_cr"], 2),
            "Inv (L)": round(ri["ending_inventory_lakhs"], 1),
            "Turnover (x)": round(ri["inventory_turnover"], 2),
            "Forecast Err %": round(ri["forecast_error_pct"], 1),
        })
    st.markdown("### Quarterly Financial & Operational Ledger")
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    render_analyst_note(
        "REVENUE VS. CONTRIBUTION CHECK",
        "ROAS measures top-line revenue per rupee of advertising, not profit. Always evaluate Marketing ROI, LTV/CAC, and ending Cash Flow alongside Revenue growth.",
    )
