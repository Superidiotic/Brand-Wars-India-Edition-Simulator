"""Pages 11, 12, 13, 14 & 15: Decision Journal & Strategic DNA, What-If Lab, Boardroom, Final Audit, Model Docs."""

from __future__ import annotations

import copy
import pandas as pd
import streamlit as st
from config.brands import BRANDS
from config.sources import SOURCE_REGISTER
from config.channels import MARKETING_CHANNELS, MARKETING_CHANNEL_IDS
from core.models import CampaignState, QuarterDecision, DecisionJournalEntry
from core.market_engine import simulate_quarter, create_new_campaign
from core.dna_engine import analyze_strategic_dna
from core.boardroom_engine import generate_boardroom_questions, evaluate_boardroom_submission
from core.scoring_engine import compute_final_audit
from core.excel_engine import generate_campaign_workbook
from core.persistence import save_campaign, export_campaign_json
from ui.theme import render_masthead, render_kpi_strip, render_analyst_note, render_data_badges


def render_decision_journal(campaign: CampaignState, mode: str) -> None:
    render_masthead(
        "STRATEGIC DNA & DECISION JOURNAL",
        "Hypothesis Log & Execution Coherence",
        f"CURRENT QUARTER: Q{min(campaign.current_quarter, campaign.total_quarters):02d}",
    )

    dna = analyze_strategic_dna(campaign)
    render_kpi_strip([
        ("Strategic DNA Score", f"{dna['consistency_score']:.1f}/100", "Consistency tracker"),
        ("Flagged Tensions", str(len(dna["flags"])), "Evidence-backed"),
        ("Journal Entries", str(len(campaign.journal)), "Pre-quarter hypotheses"),
    ])
    render_analyst_note("DNA ASSESSMENT", dna["archetype_summary"])

    for flag in dna["flags"]:
        st.warning(f"**[{flag['severity']}] {flag['pattern']}** — {flag['evidence']} *Impact:* {flag['impact']}")

    if not campaign.completed:
        st.markdown(f"### Record Hypothesis Before Closing Q{campaign.current_quarter:02d}")
        with st.form("journal_form"):
            diag = st.text_area("1. Market Diagnosis", placeholder="What is driving demand, pricing, or channel friction this quarter?")
            obj = st.text_input("2. Main Strategic Objective", placeholder="e.g., Protect contribution margin while lifting Youth share")
            key_dec = st.text_input("3. Key Decision", placeholder="e.g., Trim discount from 14% to 8%, shift ₹3 Cr to Instagram & EBO")
            ec1, ec2, ec3 = st.columns(3)
            with ec1:
                exp_rev = st.number_input("Expected Net Rev (₹ Cr)", 50.0, 1200.0, 260.0, 10.0)
            with ec2:
                exp_share = st.number_input("Expected Unit Share (%)", 5.0, 85.0, 34.0, 0.5)
            with ec3:
                exp_contrib = st.number_input("Expected Contribution (₹ Cr)", -50.0, 500.0, 55.0, 5.0)
            assump = st.text_area("5. Key Assumptions", placeholder="Competitors hold prices steady; raw material cost stays flat...")
            risk = st.text_input("6. Main Risk", placeholder="e.g., Aggressive rival discounting pulls Value Seekers away")
            submitted = st.form_submit_button("Save Pre-Quarter Journal Entry", type="primary")
            if submitted:
                entry = DecisionJournalEntry(
                    quarter=campaign.current_quarter,
                    market_diagnosis=diag,
                    strategic_objective=obj,
                    key_decision=key_dec,
                    expected_revenue_cr=exp_rev,
                    expected_share_pct=exp_share,
                    expected_contribution_cr=exp_contrib,
                    assumptions=assump,
                    main_risk=risk,
                )
                # Replace existing entry for same quarter if present
                campaign.journal = [j for j in campaign.journal if j.quarter != campaign.current_quarter] + [entry]
                save_campaign(campaign)
                st.success(f"Journal entry recorded for Q{campaign.current_quarter:02d}.")
                st.rerun()

    if campaign.journal:
        st.markdown("### Expected vs. Actual Comparison")
        jrows = []
        for j in sorted(campaign.journal, key=lambda x: x.quarter):
            jrows.append({
                "Q": f"Q{j.quarter:02d}",
                "Objective": j.strategic_objective,
                "Exp Rev (₹Cr)": j.expected_revenue_cr,
                "Act Rev (₹Cr)": j.actual_revenue_cr if j.actual_revenue_cr is not None else "Pending",
                "Exp Share %": j.expected_share_pct,
                "Act Share %": j.actual_share_pct if j.actual_share_pct is not None else "Pending",
                "Exp Contrib": j.expected_contribution_cr,
                "Act Contrib": j.actual_contribution_cr if j.actual_contribution_cr is not None else "Pending",
                "Accuracy": f"{j.prediction_accuracy_score:.1f}%" if j.prediction_accuracy_score is not None else "Pending",
            })
        st.dataframe(pd.DataFrame(jrows), use_container_width=True, hide_index=True)


def render_what_if_lab(campaign: CampaignState, mode: str) -> None:
    render_masthead(
        "WHAT-IF LAB / COUNTERFACTUAL SCENARIOS",
        "Replay a Completed Quarter",
        "ORIGINAL CAMPAIGN REMAINS UNCHANGED",
    )
    render_data_badges(show_output=True)

    if not campaign.history:
        st.info("Complete at least one quarter to run counterfactual What-If experiments.")
        return

    pid = campaign.player_brand_id
    q_opts = [r["quarter"] for r in campaign.history]
    sel_q = st.selectbox("Select Completed Quarter to Re-run", q_opts, format_func=lambda q: f"Q{q:02d}")
    orig_rec = next(r for r in campaign.history if r["quarter"] == sel_q)
    orig_dec_dict = copy.deepcopy(orig_rec["brands"][pid]["decision"])

    # Reconstruct exact starting state prior to sel_q
    def _state_before_quarter(target_q: int) -> CampaignState:
        replay = create_new_campaign(pid, scenario_overrides=campaign.scenario_config)
        replay.scoring_weights = copy.deepcopy(campaign.scoring_weights)
        replay.financial_params = copy.deepcopy(campaign.financial_params)
        for rec in campaign.history:
            if rec["quarter"] >= target_q:
                break
            d = QuarterDecision.from_dict(rec["brands"][pid]["decision"])
            replay, _ = simulate_quarter(replay, d, override_event_id=rec["event"]["id"])
        return replay

    st.markdown("### Modify Alternative Decision")
    label = st.text_input("Scenario Label", value=f"Q{sel_q:02d} Quality vs Discount Shift")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        alt_disc = st.slider("Alt Discount (%)", 0.0, 45.0, float(orig_dec_dict["discount_pct"] * 100.0), 1.0) / 100.0
    with c2:
        alt_q_inv = st.slider("Alt Quality Inv (₹ Cr)", 0.0, 10.0, float(orig_dec_dict["quality_invest_cr"]), 0.5)
    with c3:
        alt_inf = st.slider("Alt Influencer Spend (₹ Cr)", 0.0, 18.0, float(orig_dec_dict["marketing_spend"].get("influencer", 3.0)), 0.5)
    with c4:
        alt_order = st.slider("Alt Prod Order (L)", 5.0, 75.0, float(orig_dec_dict["production_order_lakhs"]), 1.0)

    if st.button("Run Counterfactual Simulation", type="primary"):
        alt_dec = QuarterDecision.from_dict(orig_dec_dict)
        alt_dec.discount_pct = alt_disc
        alt_dec.quality_invest_cr = alt_q_inv
        alt_dec.marketing_spend["influencer"] = alt_inf
        alt_dec.production_order_lakhs = alt_order

        base_state = _state_before_quarter(sel_q)
        _, alt_rec = simulate_quarter(base_state, alt_dec, override_event_id=orig_rec["event"]["id"], mutate_campaign=False)

        of = orig_rec["brands"][pid]["financials"]
        af = alt_rec["brands"][pid]["financials"]
        ost = orig_rec["brands"][pid]["state_after"]
        ast = alt_rec["brands"][pid]["state_after"]

        comp_df = pd.DataFrame([
            {"Metric": "Unit Market Share (%)", "Original": round(orig_rec["unit_market_shares"][pid]*100, 1), "Alternative": round(alt_rec["unit_market_shares"][pid]*100, 1), "Delta": round((alt_rec["unit_market_shares"][pid]-orig_rec["unit_market_shares"][pid])*100, 1)},
            {"Metric": "Net Revenue (₹ Cr)", "Original": round(of["revenue_cr"], 2), "Alternative": round(af["revenue_cr"], 2), "Delta": round(af["revenue_cr"]-of["revenue_cr"], 2)},
            {"Metric": "Contribution (₹ Cr)", "Original": round(of["contribution_cr"], 2), "Alternative": round(af["contribution_cr"], 2), "Delta": round(af["contribution_cr"]-of["contribution_cr"], 2)},
            {"Metric": "Operating Profit (₹ Cr)", "Original": round(of["operating_profit_cr"], 2), "Alternative": round(af["operating_profit_cr"], 2), "Delta": round(af["operating_profit_cr"]-of["operating_profit_cr"], 2)},
            {"Metric": "Brand Equity", "Original": round(ost["equity"], 1), "Alternative": round(ast["equity"], 1), "Delta": round(ast["equity"]-ost["equity"], 1)},
            {"Metric": "LTV / CAC (x)", "Original": round(of["ltv_cac_ratio"], 2), "Alternative": round(af["ltv_cac_ratio"], 2), "Delta": round(af["ltv_cac_ratio"]-of["ltv_cac_ratio"], 2)},
        ])
        st.dataframe(comp_df, use_container_width=True, hide_index=True)

        campaign.what_if_snapshots.append({
            "quarter": sel_q,
            "label": label,
            "orig_rev": of["revenue_cr"],
            "alt_rev": af["revenue_cr"],
            "orig_contrib": of["contribution_cr"],
            "alt_contrib": af["contribution_cr"],
        })
        save_campaign(campaign)
        st.caption("Counterfactual estimates run from identical starting conditions and market event assumptions. Original campaign is unchanged.")


def render_boardroom(campaign: CampaignState, mode: str) -> None:
    render_masthead(
        "BOARDROOM REVIEW / PREPARE BOARD REVIEW",
        "Executive Challenge & Strategic Defence",
        "MILESTONES: Q04 · Q08 · Q12",
    )

    completed_qs = [r["quarter"] for r in campaign.history]
    if not completed_qs:
        st.info("Complete at least one quarter to convene a Board Review.")
        return

    milestone_opts = [m for m in (4, 8, 12) if m <= max(completed_qs)] or [max(completed_qs)]
    milestone_q = st.selectbox("Select Review Milestone", milestone_opts, format_func=lambda q: f"Q{q:02d} Board Review")
    questions = generate_boardroom_questions(campaign, milestone_q)

    with st.form(f"board_form_{milestone_q}"):
        answers = {}
        for q_item in questions:
            st.markdown(f"#### {q_item['title']}")
            st.markdown(q_item["question"])
            st.caption(f"Simulation Evidence: {q_item['evidence']}")
            answers[q_item["id"]] = st.radio("Select Strategic Stance", q_item["options"], key=f"br_{q_item['id']}")
        rationale = st.text_area(
            "Written Board Defence (cite actual simulation evidence & trade-offs)",
            height=130,
            placeholder="Explain why your pricing, product, channel, and inventory choices balance share growth against contribution margin...",
        )
        submit = st.form_submit_button("Submit Board Defence", type="primary")
        if submit:
            eval_res = evaluate_boardroom_submission(campaign, milestone_q, answers, rationale)
            campaign.boardroom_responses = [b for b in campaign.boardroom_responses if b["milestone_quarter"] != milestone_q] + [eval_res]
            save_campaign(campaign)
            st.success(f"Board Review Q{milestone_q:02d} evaluated — Score: {eval_res['overall_score']:.1f}/100")

    for resp in sorted(campaign.boardroom_responses, key=lambda x: x["milestone_quarter"], reverse=True):
        st.markdown(
            f"""
            <div class="bw-panel">
                <span class="bw-meta">BOARD EVALUATION · Q{resp['milestone_quarter']:02d}</span>
                <h3 style="margin:4px 0;">Score: {resp['overall_score']:.1f}/100 — {resp['verdict']}</h3>
                <div class="bw-mono" style="font-size:0.84rem; margin-bottom:8px;">
                    Financial Readiness: {resp['financial_readiness']} · Consistency: {resp['consistency_score']} · Reasoning Depth: {resp['reasoning_depth']}
                </div>
                <strong>Trade-off Notes:</strong> {" ".join(resp['trade_offs'])}
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_final_strategy_audit(campaign: CampaignState, mode: str) -> None:
    render_masthead(
        "FINAL STRATEGY AUDIT & EXCEL WORKBOOK",
        "Consultant-Style Campaign Report",
        f"PLAYER: {BRANDS[campaign.player_brand_id]['name'].upper()}",
    )

    audit = compute_final_audit(campaign)
    if not audit.get("ready"):
        st.info(audit["message"])
        return

    render_kpi_strip([
        ("Overall Audit Score", f"{audit['overall_score']:.1f}/100", f"Grade: {audit['grade']}"),
        ("Cum. Revenue", f"₹{audit['cumulative_revenue_cr']:.1f} Cr", f"{len(campaign.history)} quarters"),
        ("Cum. Contribution", f"₹{audit['cumulative_contribution_cr']:.1f} Cr", f"Op Profit: ₹{audit['cumulative_operating_profit_cr']:.1f} Cr"),
        ("Ending Unit Share", f"{audit['ending_share_pct']:.1f}%", f"Equity: {audit['ending_equity']:.1f}/100"),
        ("Ending Cash", f"₹{audit['ending_cash_cr']:.1f} Cr", "Working capital adjusted"),
    ])

    st.markdown("### Weighted Score Breakdown")
    st.dataframe(pd.DataFrame(audit["breakdown"]), use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        render_analyst_note(
            "STRONGEST QUARTER",
            f"<strong>Q{audit['best_quarter']:02d}</strong> delivered ₹{audit['best_quarter_op_profit_cr']:.2f} Cr operating profit.",
        )
    with c2:
        render_analyst_note(
            "TOUGHEST QUARTER",
            f"<strong>Q{audit['worst_quarter']:02d}</strong> recorded ₹{audit['worst_quarter_op_profit_cr']:.2f} Cr operating profit.",
        )

    st.markdown("### Recommended Next-Quarter Strategy")
    for rec_item in audit["recommendations"]:
        st.markdown(f"- {rec_item}")

    st.markdown("### Export Workbook & Campaign State")
    ec1, ec2 = st.columns(2)
    with ec1:
        wb_bytes = generate_campaign_workbook(campaign)
        st.download_button(
            "Download 19-Sheet Formula-Driven Excel (.xlsx)",
            data=wb_bytes,
            file_name=f"brand_wars_{campaign.player_brand_id}_{campaign.campaign_id}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            use_container_width=True,
        )
    with ec2:
        json_str = export_campaign_json(campaign)
        st.download_button(
            "Export Campaign Progress (.json)",
            data=json_str,
            file_name=f"brand_wars_save_{campaign.campaign_id}.json",
            mime="application/json",
            use_container_width=True,
        )


def render_model_documentation(mode: str) -> None:
    render_masthead(
        "SOURCE AND ASSUMPTION REGISTER / DOCUMENTATION",
        "Model Architecture, Equations & Limitations",
        "TRANSPARENT EDUCATIONAL SIMULATION",
    )
    render_data_badges(show_public=True, show_assumed=True, show_output=True)

    st.markdown("### Core Simulation Equations")
    st.markdown(
        """
        <div class="bw-panel bw-mono" style="font-size:0.84rem; line-height:1.7;">
            <strong>1. Softmax Choice Model:</strong> P(brand | segment) = exp(U(b,s) / T) / Σ exp(U(j,s) / T)<br/>
            <strong>2. Segment Utility U(b,s):</strong> PriceAttractiveness + ProductQuality + BrandAwareness&amp;Equity + DistributionAvailability + MarketingResonance + PositioningFit + Sustainability + Loyalty<br/>
            <strong>3. Marketing Diminishing Returns:</strong> Response(c) = 1 - exp(-EffectiveSpend / SaturationScale)<br/>
            <strong>4. Positioning Inertia:</strong> Pos(t) = Pos(t-1) + (Target - Pos(t-1)) × clamp(0.08 + 0.08×Invest, 0.08, 0.32)<br/>
            <strong>5. Contribution:</strong> NetRevenue - COGS - ChannelCommissions&amp;Margins - Fulfilment - Marketing - HoldingCost<br/>
            <strong>6. Operating Profit:</strong> Contribution - FixedOpex - ProductR&amp;D - CustomerRetention - DistMaintenance - IntelCost<br/>
            <strong>7. Cash Flow:</strong> NetProfit - DistributionCapEx - ΔWorkingCapital
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Source & Assumption Register")
    st.dataframe(pd.DataFrame(SOURCE_REGISTER), use_container_width=True, hide_index=True)

    st.markdown("### Model Limitations")
    st.markdown(
        """
        - **Educational Archetypes Only:** Campus Activewear, RedTape, and Asian Footwear compete in a simplified 3-brand overlapping category set rather than the full fragmented Indian footwear market.
        - **No Confidential Data:** All starting prices, COGS, market shares, budgets, elasticities, and channel commissions are hypothetical model assumptions.
        - **Rule-Based Competitors:** AI rivals follow explainable, deterministic strategic rules so every move can be audited and reproduced for a given random seed.
        - **Single-Currency Simplification:** All values are in nominal Indian Rupees (₹ / ₹ Crore / Lakh pairs) without macro exchange-rate modelling.
        """
    )
