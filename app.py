"""
BRAND WARS: INDIA EDITION — Main Streamlit Application
15-page competitive brand strategy simulator.
"""

from __future__ import annotations

import streamlit as st
from config.brands import BRANDS
from core.market_engine import default_decision_for_brand
from core.persistence import save_campaign
from ui.theme import inject_theme_css
from ui.pages_setup import render_game_lobby, render_brand_selection
from ui.pages_command import (
    render_war_room,
    render_brand_strategy_centre,
    render_competitive_intelligence,
)
from ui.pages_market import (
    render_consumer_insights,
    render_pricing_product_lab,
    render_marketing_command_centre,
    render_distribution_control_room,
)
from ui.pages_finance import render_finance_operations
from ui.pages_strategy import (
    render_decision_journal,
    render_what_if_lab,
    render_boardroom,
    render_final_strategy_audit,
    render_model_documentation,
)

PAGES = [
    "1. Game Lobby",
    "2. Brand Selection",
    "3. Executive War Room",
    "4. Brand Strategy Centre",
    "5. Competitive Intelligence",
    "6. Consumer Insights",
    "7. Pricing & Product Lab",
    "8. Marketing Command Centre",
    "9. Distribution Control Room",
    "10. Finance & Operations",
    "11. Decision Journal",
    "12. What-If Lab",
    "13. Boardroom",
    "14. Final Strategy Audit",
    "15. Model Documentation",
]


def main() -> None:
    st.set_page_config(
        page_title="BRAND WARS: INDIA EDITION",
        page_icon="♟",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "dark"
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "1. Game Lobby"

    campaign = st.session_state.get("campaign")
    active_brand_id = campaign.player_brand_id if campaign else None

    inject_theme_css(st.session_state["theme_mode"], active_brand_id)

    # Sidebar masthead & persistent clock
    with st.sidebar:
        st.markdown(
            "<div class='bw-meta' style='margin-bottom:2px;'>INDIA EDITION · v1.0</div>"
            "<div class='bw-serif' style='font-size:1.35rem; margin-bottom:8px;'>Brand Wars</div>",
            unsafe_allow_html=True,
        )

        # Theme switcher (Dark Executive War Room / Light Editorial Reports)
        theme_label = st.radio(
            "Workspace Mode",
            ["Dark War Room", "Light Editorial"],
            index=0 if st.session_state["theme_mode"] == "dark" else 1,
            horizontal=True,
        )
        new_mode = "dark" if theme_label == "Dark War Room" else "light"
        if new_mode != st.session_state["theme_mode"]:
            st.session_state["theme_mode"] = new_mode
            st.rerun()

        if campaign:
            st.markdown(
                f"""
                <div class="bw-brand-strip" style="padding:8px 10px; margin:8px 0 12px 0;">
                    <div class="bw-meta">ACTIVE BRAND</div>
                    <div style="font-weight:600; font-size:0.95rem;">{BRANDS[campaign.player_brand_id]['name']}</div>
                    <div class="bw-mono" style="font-size:0.74rem; margin-top:3px;">
                        Q{min(campaign.current_quarter, campaign.total_quarters):02d} / {campaign.total_quarters:02d} · ₹{campaign.brands[campaign.player_brand_id].cash_cr:.1f} Cr
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        selected = st.radio(
            "Navigation",
            PAGES,
            index=PAGES.index(st.session_state["active_page"]) if st.session_state["active_page"] in PAGES else 0,
            label_visibility="collapsed",
        )
        if selected != st.session_state["active_page"]:
            st.session_state["active_page"] = selected
            st.rerun()

        if campaign:
            st.markdown("---")
            if st.button("Save Progress", use_container_width=True):
                save_campaign(campaign)
                st.success("Saved to local SQLite.")
            if st.button("Restart / New Brand", use_container_width=True):
                st.session_state.pop("campaign", None)
                st.session_state.pop("draft_decision", None)
                st.session_state["active_page"] = "2. Brand Selection"
                st.rerun()

    mode = st.session_state["theme_mode"]
    page = st.session_state["active_page"]

    # Ensure draft decision exists whenever a campaign is active
    if campaign and "draft_decision" not in st.session_state:
        st.session_state["draft_decision"] = default_decision_for_brand(
            campaign.brands[campaign.player_brand_id], campaign.current_quarter
        )
    draft = st.session_state.get("draft_decision")

    # Pages that don't require an active campaign
    if page == "1. Game Lobby":
        render_game_lobby(mode)
        return
    if page == "2. Brand Selection":
        render_brand_selection(mode)
        return
    if page == "15. Model Documentation":
        render_model_documentation(mode)
        return

    if not campaign:
        st.warning("No active campaign loaded. Select a brand in **Brand Selection** or load a saved campaign in the **Game Lobby**.")
        if st.button("Go to Brand Selection", type="primary"):
            st.session_state["active_page"] = "2. Brand Selection"
            st.rerun()
        return

    # Dispatch pages 3–14
    if page == "3. Executive War Room":
        render_war_room(campaign, draft, mode)
    elif page == "4. Brand Strategy Centre":
        render_brand_strategy_centre(campaign, draft, mode)
    elif page == "5. Competitive Intelligence":
        render_competitive_intelligence(campaign, draft, mode)
    elif page == "6. Consumer Insights":
        render_consumer_insights(campaign, mode)
    elif page == "7. Pricing & Product Lab":
        render_pricing_product_lab(campaign, draft, mode)
    elif page == "8. Marketing Command Centre":
        render_marketing_command_centre(campaign, draft, mode)
    elif page == "9. Distribution Control Room":
        render_distribution_control_room(campaign, draft, mode)
    elif page == "10. Finance & Operations":
        render_finance_operations(campaign, draft, mode)
    elif page == "11. Decision Journal":
        render_decision_journal(campaign, mode)
    elif page == "12. What-If Lab":
        render_what_if_lab(campaign, mode)
    elif page == "13. Boardroom":
        render_boardroom(campaign, mode)
    elif page == "14. Final Strategy Audit":
        render_final_strategy_audit(campaign, mode)


if __name__ == "__main__":
    main()
