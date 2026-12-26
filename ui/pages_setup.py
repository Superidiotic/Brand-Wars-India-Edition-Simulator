"""Pages 1 & 2: Game Lobby and Editorial Brand Selection."""

from __future__ import annotations

import streamlit as st
from config.brands import BRANDS, BRAND_IDS
from config.sources import SOURCE_REGISTER
from core.market_engine import create_new_campaign, default_decision_for_brand
from core.persistence import list_campaigns, load_campaign, save_campaign, import_campaign_json
from ui.theme import render_masthead, render_data_badges, render_analyst_note, brand_editorial_plate_svg


def render_game_lobby(mode: str) -> None:
    render_masthead(
        "COMPETITIVE BRAND STRATEGY SIMULATOR · INDIA EDITION",
        "Brand Wars: India Edition",
        "12-QUARTER CAMPAIGN · EDUCATIONAL MODEL",
    )

    st.markdown(
        """
        <div style="font-size:1.08rem; line-height:1.6; max-width:860px; margin-bottom:18px;">
            <em>You don't manage a brand in isolation.</em><br/>
            Manage one of three Indian footwear archetypes—<strong>Campus Activewear</strong>,
            <strong>RedTape</strong>, or <strong>Asian Footwear</strong>—across twelve quarters
            of pricing pressure, product launches, media diminishing returns, channel conflict,
            working-capital constraints, and adaptive competitor retaliation.
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_data_badges(show_public=True, show_assumed=True, show_output=True)
    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1.35, 1.0], gap="large")

    with col_left:
        st.markdown("### Data Integrity Architecture")
        st.markdown(
            """
            <div class="bw-panel">
                <p style="margin-bottom:8px;"><strong>1. Public Data</strong> — Qualitative positioning themes and portfolio framing grounded in official websites and corporate disclosures. No confidential strategy or invented real-world financials.</p>
                <p style="margin-bottom:8px;"><strong>2. Model Assumptions</strong> — Clearly labelled hypothetical starting prices, COGS, brand equity scores, segment weights, ad curves, and channel commissions.</p>
                <p style="margin-bottom:0;"><strong>3. Simulation Outputs</strong> — Hypothetical market shares, revenues, contribution margins, cash flows, and competitor moves generated deterministically by the Python engine.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2 = st.columns(2)
        with c1:
            if st.button("Begin New Campaign → Brand Selection", type="primary", use_container_width=True):
                st.session_state["active_page"] = "2. Brand Selection"
                st.rerun()
        with c2:
            if st.button("Review Source & Assumption Register", use_container_width=True):
                st.session_state["active_page"] = "15. Model Documentation"
                st.rerun()

        st.markdown("### Scenario Brief")
        st.markdown(
            """
            <div class="bw-panel">
                <table style="width:100%; border-collapse:collapse; font-size:0.88rem;">
                    <tr style="border-bottom:1px solid #41474A;"><td style="padding:6px 0;">Category</td><td class="bw-mono" style="text-align:right;">Sports, Athleisure &amp; Casual Footwear</td></tr>
                    <tr style="border-bottom:1px solid #41474A;"><td style="padding:6px 0;">Campaign Horizon</td><td class="bw-mono" style="text-align:right;">12 Quarters (3 Years)</td></tr>
                    <tr style="border-bottom:1px solid #41474A;"><td style="padding:6px 0;">Customer Segments</td><td class="bw-mono" style="text-align:right;">5 Distinct Segments</td></tr>
                    <tr style="border-bottom:1px solid #41474A;"><td style="padding:6px 0;">Boardroom Reviews</td><td class="bw-mono" style="text-align:right;">Q04 · Q08 · Q12</td></tr>
                    <tr><td style="padding:6px 0;">Analytical Export</td><td class="bw-mono" style="text-align:right;">19-Sheet Formula-Driven Excel Workbook</td></tr>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_right:
        st.markdown("### Saved Campaigns")
        saved = list_campaigns()
        if not saved:
            st.markdown(
                '<div class="bw-panel" style="font-size:0.88rem;">No saved campaigns yet. Start a new simulation from Brand Selection.</div>',
                unsafe_allow_html=True,
            )
        else:
            for item in saved[:6]:
                bname = BRANDS.get(item["player_brand_id"], {}).get("name", item["player_brand_id"])
                status = "Completed" if item["completed"] else f"Q{item['current_quarter']:02d}"
                cols = st.columns([2.2, 1])
                with cols[0]:
                    st.markdown(
                        f"**{bname}** · `{item['campaign_id']}`  \n"
                        f"<span class='bw-meta'>{status} · {item['updated_at'][:16]}</span>",
                        unsafe_allow_html=True,
                    )
                with cols[1]:
                    if st.button("Load", key=f"load_{item['campaign_id']}", use_container_width=True):
                        loaded = load_campaign(item["campaign_id"])
                        if loaded:
                            st.session_state["campaign"] = loaded
                            st.session_state["draft_decision"] = default_decision_for_brand(
                                loaded.brands[loaded.player_brand_id], loaded.current_quarter
                            )
                            st.session_state["active_page"] = "3. Executive War Room"
                            st.rerun()

        st.markdown("### Import Campaign (JSON)")
        uploaded = st.file_uploader("Upload exported campaign JSON", type=["json"], label_visibility="collapsed")
        if uploaded is not None:
            try:
                loaded = import_campaign_json(uploaded.read().decode("utf-8"))
                st.session_state["campaign"] = loaded
                st.session_state["draft_decision"] = default_decision_for_brand(
                    loaded.brands[loaded.player_brand_id], loaded.current_quarter
                )
                save_campaign(loaded)
                st.success(f"Imported campaign `{loaded.campaign_id}` ({BRANDS[loaded.player_brand_id]['name']}).")
                st.session_state["active_page"] = "3. Executive War Room"
                st.rerun()
            except Exception as e:
                st.error(f"Could not import campaign JSON: {e}")

    st.markdown(
        f"<div class='bw-source-foot'>Educational simulation only. Not affiliated with or endorsed by Campus Activewear, RedTape, or Asian Footwears. "
        f"Source Register entries: {len(SOURCE_REGISTER)}.</div>",
        unsafe_allow_html=True,
    )


def render_brand_selection(mode: str) -> None:
    render_masthead(
        "CAMPAIGN SETUP / BRAND SELECTION",
        "Select Your Brand Archetype",
        "PUBLIC DATA VS. MODEL ASSUMPTIONS",
    )

    render_analyst_note(
        "EDITORIAL BRIEF",
        "Each brand below occupies a distinct competitive archetype derived from public disclosures. "
        "The two brands you do not select become adaptive AI-controlled competitors with independent pricing, marketing, and inventory logic.",
    )

    # Distinct editorial layout per brand (NOT 3 identical generic cards)
    for idx, bid in enumerate(BRAND_IDS):
        b = BRANDS[bid]
        a = b["assumptions"]
        pd_info = b["public_data"]
        cp = b["competitor_profile"]

        st.markdown(brand_editorial_plate_svg(bid), unsafe_allow_html=True)

        if idx % 2 == 0:
            c_story, c_data = st.columns([1.35, 1.0], gap="large")
        else:
            c_data, c_story = st.columns([1.0, 1.35], gap="large")

        with c_story:
            render_data_badges(show_public=True)
            st.markdown(f"#### {b['name']} — *{b['tagline']}*")
            st.markdown(f"**Public Positioning:** {pd_info['positioning']}")
            st.markdown(f"**Strategic Tension:** {pd_info['strategic_tension']}")
            st.markdown("**Observed Themes:** " + " · ".join(pd_info["strategic_themes"]))
            st.markdown(f"<span class='bw-meta'>When AI-controlled: {cp['archetype']} — {cp['pricing_philosophy']}</span>", unsafe_allow_html=True)

        with c_data:
            render_data_badges(show_assumed=True)
            st.markdown(
                f"""
                <div class="bw-panel">
                    <table style="width:100%; border-collapse:collapse; font-size:0.84rem;" class="bw-mono">
                        <tr style="border-bottom:1px solid #41474A;"><td>Start List MRP</td><td style="text-align:right;">₹{a['starting_list_price']:,.0f}</td></tr>
                        <tr style="border-bottom:1px solid #41474A;"><td>Start Unit COGS</td><td style="text-align:right;">₹{a['starting_unit_cogs']:,.0f}</td></tr>
                        <tr style="border-bottom:1px solid #41474A;"><td>Awareness / Equity</td><td style="text-align:right;">{a['starting_awareness']:.0f} / {a['starting_equity']:.0f}</td></tr>
                        <tr style="border-bottom:1px solid #41474A;"><td>Quality / Design</td><td style="text-align:right;">{a['starting_quality']:.0f} / {a['starting_design']:.0f}</td></tr>
                        <tr style="border-bottom:1px solid #41474A;"><td>Cash / Qtr Budget Cap</td><td style="text-align:right;">₹{a['starting_cash_cr']:.0f} Cr / ₹{a['quarterly_budget_cap_cr']:.0f} Cr</td></tr>
                        <tr><td>Opening Inventory</td><td style="text-align:right;">{a['starting_inventory_lakhs']:.1f} L pairs</td></tr>
                    </table>
                </div>
                """,
                unsafe_allow_html=True,
            )

        if st.button(f"Take Command of {b['name']}", key=f"select_{bid}", type="primary" if bid == "campus" else "secondary"):
            st.session_state["pending_brand_id"] = bid

        st.markdown("<hr/>", unsafe_allow_html=True)

    # Scenario configuration before launch
    selected_bid = st.session_state.get("pending_brand_id", "campus")
    st.markdown(f"### Scenario Assumptions for **{BRANDS[selected_bid]['name']}**")
    st.caption("Adjust initial model assumptions before launching Q01. All values are hypothetical simulation inputs.")

    sc1, sc2, sc3, sc4 = st.columns(4)
    with sc1:
        market_size = st.number_input("Active Market (L consumers/Q)", 80.0, 260.0, 145.0, 5.0)
    with sc2:
        agg = st.slider("Competitor Aggressiveness", 0.30, 1.15, 0.62, 0.05)
    with sc3:
        seed = st.number_input("Reproducibility Seed", 1, 99999, 2026, 1)
    with sc4:
        shocks = st.toggle("Enable Market Shocks", value=True)

    b_ov1, b_ov2, b_ov3 = st.columns(3)
    base_a = BRANDS[selected_bid]["assumptions"]
    with b_ov1:
        start_cash = st.number_input("Starting Cash (₹ Cr)", 80.0, 350.0, float(base_a["starting_cash_cr"]), 10.0)
    with b_ov2:
        start_eq = st.slider("Starting Brand Equity", 35.0, 90.0, float(base_a["starting_equity"]), 1.0)
    with b_ov3:
        start_qual = st.slider("Starting Product Quality", 35.0, 90.0, float(base_a["starting_quality"]), 1.0)

    if st.button(f"Launch 12-Quarter Campaign — {BRANDS[selected_bid]['name']}", type="primary", use_container_width=True):
        campaign = create_new_campaign(
            selected_bid,
            scenario_overrides={
                "base_market_consumers_lakhs": market_size,
                "competitor_aggressiveness": agg,
                "random_seed": int(seed),
                "enable_market_shocks": shocks,
            },
            brand_overrides={
                "starting_cash_cr": start_cash,
                "starting_equity": start_eq,
                "starting_quality": start_qual,
            },
        )
        save_campaign(campaign)
        st.session_state["campaign"] = campaign
        st.session_state["draft_decision"] = default_decision_for_brand(
            campaign.brands[selected_bid], campaign.current_quarter
        )
        st.session_state["active_page"] = "3. Executive War Room"
        st.rerun()
