"""
Editorial Design System for BRAND WARS: INDIA EDITION.
Master palette: Dark charcoal (#171A1D / #22272B), warm paper (#F2F0E9),
brass accent (#B89B65), restrained brand-specific themes.
Typography: DM Serif Display (headlines), Inter (body), IBM Plex Mono (KPIs/tables).
"""

from __future__ import annotations

import streamlit as st
from config.brands import BRANDS


def inject_theme_css(mode: str = "dark", active_brand_id: str | None = None) -> None:
    is_dark = mode == "dark"

    bg = "#171A1D" if is_dark else "#F2F0E9"
    surface = "#22272B" if is_dark else "#FAF8F3"
    text = "#F4F0E8" if is_dark else "#242522"
    muted = "#8E9691" if is_dark else "#5E635F"
    border = "#41474A" if is_dark else "#D7D4CA"
    brass = "#B89B65"

    brand_accent = brass
    brand_banner = "#1F2428" if is_dark else "#E7E3D8"
    if active_brand_id and active_brand_id in BRANDS:
        bt = BRANDS[active_brand_id]["theme"]
        brand_accent = bt["accent"] if is_dark else bt["primary"]
        brand_banner = bt["primary"] if is_dark else bt["paper"]

    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
        color: {text};
    }}

    .stApp {{
        background-color: {bg};
        color: {text};
    }}

    section[data-testid="stSidebar"] {{
        background-color: {"#131619" if is_dark else "#EAE6DC"};
        border-right: 1px solid {border};
    }}

    h1, h2, h3, .bw-serif {{
        font-family: 'DM Serif Display', Georgia, serif !important;
        font-weight: 400 !important;
        letter-spacing: -0.01em;
        color: {text} !important;
    }}

    .bw-mono {{
        font-family: 'IBM Plex Mono', monospace !important;
        font-variant-numeric: tabular-nums !important;
    }}

    .bw-masthead {{
        border-top: 2px solid {brass};
        border-bottom: 1px solid {border};
        padding: 14px 0 12px 0;
        margin-bottom: 20px;
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        flex-wrap: wrap;
        gap: 8px;
    }}

    .bw-meta {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.70rem;
        letter-spacing: 0.11em;
        text-transform: uppercase;
        color: {muted};
    }}

    .bw-badge-public {{
        display: inline-block;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.66rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 2px 7px;
        border: 1px solid {brass};
        color: {brass};
        border-radius: 2px;
        margin-right: 6px;
    }}

    .bw-badge-assumed {{
        display: inline-block;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.66rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 2px 7px;
        border: 1px solid {muted};
        color: {muted};
        border-radius: 2px;
        margin-right: 6px;
    }}

    .bw-badge-output {{
        display: inline-block;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.66rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 2px 7px;
        border: 1px solid {brand_accent};
        color: {brand_accent};
        border-radius: 2px;
        margin-right: 6px;
    }}

    .bw-panel {{
        background-color: {surface};
        border: 1px solid {border};
        border-radius: 2px;
        padding: 18px 20px;
        margin-bottom: 14px;
    }}

    .bw-brand-strip {{
        background-color: {brand_banner};
        border-left: 3px solid {brand_accent};
        border-top: 1px solid {border};
        border-right: 1px solid {border};
        border-bottom: 1px solid {border};
        padding: 12px 18px;
        margin-bottom: 18px;
    }}

    .bw-kpi-row {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
        gap: 10px;
        margin-bottom: 18px;
    }}

    .bw-kpi {{
        background-color: {surface};
        border: 1px solid {border};
        border-top: 2px solid {brass};
        padding: 12px 14px;
        border-radius: 2px;
    }}

    .bw-kpi-label {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.68rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: {muted};
        margin-bottom: 4px;
    }}

    .bw-kpi-value {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 1.38rem;
        font-weight: 600;
        font-variant-numeric: tabular-nums;
        color: {text};
        line-height: 1.15;
    }}

    .bw-kpi-sub {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.72rem;
        color: {muted};
        margin-top: 4px;
    }}

    .bw-analyst-note {{
        border-left: 2px solid {brass};
        padding: 10px 16px;
        background-color: {surface};
        margin: 12px 0;
        font-size: 0.90rem;
        line-height: 1.5;
    }}

    .bw-receipt {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.78rem;
        background-color: {surface};
        border: 1px dashed {brass};
        padding: 12px 16px;
        margin: 10px 0;
    }}

    div.stMetric {{
        background-color: {surface};
        border: 1px solid {border};
        border-radius: 2px;
        padding: 10px 12px;
    }}

    div.stButton > button {{
        border-radius: 2px !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
        border: 1px solid {brass} !important;
        background-color: {"#22272B" if is_dark else "#FAF8F3"} !important;
        color: {text} !important;
        transition: border-color 0.15s ease;
    }}

    div.stButton > button:hover {{
        border-color: {brand_accent} !important;
    }}

    div.stButton > button[kind="primary"] {{
        background-color: {brass} !important;
        color: #171A1D !important;
        border: 1px solid {brass} !important;
        font-weight: 600 !important;
    }}

    .bw-source-foot {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.68rem;
        color: {muted};
        border-top: 1px solid {border};
        padding-top: 6px;
        margin-top: 18px;
    }}

    hr {{
        border-color: {border} !important;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_masthead(kicker: str, title: str, right_meta: str = "") -> None:
    html = f"""
    <div class="bw-masthead">
        <div>
            <div class="bw-meta">{kicker}</div>
            <h1 style="margin:2px 0 0 0; font-size:2.05rem;">{title}</h1>
        </div>
        <div class="bw-meta">{right_meta}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def render_kpi_strip(items: list[tuple[str, str, str]]) -> None:
    cards = []
    for label, value, sub in items:
        cards.append(
            f'<div class="bw-kpi">'
            f'<div class="bw-kpi-label">{label}</div>'
            f'<div class="bw-kpi-value">{value}</div>'
            f'<div class="bw-kpi-sub">{sub}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="bw-kpi-row">{"".join(cards)}</div>', unsafe_allow_html=True)


def render_analyst_note(heading: str, body: str) -> None:
    st.markdown(
        f'<div class="bw-analyst-note"><div class="bw-meta" style="margin-bottom:4px;">{heading}</div>{body}</div>',
        unsafe_allow_html=True,
    )


def render_data_badges(show_public: bool = False, show_assumed: bool = False, show_output: bool = False) -> None:
    parts = []
    if show_public:
        parts.append('<span class="bw-badge-public">Public Data</span>')
    if show_assumed:
        parts.append('<span class="bw-badge-assumed">Model Assumptions</span>')
    if show_output:
        parts.append('<span class="bw-badge-output">Simulation Outputs</span>')
    if parts:
        st.markdown(" ".join(parts), unsafe_allow_html=True)


def brand_editorial_plate_svg(brand_id: str) -> str:
    """
    Distinct, restrained geometric editorial plate per brand (no copyrighted logos or fake ads).
    """
    if brand_id == "campus":
        return """
        <svg viewBox="0 0 420 120" width="100%" height="120" xmlns="http://www.w3.org/2000/svg" style="display:block;border:1px solid #41474A;">
          <rect width="420" height="120" fill="#173B2B"/>
          <line x1="0" y1="96" x2="420" y2="96" stroke="#B4D66B" stroke-width="1.5" stroke-opacity="0.7"/>
          <polyline points="20,96 90,62 155,74 235,34 315,50 400,22" fill="none" stroke="#B4D66B" stroke-width="2"/>
          <circle cx="235" cy="34" r="3.5" fill="#B4D66B"/>
          <circle cx="400" cy="22" r="3.5" fill="#E8F0E8"/>
          <text x="18" y="34" fill="#E8F0E8" font-family="Georgia,serif" font-size="22" letter-spacing="0.5">Campus Activewear</text>
          <text x="18" y="52" fill="#B4D66B" font-family="monospace" font-size="9.5" letter-spacing="1.8">ATHLETIC EDITORIAL · SPORTS &amp; ATHLEISURE</text>
          <text x="18" y="111" fill="#A9BCB0" font-family="monospace" font-size="8.5">ARCHETYPE 01 · PROPOSED SIMULATION THEME (NOT OFFICIAL BRAND IDENTITY)</text>
        </svg>
        """
    elif brand_id == "redtape":
        return """
        <svg viewBox="0 0 420 120" width="100%" height="120" xmlns="http://www.w3.org/2000/svg" style="display:block;border:1px solid #41474A;">
          <rect width="420" height="120" fill="#E9E5DF"/>
          <rect x="0" y="0" width="10" height="120" fill="#702C39"/>
          <rect x="330" y="18" width="72" height="72" fill="none" stroke="#702C39" stroke-width="1.2"/>
          <line x1="330" y1="90" x2="402" y2="18" stroke="#A69A8B" stroke-width="1"/>
          <text x="26" y="42" fill="#292722" font-family="Georgia,serif" font-size="24" letter-spacing="0.8">RedTape</text>
          <text x="26" y="60" fill="#702C39" font-family="monospace" font-size="9.5" letter-spacing="1.8">FASHION EDITORIAL · MAINSTREAM LIFESTYLE</text>
          <line x1="26" y1="88" x2="310" y2="88" stroke="#A69A8B" stroke-width="1"/>
          <text x="26" y="108" fill="#5D564E" font-family="monospace" font-size="8.5">ARCHETYPE 02 · PROPOSED SIMULATION THEME (NOT OFFICIAL BRAND IDENTITY)</text>
        </svg>
        """
    else:
        return """
        <svg viewBox="0 0 420 120" width="100%" height="120" xmlns="http://www.w3.org/2000/svg" style="display:block;border:1px solid #41474A;">
          <rect width="420" height="120" fill="#222222"/>
          <rect x="0" y="92" width="420" height="28" fill="#181818"/>
          <rect x="345" y="20" width="54" height="54" fill="#F07832"/>
          <text x="355" y="54" fill="#181818" font-family="monospace" font-weight="700" font-size="16">VFM</text>
          <text x="20" y="40" fill="#E8E8E8" font-family="Inter,sans-serif" font-weight="700" font-size="22" letter-spacing="-0.2">Asian Footwear</text>
          <text x="20" y="58" fill="#F07832" font-family="monospace" font-size="9.5" letter-spacing="1.6">URBAN UTILITY · AFFORDABLE SPORTS &amp; CASUAL</text>
          <text x="20" y="109" fill="#9A9A9A" font-family="monospace" font-size="8.5">ARCHETYPE 03 · PROPOSED SIMULATION THEME (NOT OFFICIAL BRAND IDENTITY)</text>
        </svg>
        """
