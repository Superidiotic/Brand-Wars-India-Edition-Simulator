"""Pages 3, 4 & 5: Executive War Room, Brand Strategy Centre, Competitive Intelligence."""

from __future__ import annotations

import hashlib
import streamlit as st
from config.brands import BRANDS, BRAND_IDS
from config.settings import POSITIONING_AXES
from config.segments import SEGMENTS
from core.models import CampaignState, QuarterDecision
from core.events_engine import get_event_by_id
from core.financial_engine import validate_budget
from core.distribution_engine import compute_distribution_state
from core.market_engine import simulate_quarter, default_decision_for_brand
from core.competitor_engine import generate_imperfect_intelligence
from core.dna_engine import evaluate_journal_accuracy
from core.persistence import save_campaign
from ui.theme import render_masthead, render_kpi_strip, render_analyst_note, render_data_badges
from ui.charts import chart_market_share_trend, chart_revenue_vs_profit, chart_perceptual_map


def _decision_receipt_id(campaign_id: str, q: int, brand_id: str) -> str:
    short_hash = hashlib.md5(f"{campaign_id}-{q}-{brand_id}".encode()).hexdigest()[:4].upper()
    return f"BW-Q{q:02d}-{brand_id[:3].upper()}-{short_hash}"


def render_war_room(campaign: CampaignState, draft: QuarterDecision, mode: str) -> None:
    pid = campaign.player_brand_id
    b = campaign.brands[pid]
    q = campaign.current_quarter
    pending_ev = get_event_by_id(campaign.pending_event_id or "steady_festive_quarter")

    render_masthead(
        f"EXECUTIVE WAR ROOM / MARKET CONDITIONS · Q{min(q, campaign.total_quarters):02d}",
        f"{BRANDS[pid]['name']} — Command Desk",
        f"CAMPAIGN {campaign.campaign_id} · SEED {campaign.scenario_config['random_seed']}",
    )

    render_data_badges(show_output=True, show_assumed=True)

    # Top KPI strip
    last_rec = campaign.history[-1] if campaign.history else None
    if last_rec:
        pf = last_rec["brands"][pid]["financials"]
        share_pct = last_rec["unit_market_shares"][pid] * 100.0
        kpi_items = [
            ("Unit Market Share", f"{share_pct:.1f}%", f"Rev Share: {last_rec['revenue_market_shares'][pid]*100:.1f}%"),
            ("Net Revenue", f"₹{pf['revenue_cr']:.1f} Cr", f"ASP: ₹{pf['asp_inr']:,.0f}"),
            ("Contribution", f"₹{pf['contribution_cr']:.1f} Cr", f"Margin: {pf['contribution_margin_pct']:.1f}%"),
            ("Operating Profit", f"₹{pf['operating_profit_cr']:.1f} Cr", f"ROAS: {pf['roas']:.2f}x"),
            ("Cash Balance", f"₹{b.cash_cr:.1f} Cr", f"Inventory: {b.inventory_lakhs:.1f} L"),
            ("Brand Equity", f"{b.equity:.1f}/100", f"Loyalty: {b.loyalty:.1f}/100"),
        ]
    else:
        kpi_items = [
            ("Starting Share Est.", "33.3%", "Baseline assumption"),
            ("Start List MRP", f"₹{b.list_price:,.0f}", f"Unit COGS: ₹{b.unit_cogs:,.0f}"),
            ("Awareness", f"{b.awareness:.1f}/100", "Initial index"),
            ("Brand Equity", f"{b.equity:.1f}/100", "Initial index"),
            ("Cash Balance", f"₹{b.cash_cr:.1f} Cr", f"Budget Cap: ₹{BRANDS[pid]['assumptions']['quarterly_budget_cap_cr']:.0f} Cr"),
            ("Opening Inventory", f"{b.inventory_lakhs:.1f} L", "Pairs ready to ship"),
        ]
    render_kpi_strip(kpi_items)

    # Market Conditions Briefing
    if not campaign.completed:
        render_analyst_note(
            f"MARKET INTELLIGENCE BRIEFING / Q{q:02d} — {pending_ev['category'].upper()}",
            f"<strong>{pending_ev['title']}</strong><br/>{pending_ev['description']}<br/>"
            f"<span class='bw-meta'>CAUSAL CHAIN:</span> {pending_ev['causal_chain']}",
        )
    else:
        render_analyst_note(
            "CAMPAIGN CLOSED",
            "All 12 quarters are complete. Review the Final Strategy Audit or export the 19-sheet formula-driven Excel workbook.",
        )

    # Budget validation & Execute Quarter box
    dist_preview = compute_distribution_state(b, draft, pending_ev.get("effects", {}))
    intel_cost = float(campaign.scenario_config["intelligence_tier_costs_cr"].get(draft.intelligence_tier, 0.0))
    budget_cap = float(BRANDS[pid]["assumptions"]["quarterly_budget_cap_cr"])
    val = validate_budget(b, draft, dist_preview["expansion_capex_cr"], intel_cost, budget_cap)

    c_chart1, c_chart2 = st.columns(2, gap="medium")
    with c_chart1:
        st.plotly_chart(chart_market_share_trend(campaign, mode), use_container_width=True)
    with c_chart2:
        st.plotly_chart(chart_revenue_vs_profit(campaign, mode), use_container_width=True)

    # Decision Commit Strip
    if not campaign.completed:
        st.markdown("### Commit Quarter Decisions")
        receipt_id = _decision_receipt_id(campaign.campaign_id, q, pid)
        st.markdown(
            f"""
            <div class="bw-receipt">
                <strong>DECISION RECEIPT PREVIEW · {receipt_id}</strong><br/>
                MRP: ₹{draft.list_price:,.0f} · Discount: {draft.discount_pct*100:.0f}% · Launches: {draft.new_launches} · Order: {draft.production_order_lakhs:.1f} L pairs<br/>
                Product: ₹{val['product_cr']:.1f} Cr · Marketing: ₹{val['marketing_cr']:.1f} Cr · Customer: ₹{val['customer_cr']:.1f} Cr · Dist CapEx: ₹{val['distribution_capex_cr']:.1f} Cr · Intel: ₹{val['intel_cost_cr']:.1f} Cr<br/>
                <strong>Total Discretionary: ₹{val['total_discretionary_cr']:.1f} Cr / ₹{val['budget_cap_cr']:.1f} Cr cap</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )

        for err in val["errors"]:
            st.error(err)
        for warn in val["warnings"]:
            st.warning(warn)

        btn_c1, btn_c2, btn_c3 = st.columns([1.4, 1, 1])
        with btn_c1:
            if st.button(f"Close Q{q:02d} & Run Market Simulation", type="primary", disabled=not val["valid"], use_container_width=True):
                updated_camp, rec = simulate_quarter(campaign, draft)
                # Backfill any matching Decision Journal entry
                for j in updated_camp.journal:
                    if j.quarter == rec["quarter"]:
                        pf = rec["brands"][pid]["financials"]
                        sh = rec["unit_market_shares"][pid] * 100.0
                        j.actual_revenue_cr = round(pf["revenue_cr"], 2)
                        j.actual_share_pct = round(sh, 1)
                        j.actual_contribution_cr = round(pf["contribution_cr"], 2)
                        j.prediction_accuracy_score = evaluate_journal_accuracy(
                            j.expected_revenue_cr, j.actual_revenue_cr,
                            j.expected_share_pct, j.actual_share_pct,
                            j.expected_contribution_cr, j.actual_contribution_cr,
                        )
                save_campaign(updated_camp)
                st.session_state["campaign"] = updated_camp
                if not updated_camp.completed:
                    st.session_state["draft_decision"] = default_decision_for_brand(
                        updated_camp.brands[pid], updated_camp.current_quarter
                    )
                st.session_state["last_closed_q"] = rec["quarter"]
                st.success(f"Quarter Q{rec['quarter']:02d} closed. Results are in. Receipt: {receipt_id}")
                st.rerun()
        with btn_c2:
            if st.button("Open Pricing & Product Lab", use_container_width=True):
                st.session_state["active_page"] = "7. Pricing & Product Lab"
                st.rerun()
        with btn_c3:
            if st.button("Log Decision Journal", use_container_width=True):
                st.session_state["active_page"] = "11. Decision Journal"
                st.rerun()

    # Last closed quarter digest
    if last_rec:
        st.markdown(f"### Q{last_rec['quarter']:02d} Quarter Review — Competitor Moves")
        for bid, expl in last_rec.get("competitor_explanations", {}).items():
            st.markdown(
                f"""
                <div class="bw-panel">
                    <span class="bw-meta">{expl['brand_name'].upper()} · {expl['archetype'].upper()}</span><br/>
                    <strong>Signals:</strong> {expl['observable_signals']['price_signal']} · {expl['observable_signals']['launch_signal']} · {expl['observable_signals']['channel_signal']}<br/>
                    <strong>Analyst Interpretation:</strong> {' '.join(expl['summary_reasons'])}<br/>
                    <span class="bw-meta">Likely Impact: {expl['player_impact']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_brand_strategy_centre(campaign: CampaignState, draft: QuarterDecision, mode: str) -> None:
    pid = campaign.player_brand_id
    b = campaign.brands[pid]

    render_masthead(
        "BRAND STRATEGY CENTRE / POSITIONING REVIEW",
        "Strategic Positioning & Perceptual Map",
        f"CURRENT VS. TARGET POSITIONING · Q{min(campaign.current_quarter, campaign.total_quarters):02d}",
    )

    render_analyst_note(
        "POSITIONING INERTIA RULE",
        "You cannot reposition a footwear brand overnight. Each quarter, actual brand perception moves only partially toward your target, scaled by your Positioning Investment. Consistent multi-quarter execution is required.",
    )

    c_ctrl, c_map = st.columns([1.0, 1.35], gap="large")
    with c_ctrl:
        st.markdown("#### Target Strategic Priorities")
        new_target = {}
        for key, left_lbl, right_lbl in POSITIONING_AXES:
            cur = b.positioning.get(key, 50.0)
            new_target[key] = st.slider(
                f"{left_lbl} ↔ {right_lbl} (Current: {cur:.0f})",
                0.0, 100.0, float(draft.target_positioning.get(key, cur)), 1.0,
                key=f"pos_{key}",
            )
        draft.target_positioning = new_target
        draft.positioning_invest_cr = st.number_input(
            "Quarterly Repositioning Investment (₹ Cr)", 0.0, 8.0, float(draft.positioning_invest_cr), 0.2
        )

        st.markdown("#### Axis Selection for Map")
        axis_map = {f"{l} vs {r}": k for k, l, r in POSITIONING_AXES}
        x_lbl = st.selectbox("Horizontal Axis", list(axis_map.keys()), index=0)
        y_lbl = st.selectbox("Vertical Axis", list(axis_map.keys()), index=1)

    with c_map:
        st.plotly_chart(
            chart_perceptual_map(campaign, mode, axis_map[x_lbl], axis_map[y_lbl]),
            use_container_width=True,
        )
        st.markdown(
            "<div class='bw-source-foot'>Source: Model-generated perceptual coordinates vs. assumed segment ideal points. Not empirical consumer survey data.</div>",
            unsafe_allow_html=True,
        )


def render_competitive_intelligence(campaign: CampaignState, draft: QuarterDecision, mode: str) -> None:
    pid = campaign.player_brand_id
    render_masthead(
        "COMPETITIVE INTELLIGENCE / FIELD NOTES",
        "Imperfect Competitor Signals",
        "CONFIDENCE-WEIGHTED ESTIMATES",
    )

    render_analyst_note(
        "INFORMATION ASYMMETRY",
        "You never see exact rival budgets, margins, or internal plans. Purchase higher-tier intelligence to narrow estimation bands before committing major pricing or media moves.",
    )

    costs = campaign.scenario_config["intelligence_tier_costs_cr"]
    tier_labels = {
        "basic": f"Basic Public Signals (₹{costs['basic']:.1f} Cr · Low confidence)",
        "standard": f"Standard Retail Audit (₹{costs['standard']:.1f} Cr · Medium confidence)",
        "deep": f"Deep Syndicated Panel (₹{costs['deep']:.1f} Cr · High confidence)",
    }
    chosen = st.radio(
        "Select Intelligence Tier for Next Quarter",
        list(tier_labels.keys()),
        index=list(tier_labels.keys()).index(draft.intelligence_tier),
        format_func=lambda k: tier_labels[k],
        horizontal=True,
    )
    draft.intelligence_tier = chosen

    competitors = [campaign.brands[bid] for bid in BRAND_IDS if bid != pid]
    last_rec = campaign.history[-1] if campaign.history else None
    intel_rows = generate_imperfect_intelligence(
        competitors,
        last_rec,
        chosen,
        campaign.scenario_config["intelligence_error_std"],
        int(campaign.scenario_config["random_seed"]),
        campaign.current_quarter,
    )

    for row in intel_rows:
        seg_name = SEGMENTS.get(row["strongest_segment"], {}).get("name", row["strongest_segment"])
        st.markdown(
            f"""
            <div class="bw-panel">
                <div style="display:flex; justify-content:space-between; align-items:baseline;">
                    <h3 style="margin:0;">{row['name']}</h3>
                    <span class="bw-meta">CONFIDENCE: {row['confidence_label']}</span>
                </div>
                <div style="margin:10px 0; display:grid; grid-template-columns:repeat(4,1fr); gap:10px;" class="bw-mono">
                    <div><span class="bw-meta">Est. Price Band</span><br/><strong>{row['price_band']}</strong></div>
                    <div><span class="bw-meta">Est. Media Spend</span><br/><strong>₹{row['est_marketing_intensity_cr']:.1f} Cr</strong></div>
                    <div><span class="bw-meta">Est. Unit Share</span><br/><strong>{row['est_market_share_pct']:.1f}%</strong></div>
                    <div><span class="bw-meta">Est. Brand Equity</span><br/><strong>{row['est_brand_equity']:.1f}/100</strong></div>
                </div>
                <div style="font-size:0.86rem;">
                    <strong>Observable Signals:</strong>
                    {row['observable_signals']['price_signal']} · {row['observable_signals']['launch_signal']} · {row['observable_signals']['channel_signal']}<br/>
                    <span class="bw-meta">Estimated Strongest Segment: {seg_name}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(row["confidence_pct"] / 100.0)
