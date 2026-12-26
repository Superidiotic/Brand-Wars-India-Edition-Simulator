"""Pages 6, 7, 8 & 9: Consumer Insights, Pricing & Product Lab, Marketing Command Centre, Distribution Control Room."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from config.segments import SEGMENTS, SEGMENT_IDS
from config.channels import (
    MARKETING_CHANNELS,
    MARKETING_CHANNEL_IDS,
    DISTRIBUTION_CHANNELS,
    DISTRIBUTION_CHANNEL_IDS,
)
from core.models import CampaignState, QuarterDecision
from ui.theme import render_masthead, render_analyst_note, render_data_badges
from ui.charts import chart_segment_shares_bar


def render_consumer_insights(campaign: CampaignState, mode: str) -> None:
    render_masthead(
        "CONSUMER PULSE / SEGMENT RESEARCH",
        "Customer Segments & Evolving Preferences",
        "5 OVERLAPPING FOOTWEAR SEGMENTS",
    )
    render_data_badges(show_assumed=True, show_output=True)

    rows = []
    for sid in SEGMENT_IDS:
        s = SEGMENTS[sid]
        cur_share = campaign.segment_shares_state.get(sid, s["population_share"]) * 100.0
        rows.append({
            "Segment": s["name"],
            "Pop Share (%)": round(cur_share, 1),
            "Ref Price (₹)": f"₹{s['reference_price']:,.0f}",
            "Price Sens": s["price_sensitivity"],
            "Quality Sens": s["quality_sensitivity"],
            "Loyalty": s["loyalty"],
            "Freq/Q": s["purchase_frequency"],
            "Ad Resp": s["ad_responsiveness"],
            "Switch Prob": s["switching_probability"],
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    st.plotly_chart(chart_segment_shares_bar(campaign, mode), use_container_width=True)

    st.markdown("### Segment Briefs")
    for sid in SEGMENT_IDS:
        s = SEGMENTS[sid]
        top_ch = max(s["channel_preference"].items(), key=lambda x: x[1])[0]
        top_m = max(s["media_affinity"].items(), key=lambda x: x[1])[0]
        st.markdown(
            f"""
            <div class="bw-panel">
                <strong>{s['name']}</strong> — {s['description']}<br/>
                <span class="bw-meta">Preferred Channel: {DISTRIBUTION_CHANNELS[top_ch]['name']} · Highest Media Affinity: {MARKETING_CHANNELS[top_m]['name']} · Discount Elasticity Index: {s['discount_response']:.2f}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_pricing_product_lab(campaign: CampaignState, draft: QuarterDecision, mode: str) -> None:
    pid = campaign.player_brand_id
    b = campaign.brands[pid]

    render_masthead(
        f"PRICING & PRODUCT LAB / Q{min(campaign.current_quarter, campaign.total_quarters):02d}",
        "Pricing Architecture & Product Portfolio",
        f"UNIT COGS EST: ₹{b.unit_cogs:,.0f}",
    )

    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown("### Pricing Controls")
        draft.list_price = st.slider(
            "List Price / MRP (₹)",
            float(campaign.financial_params["min_price_inr"]),
            float(campaign.financial_params["max_price_inr"]),
            float(draft.list_price),
            25.0,
        )
        draft.discount_pct = st.slider("Promotional Discount (%)", 0.0, 45.0, float(draft.discount_pct * 100.0), 1.0) / 100.0
        draft.bundle_offer = st.checkbox("Multi-Pair Bundle Offer (+3% effective discount, volume lift)", value=draft.bundle_offer)

        seg_opts = {"none": "None"} | {sid: SEGMENTS[sid]["name"] for sid in SEGMENT_IDS}
        draft.segment_offer_target = st.selectbox(
            "Targeted Segment Offer",
            list(seg_opts.keys()),
            index=list(seg_opts.keys()).index(draft.segment_offer_target) if draft.segment_offer_target in seg_opts else 0,
            format_func=lambda k: seg_opts[k],
        )
        if draft.segment_offer_target != "none":
            draft.segment_offer_discount_pct = st.slider("Segment Extra Discount (%)", 0.0, 15.0, float(draft.segment_offer_discount_pct * 100.0), 1.0) / 100.0
        else:
            draft.segment_offer_discount_pct = 0.0

        eff_p = draft.list_price * (1.0 - draft.discount_pct - (0.03 if draft.bundle_offer else 0.0))
        unit_gm = eff_p - b.unit_cogs
        gm_pct = (unit_gm / eff_p * 100.0) if eff_p > 0 else 0.0
        st.markdown(
            f"""
            <div class="bw-receipt">
                EFFECTIVE ASP: <strong>₹{eff_p:,.0f}</strong><br/>
                EST. UNIT GROSS MARGIN: <strong>₹{unit_gm:,.0f} ({gm_pct:.1f}%)</strong><br/>
                CONSECUTIVE HEAVY-DISCOUNT QUARTERS: <strong>{b.consecutive_discount_quarters}</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown("### Product Investment (₹ Cr)")
        draft.quality_invest_cr = st.slider(f"Product Quality (Cur: {b.quality:.1f})", 0.0, 10.0, float(draft.quality_invest_cr), 0.2)
        draft.design_invest_cr = st.slider(f"Design & Styling (Cur: {b.design:.1f})", 0.0, 8.0, float(draft.design_invest_cr), 0.2)
        draft.innovation_invest_cr = st.slider(f"Product Innovation (Cur: {b.innovation:.1f})", 0.0, 8.0, float(draft.innovation_invest_cr), 0.2)
        draft.comfort_durability_invest_cr = st.slider(f"Comfort & Durability (Cur: {b.comfort:.1f})", 0.0, 8.0, float(draft.comfort_durability_invest_cr), 0.2)
        draft.sustainability_invest_cr = st.slider(f"Sustainability (Cur: {b.sustainability:.1f})", 0.0, 6.0, float(draft.sustainability_invest_cr), 0.2)
        draft.defect_control_invest_cr = st.slider(f"Defect & Returns Control (Defect: {b.defect_rate*100:.2f}%)", 0.0, 5.0, float(draft.defect_control_invest_cr), 0.2)
        draft.new_launches = st.number_input("New Product Launches (₹1.6 Cr each)", 0, 5, int(draft.new_launches))
        draft.variant_delta = st.slider(f"Net SKU Variant Change (Active: {b.active_variants})", -2, 6, int(draft.variant_delta))

    render_analyst_note(
        "ECONOMIC TRADE-OFF",
        f"Total Product Investment this quarter: <strong>₹{draft.total_product_invest_cr():.2f} Cr</strong>. "
        "Sustained quality and defect control protect contribution by lowering returns, whereas heavy discounting boosts short-term volume at the risk of brand equity erosion.",
    )


def render_marketing_command_centre(campaign: CampaignState, draft: QuarterDecision, mode: str) -> None:
    render_masthead(
        f"MARKETING COMMAND CENTRE / Q{min(campaign.current_quarter, campaign.total_quarters):02d}",
        "9-Channel Media Allocation & Retention",
        f"TOTAL MEDIA: ₹{draft.total_marketing_cr():.1f} Cr",
    )

    render_analyst_note(
        "DIMINISHING RETURNS",
        "Each channel follows an exponential saturation curve. Over-spending in a single channel yields declining marginal reach; diversify across channels aligned to your target segments.",
    )

    c1, c2 = st.columns([1.15, 1.0], gap="large")
    with c1:
        st.markdown("### Media Budget Allocation (₹ Cr)")
        for cid in MARKETING_CHANNEL_IDS:
            meta = MARKETING_CHANNELS[cid]
            draft.marketing_spend[cid] = st.slider(
                f"{meta['name']} — {meta['role']}",
                0.0, 18.0, float(draft.marketing_spend.get(cid, 0.0)), 0.5,
                key=f"mkt_{cid}",
            )

    with c2:
        # Diminishing returns saturation bar chart
        names = [MARKETING_CHANNELS[cid]["name"] for cid in MARKETING_CHANNEL_IDS]
        spends = [float(draft.marketing_spend.get(cid, 0.0)) for cid in MARKETING_CHANNEL_IDS]
        sats = [MARKETING_CHANNELS[cid]["saturation_cr"] for cid in MARKETING_CHANNEL_IDS]
        sat_pcts = [round((1.0 - (2.7182818 ** (-sp / sa))) * 100.0, 1) for sp, sa in zip(spends, sats)]

        is_dark = mode == "dark"
        fig = go.Figure(
            go.Bar(
                y=names,
                x=sat_pcts,
                orientation="h",
                marker_color="#B89B65",
                text=[f"{v:.0f}% sat" for v in sat_pcts],
                textposition="outside",
            )
        )
        fig.update_layout(
            title=dict(text="Estimated Channel Saturation (%)", font=dict(family="DM Serif Display, Georgia, serif", size=16, color="#F4F0E8" if is_dark else "#242522")),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(34,39,43,0.45)" if is_dark else "rgba(250,248,243,0.75)",
            font=dict(family="IBM Plex Mono, monospace", size=10, color="#D8D4C9" if is_dark else "#242522"),
            xaxis=dict(range=[0, 110], title="Saturation %"),
            margin=dict(l=140, r=30, t=44, b=36),
            height=340,
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("### Customer Retention & Community (₹ Cr)")
        draft.loyalty_program_cr = st.slider("Loyalty Programme", 0.0, 5.0, float(draft.loyalty_program_cr), 0.1)
        draft.repeat_campaign_cr = st.slider("Repeat-Purchase Campaigns", 0.0, 5.0, float(draft.repeat_campaign_cr), 0.1)
        draft.customer_service_cr = st.slider("Customer Service & Support", 0.0, 5.0, float(draft.customer_service_cr), 0.1)
        draft.influencer_community_cr = st.slider("Influencer Community", 0.0, 4.0, float(draft.influencer_community_cr), 0.1)
        draft.referral_program_cr = st.slider("Referral Programme", 0.0, 4.0, float(draft.referral_program_cr), 0.1)


def render_distribution_control_room(campaign: CampaignState, draft: QuarterDecision, mode: str) -> None:
    pid = campaign.player_brand_id
    b = campaign.brands[pid]

    render_masthead(
        f"DISTRIBUTION CONTROL ROOM / Q{min(campaign.current_quarter, campaign.total_quarters):02d}",
        "Channel Coverage, Margins & Conflict",
        f"RETAILER SATISFACTION: {b.retailer_satisfaction:.1f}/100",
    )

    st.markdown("### Adjust Channel Coverage (Percentage Points Δ)")
    c1, c2 = st.columns([1.2, 1.0], gap="large")
    rows = []
    with c1:
        for cid in DISTRIBUTION_CHANNEL_IDS:
            meta = DISTRIBUTION_CHANNELS[cid]
            cur = b.distribution_coverage.get(cid, 30.0)
            delta = st.slider(
                f"{meta['name']} (Current: {cur:.1f}% | Comm: {meta['commission_rate']*100:.0f}%, Ret Mgn: {meta['retailer_margin']*100:.0f}%)",
                -5.0, 10.0, float(draft.distribution_invest_pts.get(cid, 0.0)), 0.5,
                key=f"dist_{cid}",
            )
            draft.distribution_invest_pts[cid] = delta
            rows.append({
                "Channel": meta["name"],
                "Current (%)": round(cur, 1),
                "Target (%)": round(max(5.0, min(98.0, cur + delta)), 1),
                "Comm %": f"{meta['commission_rate']*100:.0f}%",
                "Ret. Margin": f"{meta['retailer_margin']*100:.0f}%",
                "Fulfilment ₹/pr": f"₹{meta['fulfilment_cost_per_pair']:.0f}",
                "Return Mult": f"{meta['return_multiplier']:.2f}x",
            })

    with c2:
        st.markdown("### Channel Terms Comparison")
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        if campaign.history:
            last_ch = campaign.history[-1]["brands"][pid]["financials"]["channel_performance"]
            ch_df = pd.DataFrame([
                {
                    "Channel": DISTRIBUTION_CHANNELS[cid]["name"],
                    "Rev (₹ Cr)": round(last_ch[cid]["revenue_cr"], 2),
                    "Contrib (₹ Cr)": round(last_ch[cid]["contribution_cr"], 2),
                    "Margin (%)": round(last_ch[cid]["contribution_margin_pct"], 1),
                }
                for cid in DISTRIBUTION_CHANNEL_IDS
            ])
            st.markdown("### Latest Quarter Channel Profitability")
            st.dataframe(ch_df, use_container_width=True, hide_index=True)

    render_analyst_note(
        "CHANNEL CONFLICT NOTE",
        "Aggressive online discounting (>12%) combined with rapid D2C expansion erodes offline retailer satisfaction. Always pair distribution growth with adequate inventory replenishment.",
    )
