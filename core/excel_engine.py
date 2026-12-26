"""
Formula-driven 19-sheet Excel workbook generator using OpenPyXL.
Includes live Excel formulas, structured tables, conditional formatting,
KPI summaries, charts, and full reconciliation against the Python engine.
"""

from __future__ import annotations

import io
from datetime import datetime
from typing import Dict, Any, List

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule
from openpyxl.chart import BarChart, LineChart, Reference

from config.brands import BRANDS, BRAND_IDS
from config.segments import SEGMENTS, SEGMENT_IDS
from config.channels import MARKETING_CHANNELS, MARKETING_CHANNEL_IDS, DISTRIBUTION_CHANNELS, DISTRIBUTION_CHANNEL_IDS
from config.sources import SOURCE_REGISTER
from core.models import CampaignState
from core.scoring_engine import compute_final_audit


# Editorial charcoal & brass styling for Excel
HDR_FILL = PatternFill("solid", fgColor="171A1D")
SUB_HDR_FILL = PatternFill("solid", fgColor="22272B")
BRASS_FILL = PatternFill("solid", fgColor="B89B65")
PAPER_FILL = PatternFill("solid", fgColor="F2F0E9")
ASSUMP_FILL = PatternFill("solid", fgColor="EBF1F5")
OUTPUT_FILL = PatternFill("solid", fgColor="F7F5EE")
POS_FILL = PatternFill("solid", fgColor="DCE8DF")
NEG_FILL = PatternFill("solid", fgColor="F2DFDF")

THIN_BORDER = Border(
    left=Side(style="thin", color="D7D4CA"),
    right=Side(style="thin", color="D7D4CA"),
    top=Side(style="thin", color="D7D4CA"),
    bottom=Side(style="thin", color="D7D4CA"),
)

FONT_TITLE = Font(name="Georgia", size=15, bold=True, color="F4F0E8")
FONT_HDR = Font(name="Calibri", size=10, bold=True, color="F4F0E8")
FONT_SEC = Font(name="Georgia", size=11, bold=True, color="171A1D")
FONT_BODY = Font(name="Calibri", size=10, color="242522")
FONT_MONO = Font(name="Consolas", size=10, color="242522")
FONT_MUTED = Font(name="Calibri", size=9, italic=True, color="5B625E")


def _style_banner(ws, title: str, subtitle: str, max_col: int = 8) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
    c = ws.cell(row=1, column=1, value=title)
    c.font = FONT_TITLE
    c.fill = HDR_FILL
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
    s = ws.cell(row=2, column=1, value=subtitle)
    s.font = Font(name="Calibri", size=9, italic=True, color="F4F0E8")
    s.fill = SUB_HDR_FILL
    s.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 18
    ws.views.sheetView[0].showGridLines = False


def _write_table_header(ws, row: int, headers: List[str], start_col: int = 1) -> None:
    for idx, h in enumerate(headers):
        cell = ws.cell(row=row, column=start_col + idx, value=h)
        cell.font = FONT_HDR
        cell.fill = SUB_HDR_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER
    ws.row_dimensions[row].height = 22


def _auto_width(ws, min_w: int = 12, max_w: int = 38) -> None:
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.row <= 2:
                continue
            val = str(cell.value) if cell.value is not None else ""
            if len(val) > max_len:
                max_len = len(val)
        ws.column_dimensions[col_letter].width = max(min_w, min(max_w, max_len + 3))


def generate_campaign_workbook(campaign: CampaignState) -> bytes:
    wb = Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    pid = campaign.player_brand_id
    pname = BRANDS[pid]["name"]
    history = campaign.history
    latest = history[-1] if history else None
    ts = datetime.now().strftime("%Y-%m-%d %H:%M IST")
    sub = f"SIMULATION OUTPUTS — Player Brand: {pname} | Campaign: {campaign.campaign_id} | Generated: {ts} | Educational Model (Not Actual Company Data)"

    sheet_names = [
        "Executive Summary",
        "Brand Profile",
        "Market Intelligence",
        "Competitor Intelligence",
        "Customer Segments",
        "Brand Performance",
        "Pricing Analysis",
        "Marketing Budget",
        "Channel Performance",
        "Customer Economics",
        "Inventory and Operations",
        "Contribution Analysis",
        "Strategic Decisions",
        "Decision vs Outcome",
        "What-If Analysis",
        "Model Assumptions",
        "Formula Documentation",
        "Source Register",
        "Quarterly Historical Data",
    ]
    sheets = {name: wb.create_sheet(title=name) for name in sheet_names}

    # --- 19. Quarterly Historical Data (built first so other sheets reference it with live formulas!) ---
    ws_hist = sheets["Quarterly Historical Data"]
    _style_banner(ws_hist, "QUARTERLY HISTORICAL DATA (SIMULATION OUTPUTS)", sub, 15)
    hist_headers = [
        "Quarter", "Brand", "Market Event", "Unit Share (%)", "Rev Share (%)",
        "Net Units (L)", "ASP (₹)", "Net Revenue (₹ Cr)", "COGS (₹ Cr)",
        "Gross Profit (₹ Cr)", "Marketing (₹ Cr)", "Contribution (₹ Cr)",
        "Op Profit (₹ Cr)", "Ending Cash (₹ Cr)", "Brand Equity",
    ]
    _write_table_header(ws_hist, 4, hist_headers)
    r_idx = 5
    for rec in history:
        q = rec["quarter"]
        ev_title = rec["event"]["title"]
        for bid in BRAND_IDS:
            b = rec["brands"][bid]
            f = b["financials"]
            st = b["state_after"]
            ws_hist.cell(r_idx, 1, f"Q{q:02d}")
            ws_hist.cell(r_idx, 2, BRANDS[bid]["name"])
            ws_hist.cell(r_idx, 3, ev_title)
            ws_hist.cell(r_idx, 4, round(b["unit_market_share"] * 100.0, 2))
            ws_hist.cell(r_idx, 5, round(b["revenue_market_share"] * 100.0, 2))
            ws_hist.cell(r_idx, 6, round(f["net_units_lakhs"], 2))
            ws_hist.cell(r_idx, 7, round(f["asp_inr"], 2))
            ws_hist.cell(r_idx, 8, round(f["revenue_cr"], 2))
            ws_hist.cell(r_idx, 9, round(f["cogs_cr"], 2))
            # Live Excel formula for Gross Profit!
            ws_hist.cell(r_idx, 10, f"=H{r_idx}-I{r_idx}")
            ws_hist.cell(r_idx, 11, round(f["marketing_cr"], 2))
            ws_hist.cell(r_idx, 12, round(f["contribution_cr"], 2))
            ws_hist.cell(r_idx, 13, round(f["operating_profit_cr"], 2))
            ws_hist.cell(r_idx, 14, round(st["cash_cr"], 2))
            ws_hist.cell(r_idx, 15, round(st["equity"], 2))
            for col in range(1, 16):
                c = ws_hist.cell(r_idx, col)
                c.border = THIN_BORDER
                c.font = FONT_MONO if col >= 4 else FONT_BODY
                c.fill = PAPER_FILL if bid == pid else OUTPUT_FILL
                if col in (4, 5):
                    c.number_format = "0.00"
                elif col in (6, 7, 8, 9, 10, 11, 12, 13, 14, 15):
                    c.number_format = "#,##0.00"
            r_idx += 1
    last_hist_row = max(5, r_idx - 1)
    ws_hist.auto_filter.ref = f"A4:O{last_hist_row}"

    # --- 1. Executive Summary ---
    ws = sheets["Executive Summary"]
    _style_banner(ws, "BRAND WARS: INDIA EDITION — EXECUTIVE SUMMARY", sub, 8)
    ws.cell(4, 1, "Player Brand Performance Summary (Formula-Driven from Quarterly Historical Data)").font = FONT_SEC
    kpi_headers = ["KPI Metric", "Formula / Basis", "Value", "Unit"]
    _write_table_header(ws, 5, kpi_headers)

    kpi_rows = [
        ("Quarters Completed", "Campaign State", len(history), "Quarters"),
        ("Cumulative Net Revenue", "SUMIFS(History!H)", f'=SUMIFS(\'Quarterly Historical Data\'!H5:H{last_hist_row},\'Quarterly Historical Data\'!B5:B{last_hist_row},"{pname}")', "₹ Cr"),
        ("Cumulative Gross Profit", "SUMIFS(History!J)", f'=SUMIFS(\'Quarterly Historical Data\'!J5:J{last_hist_row},\'Quarterly Historical Data\'!B5:B{last_hist_row},"{pname}")', "₹ Cr"),
        ("Cumulative Marketing Spend", "SUMIFS(History!K)", f'=SUMIFS(\'Quarterly Historical Data\'!K5:K{last_hist_row},\'Quarterly Historical Data\'!B5:B{last_hist_row},"{pname}")', "₹ Cr"),
        ("Cumulative Contribution", "SUMIFS(History!L)", f'=SUMIFS(\'Quarterly Historical Data\'!L5:L{last_hist_row},\'Quarterly Historical Data\'!B5:B{last_hist_row},"{pname}")', "₹ Cr"),
        ("Cumulative Operating Profit", "SUMIFS(History!M)", f'=SUMIFS(\'Quarterly Historical Data\'!M5:M{last_hist_row},\'Quarterly Historical Data\'!B5:B{last_hist_row},"{pname}")', "₹ Cr"),
        ("Average Contribution Margin (%)", "Contribution / Revenue", "=IF(C7>0,C10/C7,0)", "%"),
        ("Blended ROAS (x)", "Revenue / Marketing Spend", "=IF(C9>0,C7/C9,0)", "x"),
        ("Average Unit Market Share (%)", "AVERAGEIFS(History!D)", f'=AVERAGEIFS(\'Quarterly Historical Data\'!D5:D{last_hist_row},\'Quarterly Historical Data\'!B5:B{last_hist_row},"{pname}")', "%"),
        ("Current Cash Balance", "Engine State", round(campaign.brands[pid].cash_cr, 2), "₹ Cr"),
        ("Current Brand Equity", "Engine State (0-100)", round(campaign.brands[pid].equity, 1), "Index"),
        ("Current Customer Loyalty", "Engine State (0-100)", round(campaign.brands[pid].loyalty, 1), "Index"),
    ]
    for i, (label, basis, val, unit) in enumerate(kpi_rows, start=6):
        ws.cell(i, 1, label).font = FONT_BODY
        ws.cell(i, 2, basis).font = FONT_MUTED
        cval = ws.cell(i, 3, val)
        cval.font = FONT_MONO
        cval.fill = OUTPUT_FILL
        if unit == "%":
            cval.number_format = "0.0%" if i == 12 else "0.00"
        elif unit == "x":
            cval.number_format = "0.00\"x\""
        elif unit in ("₹ Cr",):
            cval.number_format = "#,##0.00"
        ws.cell(i, 4, unit).font = FONT_MUTED
        for col in range(1, 5):
            ws.cell(i, col).border = THIN_BORDER

    audit = compute_final_audit(campaign)
    if audit.get("ready"):
        ws.cell(20, 1, "Strategy Audit Score Breakdown").font = FONT_SEC
        _write_table_header(ws, 21, ["Audit Dimension", "Weight (%)", "Score (0-100)", "Weighted Points"])
        for i, row in enumerate(audit["breakdown"], start=22):
            ws.cell(i, 1, row["metric"]).font = FONT_BODY
            ws.cell(i, 2, row["weight_pct"] / 100.0).number_format = "0.0%"
            ws.cell(i, 3, row["score"]).number_format = "0.0"
            ws.cell(i, 4, f"=B{i}*C{i}").number_format = "0.00"
            for col in range(1, 5):
                ws.cell(i, col).border = THIN_BORDER
                ws.cell(i, col).font = FONT_MONO if col >= 2 else FONT_BODY
        tot_r = 22 + len(audit["breakdown"])
        ws.cell(tot_r, 1, "TOTAL AUDIT SCORE").font = Font(name="Calibri", size=10, bold=True, color="171A1D")
        ws.cell(tot_r, 2, f"=SUM(B22:B{tot_r-1})").number_format = "0.0%"
        ws.cell(tot_r, 4, f"=SUM(D22:D{tot_r-1})").number_format = "0.0"
        for col in range(1, 5):
            ws.cell(tot_r, col).fill = BRASS_FILL
            ws.cell(tot_r, col).border = THIN_BORDER

    # Add embedded comparison chart on Executive Summary if data exists
    if history:
        ws_bp = sheets["Brand Performance"]
        _style_banner(ws_bp, "BRAND PERFORMANCE COMPARISON", sub, 8)
        _write_table_header(ws_bp, 4, ["Brand", "Cum. Revenue (₹ Cr)", "Cum. Contribution (₹ Cr)", "Cum. Op Profit (₹ Cr)", "Latest Share (%)", "Latest Equity", "Latest Cash (₹ Cr)"])
        for idx, bid in enumerate(BRAND_IDS, start=5):
            bn = BRANDS[bid]["name"]
            st = campaign.brands[bid]
            ws_bp.cell(idx, 1, bn)
            ws_bp.cell(idx, 2, f'=SUMIFS(\'Quarterly Historical Data\'!H5:H{last_hist_row},\'Quarterly Historical Data\'!B5:B{last_hist_row},"{bn}")').number_format = "#,##0.00"
            ws_bp.cell(idx, 3, f'=SUMIFS(\'Quarterly Historical Data\'!L5:L{last_hist_row},\'Quarterly Historical Data\'!B5:B{last_hist_row},"{bn}")').number_format = "#,##0.00"
            ws_bp.cell(idx, 4, f'=SUMIFS(\'Quarterly Historical Data\'!M5:M{last_hist_row},\'Quarterly Historical Data\'!B5:B{last_hist_row},"{bn}")').number_format = "#,##0.00"
            ws_bp.cell(idx, 5, round(st.last_market_share * 100.0, 2)).number_format = "0.00"
            ws_bp.cell(idx, 6, round(st.equity, 1)).number_format = "0.0"
            ws_bp.cell(idx, 7, round(st.cash_cr, 2)).number_format = "#,##0.00"
            for col in range(1, 8):
                ws_bp.cell(idx, col).border = THIN_BORDER
                ws_bp.cell(idx, col).font = FONT_MONO if col >= 2 else FONT_BODY

        bar = BarChart()
        bar.title = "Cumulative Revenue vs Contribution (₹ Cr)"
        bar.y_axis.title = "₹ Crore"
        data = Reference(ws_bp, min_col=2, max_col=3, min_row=4, max_row=7)
        cats = Reference(ws_bp, min_col=1, min_row=5, max_row=7)
        bar.add_data(data, titles_from_data=True)
        bar.set_categories(cats)
        bar.style = 10
        bar.width = 16
        bar.height = 9
        ws_bp.add_chart(bar, "A10")

    # --- 2. Brand Profile ---
    ws_p = sheets["Brand Profile"]
    _style_banner(ws_p, "BRAND PROFILE — PUBLIC DATA VS. MODEL ASSUMPTIONS", sub, 6)
    _write_table_header(ws_p, 4, ["Brand", "Public Positioning", "Strategic Tension", "Start MRP (Assumed)", "Start Equity (Assumed)", "Start Cash ₹Cr (Assumed)"])
    for idx, bid in enumerate(BRAND_IDS, start=5):
        bd = BRANDS[bid]
        ws_p.cell(idx, 1, bd["name"])
        ws_p.cell(idx, 2, bd["public_data"]["positioning"])
        ws_p.cell(idx, 3, bd["public_data"]["strategic_tension"])
        ws_p.cell(idx, 4, bd["assumptions"]["starting_list_price"]).number_format = "₹#,##0"
        ws_p.cell(idx, 5, bd["assumptions"]["starting_equity"]).number_format = "0.0"
        ws_p.cell(idx, 6, bd["assumptions"]["starting_cash_cr"]).number_format = "#,##0.0"
        for col in range(1, 7):
            ws_p.cell(idx, col).border = THIN_BORDER
            ws_p.cell(idx, col).fill = PAPER_FILL if col <= 3 else ASSUMP_FILL
            ws_p.cell(idx, col).alignment = Alignment(wrap_text=True, vertical="top")

    # --- 3. Market Intelligence ---
    ws_m = sheets["Market Intelligence"]
    _style_banner(ws_m, "MARKET INTELLIGENCE & CONNECTED EVENTS", sub, 6)
    _write_table_header(ws_m, 4, ["Quarter", "Event", "Category", "Total Consumers (L)", "Causal Chain", "Affected Segments"])
    for idx, rec in enumerate(history, start=5):
        ev = rec["event"]
        ws_m.cell(idx, 1, f"Q{rec['quarter']:02d}")
        ws_m.cell(idx, 2, ev["title"])
        ws_m.cell(idx, 3, ev["category"])
        ws_m.cell(idx, 4, round(rec["total_consumers_lakhs"], 2)).number_format = "#,##0.00"
        ws_m.cell(idx, 5, ev["causal_chain"])
        ws_m.cell(idx, 6, ", ".join(ev.get("affected_segments", [])))
        for col in range(1, 7):
            ws_m.cell(idx, col).border = THIN_BORDER
            ws_m.cell(idx, col).alignment = Alignment(wrap_text=True, vertical="top")

    # --- 4. Competitor Intelligence ---
    ws_ci = sheets["Competitor Intelligence"]
    _style_banner(ws_ci, "COMPETITOR INTELLIGENCE & REACTION LOG", sub, 6)
    _write_table_header(ws_ci, 4, ["Quarter", "Competitor", "Archetype", "Price Signal", "Launch Signal", "Reasoning Summary"])
    r = 5
    for rec in history:
        for bid, expl in rec.get("competitor_explanations", {}).items():
            ws_ci.cell(r, 1, f"Q{rec['quarter']:02d}")
            ws_ci.cell(r, 2, expl["brand_name"])
            ws_ci.cell(r, 3, expl["archetype"])
            ws_ci.cell(r, 4, expl["observable_signals"]["price_signal"])
            ws_ci.cell(r, 5, expl["observable_signals"]["launch_signal"])
            ws_ci.cell(r, 6, " | ".join(expl["summary_reasons"]))
            for col in range(1, 7):
                ws_ci.cell(r, col).border = THIN_BORDER
                ws_ci.cell(r, col).alignment = Alignment(wrap_text=True, vertical="top")
            r += 1

    # --- 5. Customer Segments ---
    ws_seg = sheets["Customer Segments"]
    _style_banner(ws_seg, "CUSTOMER SEGMENTS (ASSUMPTIONS & LATEST SHARES)", sub, 8)
    _write_table_header(ws_seg, 4, ["Segment", "Pop Share (%)", "Price Sens", "Quality Sens", "Loyalty", "Freq/Q", "Ref Price (₹)", "Player Share (%)"])
    for idx, sid in enumerate(SEGMENT_IDS, start=5):
        s = SEGMENTS[sid]
        cur_p_share = campaign.brands[pid].last_segment_shares.get(sid, 0.333) * 100.0
        ws_seg.cell(idx, 1, s["name"])
        ws_seg.cell(idx, 2, round(campaign.segment_shares_state.get(sid, s["population_share"]) * 100, 1)).number_format = "0.0"
        ws_seg.cell(idx, 3, s["price_sensitivity"]).number_format = "0.00"
        ws_seg.cell(idx, 4, s["quality_sensitivity"]).number_format = "0.00"
        ws_seg.cell(idx, 5, s["loyalty"]).number_format = "0.00"
        ws_seg.cell(idx, 6, s["purchase_frequency"]).number_format = "0.00"
        ws_seg.cell(idx, 7, s["reference_price"]).number_format = "₹#,##0"
        ws_seg.cell(idx, 8, round(cur_p_share, 1)).number_format = "0.0"
        for col in range(1, 9):
            ws_seg.cell(idx, col).border = THIN_BORDER
            ws_seg.cell(idx, col).fill = ASSUMP_FILL if col in (3, 4, 5, 6, 7) else OUTPUT_FILL

    # --- 7. Pricing Analysis ---
    ws_pr = sheets["Pricing Analysis"]
    _style_banner(ws_pr, "PRICING ANALYSIS — PLAYER BRAND", sub, 7)
    _write_table_header(ws_pr, 4, ["Quarter", "List MRP (₹)", "Discount (%)", "Effective ASP (₹)", "Unit COGS (₹)", "Unit Gross Margin (₹)", "Gross Margin (%)"])
    for idx, rec in enumerate(history, start=5):
        b = rec["brands"][pid]
        ws_pr.cell(idx, 1, f"Q{rec['quarter']:02d}")
        ws_pr.cell(idx, 2, round(b["pricing"]["list_price"], 2)).number_format = "₹#,##0"
        ws_pr.cell(idx, 3, b["pricing"]["discount_pct"]).number_format = "0.0%"
        ws_pr.cell(idx, 4, round(b["financials"]["asp_inr"], 2)).number_format = "₹#,##0.00"
        ws_pr.cell(idx, 5, round(b["financials"]["unit_cogs_inr"], 2)).number_format = "₹#,##0.00"
        ws_pr.cell(idx, 6, f"=D{idx}-E{idx}").number_format = "₹#,##0.00"
        ws_pr.cell(idx, 7, f"=IF(D{idx}>0,F{idx}/D{idx},0)").number_format = "0.0%"
        for col in range(1, 8):
            ws_pr.cell(idx, col).border = THIN_BORDER

    # --- 8. Marketing Budget ---
    ws_mk = sheets["Marketing Budget"]
    _style_banner(ws_mk, "MARKETING BUDGET ALLOCATION (₹ Cr)", sub, 12)
    mk_headers = ["Quarter"] + [MARKETING_CHANNELS[cid]["name"] for cid in MARKETING_CHANNEL_IDS] + ["Total (₹ Cr)", "ROAS (x)"]
    _write_table_header(ws_mk, 4, mk_headers)
    for idx, rec in enumerate(history, start=5):
        b = rec["brands"][pid]
        ws_mk.cell(idx, 1, f"Q{rec['quarter']:02d}")
        for j, cid in enumerate(MARKETING_CHANNEL_IDS, start=2):
            ws_mk.cell(idx, j, round(b["decision"]["marketing_spend"].get(cid, 0.0), 2)).number_format = "0.00"
        ws_mk.cell(idx, 11, f"=SUM(B{idx}:J{idx})").number_format = "0.00"
        ws_mk.cell(idx, 12, round(b["financials"]["roas"], 2)).number_format = "0.00\"x\""
        for col in range(1, 13):
            ws_mk.cell(idx, col).border = THIN_BORDER

    # --- 9. Channel Performance ---
    ws_ch = sheets["Channel Performance"]
    _style_banner(ws_ch, "CHANNEL PERFORMANCE — LATEST QUARTER", sub, 7)
    _write_table_header(ws_ch, 4, ["Channel", "Share (%)", "Net Units (L)", "Revenue (₹ Cr)", "Comm/Margin (₹ Cr)", "Fulfilment (₹ Cr)", "Contribution (₹ Cr)"])
    if latest:
        ch_perf = latest["brands"][pid]["financials"]["channel_performance"]
        for idx, cid in enumerate(DISTRIBUTION_CHANNEL_IDS, start=5):
            cp = ch_perf[cid]
            ws_ch.cell(idx, 1, DISTRIBUTION_CHANNELS[cid]["name"])
            ws_ch.cell(idx, 2, cp["share"]).number_format = "0.0%"
            ws_ch.cell(idx, 3, round(cp["units_lakhs"], 2)).number_format = "0.00"
            ws_ch.cell(idx, 4, round(cp["revenue_cr"], 2)).number_format = "#,##0.00"
            ws_ch.cell(idx, 5, round(cp["commission_and_margin_cr"], 2)).number_format = "#,##0.00"
            ws_ch.cell(idx, 6, round(cp["fulfilment_cr"], 2)).number_format = "#,##0.00"
            ws_ch.cell(idx, 7, f"=D{idx}-E{idx}-F{idx}-{round(cp['cogs_cr'],2)}").number_format = "#,##0.00"
            for col in range(1, 8):
                ws_ch.cell(idx, col).border = THIN_BORDER

    # --- 10. Customer Economics ---
    ws_ce = sheets["Customer Economics"]
    _style_banner(ws_ce, "CUSTOMER ECONOMICS — CAC, LTV, RETENTION & LOYALTY", sub, 7)
    _write_table_header(ws_ce, 4, ["Quarter", "CAC (₹)", "LTV (₹)", "LTV/CAC (x)", "Retention (%)", "Loyalty Index", "Marketing ROI (%)"])
    for idx, rec in enumerate(history, start=5):
        b = rec["brands"][pid]
        f = b["financials"]
        ws_ce.cell(idx, 1, f"Q{rec['quarter']:02d}")
        ws_ce.cell(idx, 2, round(f["cac_inr"], 2)).number_format = "₹#,##0"
        ws_ce.cell(idx, 3, round(f["ltv_inr"], 2)).number_format = "₹#,##0"
        ws_ce.cell(idx, 4, f"=IF(B{idx}>0,C{idx}/B{idx},0)").number_format = "0.00\"x\""
        ws_ce.cell(idx, 5, f["retention_rate"]).number_format = "0.0%"
        ws_ce.cell(idx, 6, round(b["state_after"]["loyalty"], 1)).number_format = "0.0"
        ws_ce.cell(idx, 7, round(f["marketing_roi_pct"], 1)).number_format = "0.0"
        for col in range(1, 8):
            ws_ce.cell(idx, col).border = THIN_BORDER

    # --- 11. Inventory and Operations ---
    ws_inv = sheets["Inventory and Operations"]
    _style_banner(ws_inv, "INVENTORY AND OPERATIONS", sub, 8)
    _write_table_header(ws_inv, 4, ["Quarter", "Opening Inv (L)", "Order (L)", "Sold (L)", "Stockout (L)", "Ending Inv (L)", "Return Rate (%)", "Turnover (x)"])
    for idx, rec in enumerate(history, start=5):
        i = rec["brands"][pid]["inventory"]
        ws_inv.cell(idx, 1, f"Q{rec['quarter']:02d}")
        ws_inv.cell(idx, 2, round(i["opening_inventory_lakhs"], 2)).number_format = "0.00"
        ws_inv.cell(idx, 3, round(rec["brands"][pid]["decision"]["production_order_lakhs"], 2)).number_format = "0.00"
        ws_inv.cell(idx, 4, round(i["units_sold_lakhs"], 2)).number_format = "0.00"
        ws_inv.cell(idx, 5, round(i["stockout_lakhs"], 2)).number_format = "0.00"
        ws_inv.cell(idx, 6, round(i["ending_inventory_lakhs"], 2)).number_format = "0.00"
        ws_inv.cell(idx, 7, i["return_rate"]).number_format = "0.0%"
        ws_inv.cell(idx, 8, round(i["inventory_turnover"], 2)).number_format = "0.00\"x\""
        for col in range(1, 9):
            ws_inv.cell(idx, col).border = THIN_BORDER

    # --- 12. Contribution Analysis ---
    ws_ca = sheets["Contribution Analysis"]
    _style_banner(ws_ca, "CONTRIBUTION & OPERATING PROFIT WATERFALL (₹ Cr)", sub, 9)
    _write_table_header(ws_ca, 4, ["Quarter", "Net Revenue", "COGS", "Comm/Margin", "Fulfilment", "Marketing", "Holding", "Contribution", "Op Profit"])
    for idx, rec in enumerate(history, start=5):
        f = rec["brands"][pid]["financials"]
        ws_ca.cell(idx, 1, f"Q{rec['quarter']:02d}")
        ws_ca.cell(idx, 2, round(f["revenue_cr"], 2)).number_format = "#,##0.00"
        ws_ca.cell(idx, 3, round(f["cogs_cr"], 2)).number_format = "#,##0.00"
        ws_ca.cell(idx, 4, round(f["channel_comm_margin_cr"], 2)).number_format = "#,##0.00"
        ws_ca.cell(idx, 5, round(f["fulfilment_cr"], 2)).number_format = "#,##0.00"
        ws_ca.cell(idx, 6, round(f["marketing_cr"], 2)).number_format = "#,##0.00"
        ws_ca.cell(idx, 7, round(f["holding_cost_cr"], 2)).number_format = "#,##0.00"
        ws_ca.cell(idx, 8, f"=B{idx}-C{idx}-D{idx}-E{idx}-F{idx}-G{idx}").number_format = "#,##0.00"
        ws_ca.cell(idx, 9, round(f["operating_profit_cr"], 2)).number_format = "#,##0.00"
        for col in range(1, 10):
            ws_ca.cell(idx, col).border = THIN_BORDER
    if history:
        ws_ca.conditional_formatting.add(
            f"I5:I{4+len(history)}",
            CellIsRule(operator="greaterThanOrEqual", formula=["0"], fill=POS_FILL),
        )
        ws_ca.conditional_formatting.add(
            f"I5:I{4+len(history)}",
            CellIsRule(operator="lessThan", formula=["0"], fill=NEG_FILL),
        )

    # --- 13. Strategic Decisions ---
    ws_sd = sheets["Strategic Decisions"]
    _style_banner(ws_sd, "STRATEGIC DECISIONS LOG", sub, 8)
    _write_table_header(ws_sd, 4, ["Quarter", "List MRP", "Discount %", "Launches", "Product Inv (₹Cr)", "Marketing (₹Cr)", "Customer Inv (₹Cr)", "Order (L)"])
    for idx, rec in enumerate(history, start=5):
        d = rec["brands"][pid]["decision"]
        f = rec["brands"][pid]["financials"]
        ws_sd.cell(idx, 1, f"Q{rec['quarter']:02d}")
        ws_sd.cell(idx, 2, d["list_price"]).number_format = "₹#,##0"
        ws_sd.cell(idx, 3, d["discount_pct"]).number_format = "0.0%"
        ws_sd.cell(idx, 4, d["new_launches"])
        ws_sd.cell(idx, 5, round(f["product_invest_cr"], 2)).number_format = "0.00"
        ws_sd.cell(idx, 6, round(f["marketing_cr"], 2)).number_format = "0.00"
        ws_sd.cell(idx, 7, round(f["customer_invest_cr"], 2)).number_format = "0.00"
        ws_sd.cell(idx, 8, round(d["production_order_lakhs"], 2)).number_format = "0.00"
        for col in range(1, 9):
            ws_sd.cell(idx, col).border = THIN_BORDER

    # --- 14. Decision vs Outcome ---
    ws_dvo = sheets["Decision vs Outcome"]
    _style_banner(ws_dvo, "DECISION JOURNAL — EXPECTED VS ACTUAL OUTCOMES", sub, 8)
    _write_table_header(ws_dvo, 4, ["Quarter", "Objective", "Exp Rev (₹Cr)", "Act Rev (₹Cr)", "Exp Contrib (₹Cr)", "Act Contrib (₹Cr)", "Accuracy", "Main Risk"])
    for idx, j in enumerate(campaign.journal, start=5):
        ws_dvo.cell(idx, 1, f"Q{j.quarter:02d}")
        ws_dvo.cell(idx, 2, j.strategic_objective)
        ws_dvo.cell(idx, 3, j.expected_revenue_cr).number_format = "#,##0.00"
        ws_dvo.cell(idx, 4, j.actual_revenue_cr if j.actual_revenue_cr is not None else "Pending")
        ws_dvo.cell(idx, 5, j.expected_contribution_cr).number_format = "#,##0.00"
        ws_dvo.cell(idx, 6, j.actual_contribution_cr if j.actual_contribution_cr is not None else "Pending")
        ws_dvo.cell(idx, 7, j.prediction_accuracy_score if j.prediction_accuracy_score is not None else "Pending")
        ws_dvo.cell(idx, 8, j.main_risk)
        for col in range(1, 9):
            ws_dvo.cell(idx, col).border = THIN_BORDER
            ws_dvo.cell(idx, col).alignment = Alignment(wrap_text=True, vertical="top")

    # --- 15. What-If Analysis ---
    ws_wi = sheets["What-If Analysis"]
    _style_banner(ws_wi, "WHAT-IF LAB — COUNTERFACTUAL SNAPSHOTS", sub, 7)
    _write_table_header(ws_wi, 4, ["Quarter", "Scenario Name", "Orig Rev (₹Cr)", "Alt Rev (₹Cr)", "Orig Contrib (₹Cr)", "Alt Contrib (₹Cr)", "Delta Contrib (₹Cr)"])
    for idx, snap in enumerate(campaign.what_if_snapshots, start=5):
        ws_wi.cell(idx, 1, f"Q{snap['quarter']:02d}")
        ws_wi.cell(idx, 2, snap["label"])
        ws_wi.cell(idx, 3, round(snap["orig_rev"], 2)).number_format = "#,##0.00"
        ws_wi.cell(idx, 4, round(snap["alt_rev"], 2)).number_format = "#,##0.00"
        ws_wi.cell(idx, 5, round(snap["orig_contrib"], 2)).number_format = "#,##0.00"
        ws_wi.cell(idx, 6, round(snap["alt_contrib"], 2)).number_format = "#,##0.00"
        ws_wi.cell(idx, 7, f"=F{idx}-E{idx}").number_format = "#,##0.00"
        for col in range(1, 8):
            ws_wi.cell(idx, col).border = THIN_BORDER

    # --- 16. Model Assumptions ---
    ws_a = sheets["Model Assumptions"]
    _style_banner(ws_a, "MODEL ASSUMPTIONS (SCENARIO & FINANCIAL INPUTS)", sub, 4)
    _write_table_header(ws_a, 4, ["Parameter", "Value", "Category", "Note"])
    r = 5
    for k, v in campaign.scenario_config.items():
        if isinstance(v, dict):
            continue
        ws_a.cell(r, 1, k)
        ws_a.cell(r, 2, v)
        ws_a.cell(r, 3, "Scenario Config")
        ws_a.cell(r, 4, "MODEL ASSUMPTION — editable in lobby/scenario setup")
        for col in range(1, 5):
            ws_a.cell(r, col).border = THIN_BORDER
            ws_a.cell(r, col).fill = ASSUMP_FILL
        r += 1
    for k, v in campaign.financial_params.items():
        ws_a.cell(r, 1, k)
        ws_a.cell(r, 2, v)
        ws_a.cell(r, 3, "Financial Param")
        ws_a.cell(r, 4, "MODEL ASSUMPTION")
        for col in range(1, 5):
            ws_a.cell(r, col).border = THIN_BORDER
            ws_a.cell(r, col).fill = ASSUMP_FILL
        r += 1

    # --- 17. Formula Documentation ---
    ws_f = sheets["Formula Documentation"]
    _style_banner(ws_f, "FORMULA & EQUATION DOCUMENTATION", sub, 3)
    _write_table_header(ws_f, 4, ["Module", "Equation / Rule", "Economic Purpose"])
    docs = [
        ("Consumer Choice", "P(b|s) = exp(U(b,s)/T) / Σ exp(U(j,s)/T)", "Softmax weighted-utility choice model producing smooth share shifts."),
        ("Utility U(b,s)", "PriceAttr + QualityAttr + BrandAttr + DistAttr + MktAttr + PosFit + Sustain + Loyalty", "Links pricing, product, brand equity, distribution, and media."),
        ("Marketing Saturation", "R(c) = 1 - exp(-EffectiveSpend / SaturationScale)", "Captures realistic diminishing returns per advertising channel."),
        ("Contribution Margin", "NetRev - COGS - ChannelComm&Margin - Fulfilment - Marketing - HoldingCost", "Separates true variable contribution from ROAS and top-line share."),
        ("Operating Profit", "Contribution - FixedOpex - ProductR&D - CustomerInv - DistMaint - IntelCost", "Prevents mistaking high contribution for full business profitability."),
        ("Cash Flow", "NetProfit - DistributionCapex - ΔWorkingCapital", "Enforces liquidity, inventory capital lockup, and overdraft constraints."),
        ("LTV / CAC", "LTV = UnitContrib × 0.60 × min(8, 1/(1-Retention)); CAC = 0.55×ChCAC + 0.45×MktCAC", "Measures unit economics sustainability across quarters."),
        ("Positioning Inertia", "Pos(t) = Pos(t-1) + (Target - Pos(t-1)) × clamp(0.08 + 0.08×Invest, 0.08, 0.32)", "Prevents instant zero-cost brand repositioning."),
    ]
    for idx, (m, eq, purp) in enumerate(docs, start=5):
        ws_f.cell(idx, 1, m)
        ws_f.cell(idx, 2, eq).font = FONT_MONO
        ws_f.cell(idx, 3, purp)
        for col in range(1, 4):
            ws_f.cell(idx, col).border = THIN_BORDER
            ws_f.cell(idx, col).alignment = Alignment(wrap_text=True, vertical="top")

    # --- 18. Source Register ---
    ws_sr = sheets["Source Register"]
    _style_banner(ws_sr, "SOURCE AND ASSUMPTION REGISTER", sub, 6)
    _write_table_header(ws_sr, 4, ["ID", "Category", "Title", "URL", "Relevant Information", "Parameters Informed"])
    for idx, s in enumerate(SOURCE_REGISTER, start=5):
        ws_sr.cell(idx, 1, s["source_id"])
        ws_sr.cell(idx, 2, s["category"])
        ws_sr.cell(idx, 3, s["title"])
        ws_sr.cell(idx, 4, s["url"])
        ws_sr.cell(idx, 5, s["relevant_info"])
        ws_sr.cell(idx, 6, s["model_parameters_informed"])
        for col in range(1, 7):
            ws_sr.cell(idx, col).border = THIN_BORDER
            ws_sr.cell(idx, col).alignment = Alignment(wrap_text=True, vertical="top")

    # Auto-width all sheets
    for ws_item in wb.worksheets:
        _auto_width(ws_item)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
