"""
Professional analyst-style Plotly charts.
Consistent brand colour mapping, restrained gridlines, direct labels, and units.
"""

from __future__ import annotations

from typing import Dict, Any, List
import plotly.graph_objects as go
from config.brands import BRANDS, BRAND_IDS
from config.segments import SEGMENTS, SEGMENT_IDS
from core.models import CampaignState


def _base_layout(mode: str, title: str, yaxis_title: str = "") -> Dict[str, Any]:
    is_dark = mode == "dark"
    return dict(
        title=dict(text=title, font=dict(family="DM Serif Display, Georgia, serif", size=16, color="#F4F0E8" if is_dark else "#242522")),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(34,39,43,0.45)" if is_dark else "rgba(250,248,243,0.75)",
        font=dict(family="IBM Plex Mono, monospace", size=11, color="#D8D4C9" if is_dark else "#242522"),
        margin=dict(l=46, r=24, t=48, b=42),
        xaxis=dict(gridcolor="#31363A" if is_dark else "#DFDCD2", zeroline=False),
        yaxis=dict(title=yaxis_title, gridcolor="#31363A" if is_dark else "#DFDCD2", zerolinecolor="#8E9691"),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1, font=dict(size=10)),
        hovermode="x unified",
    )


def brand_chart_color(brand_id: str) -> str:
    return BRANDS[brand_id]["theme"]["chart_color"]


def chart_market_share_trend(campaign: CampaignState, mode: str) -> go.Figure:
    fig = go.Figure()
    if not campaign.history:
        fig.update_layout(**_base_layout(mode, "Unit Market Share Trend (%)", "% Share"))
        return fig
    quarters = [f"Q{r['quarter']:02d}" for r in campaign.history]
    for bid in BRAND_IDS:
        vals = [round(r["unit_market_shares"][bid] * 100.0, 1) for r in campaign.history]
        fig.add_trace(
            go.Scatter(
                x=quarters,
                y=vals,
                mode="lines+markers+text",
                name=BRANDS[bid]["short_name"],
                text=[f"{v:.1f}%" for v in vals],
                textposition="top center",
                textfont=dict(size=9),
                line=dict(color=brand_chart_color(bid), width=2.5),
                marker=dict(size=7),
            )
        )
    fig.update_layout(**_base_layout(mode, "Unit Market Share Trend (%)", "% Share"))
    return fig


def chart_revenue_vs_profit(campaign: CampaignState, mode: str) -> go.Figure:
    pid = campaign.player_brand_id
    fig = go.Figure()
    if not campaign.history:
        fig.update_layout(**_base_layout(mode, "Revenue, Contribution & Operating Profit (₹ Cr)", "₹ Cr"))
        return fig
    qs = [f"Q{r['quarter']:02d}" for r in campaign.history]
    rev = [round(r["brands"][pid]["financials"]["revenue_cr"], 1) for r in campaign.history]
    contrib = [round(r["brands"][pid]["financials"]["contribution_cr"], 1) for r in campaign.history]
    op = [round(r["brands"][pid]["financials"]["operating_profit_cr"], 1) for r in campaign.history]

    fig.add_trace(go.Bar(x=qs, y=rev, name="Net Revenue", marker_color="#B89B65", text=[f"{v:.0f}" for v in rev], textposition="outside"))
    fig.add_trace(go.Scatter(x=qs, y=contrib, mode="lines+markers", name="Contribution", line=dict(color="#4F9D69", width=2.5)))
    fig.add_trace(go.Scatter(x=qs, y=op, mode="lines+markers", name="Operating Profit", line=dict(color="#F07832", width=2.2, dash="dash")))
    fig.update_layout(**_base_layout(mode, f"{BRANDS[pid]['short_name']} — Revenue vs. Profitability (₹ Cr)", "₹ Cr"))
    return fig


def chart_perceptual_map(campaign: CampaignState, mode: str, x_axis: str = "affordability_vs_premium", y_axis: str = "functional_vs_fashion") -> go.Figure:
    is_dark = mode == "dark"
    fig = go.Figure()

    # Plot segment ideal points as restrained editorial diamonds
    seg_x, seg_y, seg_labels = [], [], []
    for sid in SEGMENT_IDS:
        seg = SEGMENTS[sid]
        seg_x.append(seg["ideal_positioning"][x_axis])
        seg_y.append(seg["ideal_positioning"][y_axis])
        seg_labels.append(seg["name"].split(" ")[0])

    fig.add_trace(
        go.Scatter(
            x=seg_x,
            y=seg_y,
            mode="markers+text",
            name="Segment Ideals",
            text=seg_labels,
            textposition="bottom center",
            textfont=dict(size=9, color="#8E9691"),
            marker=dict(symbol="diamond-open", size=12, color="#8E9691", line=dict(width=1.5)),
        )
    )

    # Plot 3 brands
    for bid in BRAND_IDS:
        b = campaign.brands[bid]
        is_player = bid == campaign.player_brand_id
        fig.add_trace(
            go.Scatter(
                x=[b.positioning[x_axis]],
                y=[b.positioning[y_axis]],
                mode="markers+text",
                name=f"{BRANDS[bid]['short_name']}" + (" (You)" if is_player else ""),
                text=[BRANDS[bid]["short_name"]],
                textposition="top center",
                textfont=dict(size=11, color="#F4F0E8" if is_dark else "#242522"),
                marker=dict(
                    size=22 if is_player else 16,
                    color=brand_chart_color(bid),
                    line=dict(color="#F4F0E8" if is_dark else "#171A1D", width=2 if is_player else 1),
                ),
            )
        )

    axis_labels = {
        "affordability_vs_premium": "Affordable (0) ← → Premium (100)",
        "functional_vs_fashion": "Functional (0) ← → Fashionable (100)",
        "mass_vs_aspirational": "Mass-Market (0) ← → Aspirational (100)",
        "performance_vs_lifestyle": "Performance (0) ← → Lifestyle (100)",
        "value_vs_innovation": "Value (0) ← → Innovation (100)",
    }
    layout = _base_layout(mode, "Perceptual Positioning Map", axis_labels.get(y_axis, y_axis))
    layout["xaxis"]["title"] = axis_labels.get(x_axis, x_axis)
    layout["xaxis"]["range"] = [0, 100]
    layout["yaxis"]["range"] = [0, 100]
    layout["hovermode"] = "closest"
    fig.update_layout(**layout)
    return fig


def chart_contribution_waterfall(fin: Dict[str, Any], mode: str, title: str = "Quarterly Profit Bridge (₹ Cr)") -> go.Figure:
    fig = go.Figure(
        go.Waterfall(
            orientation="v",
            measure=["relative", "relative", "relative", "relative", "relative", "relative", "total", "relative", "total"],
            x=["Net Rev", "COGS", "Comm/Mgn", "Fulfilment", "Marketing", "Holding", "Contribution", "OpEx", "Op Profit"],
            y=[
                fin["revenue_cr"],
                -fin["cogs_cr"],
                -fin["channel_comm_margin_cr"],
                -fin["fulfilment_cr"],
                -fin["marketing_cr"],
                -fin["holding_cost_cr"],
                0,
                -fin["total_opex_cr"],
                0,
            ],
            text=[
                f"{fin['revenue_cr']:.1f}",
                f"-{fin['cogs_cr']:.1f}",
                f"-{fin['channel_comm_margin_cr']:.1f}",
                f"-{fin['fulfilment_cr']:.1f}",
                f"-{fin['marketing_cr']:.1f}",
                f"-{fin['holding_cost_cr']:.1f}",
                f"{fin['contribution_cr']:.1f}",
                f"-{fin['total_opex_cr']:.1f}",
                f"{fin['operating_profit_cr']:.1f}",
            ],
            textposition="outside",
            increasing=dict(marker=dict(color="#4F9D69")),
            decreasing=dict(marker=dict(color="#9B4454")),
            totals=dict(marker=dict(color="#B89B65")),
            connector=dict(line=dict(color="#8E9691", width=1)),
        )
    )
    layout = _base_layout(mode, title, "₹ Cr")
    layout["showlegend"] = False
    fig.update_layout(**layout)
    return fig


def chart_segment_shares_bar(campaign: CampaignState, mode: str) -> go.Figure:
    fig = go.Figure()
    seg_names = [SEGMENTS[sid]["name"] for sid in SEGMENT_IDS]
    for bid in BRAND_IDS:
        vals = [round(campaign.brands[bid].last_segment_shares.get(sid, 0.333) * 100.0, 1) for sid in SEGMENT_IDS]
        fig.add_trace(
            go.Bar(
                name=BRANDS[bid]["short_name"],
                x=seg_names,
                y=vals,
                marker_color=brand_chart_color(bid),
                text=[f"{v:.1f}%" for v in vals],
                textposition="inside",
            )
        )
    layout = _base_layout(mode, "Segment Share Breakdown (%)", "% within Segment")
    layout["barmode"] = "stack"
    fig.update_layout(**layout)
    return fig
