<p align="center">
  <img src="assets/banner.svg" alt="Brand Wars: India Edition — Competitive Brand Strategy Simulator" width="100%" />
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-171A1D?style=flat-square&logo=python&logoColor=B89B65" />
  <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-15_Pages-171A1D?style=flat-square&logo=streamlit&logoColor=B89B65" />
  <img alt="Excel" src="https://img.shields.io/badge/Excel-19_Sheet_Workbook-171A1D?style=flat-square&logo=microsoftexcel&logoColor=B4D66B" />
  <img alt="Tests" src="https://img.shields.io/badge/Pytest-8%2F8_Passing-173B2B?style=flat-square&logo=pytest&logoColor=B4D66B" />
</p>

<p align="center">
  <a href="#-quick-start">Quick Start</a> ·
  <a href="#-brand-archetypes">Brand Archetypes</a> ·
  <a href="#-quarter-simulation-loop">Simulation Loop</a> ·
  <a href="#-explore-features">Features</a> ·
  <a href="#-architecture">Architecture</a> ·
  <a href="#-data-integrity">Data Integrity</a>
</p>

> **Disclaimer:** Educational simulation only. Not affiliated with or endorsed by Campus Activewear, RedTape, or Asian Footwears. All numerical starting values, elasticities, budgets, costs, and outcomes are **Model Assumptions** or **Simulation Outputs**, never actual company financials or market shares.

---

## ⚡ Quick Start

### Windows (One-Click)
Double-click **`Start Brand Wars.bat`** in the project folder to automatically check/install dependencies and launch the app in your browser.

### Manual Start (PowerShell / Terminal)
```powershell
cd C:\Users\bhaga\.gemini\antigravity\scratch\brand_wars_india
python -m pip install -r requirements.txt
streamlit run app.py
```

### Run Automated Tests
```powershell
pytest -v
```

---

## 👟 Brand Archetypes

<p align="center">
  <img src="assets/brand_archetypes.svg" alt="Campus Activewear, RedTape, and Asian Footwear archetypes" width="100%" />
</p>

*Proposed simulation themes only — not official brand colour specifications.*

---

## 🔁 Quarter Simulation Loop

```mermaid
flowchart LR
    A["Market Briefing\n& Shocks"] --> B["Competitive\nIntelligence"]
    B --> C["Player Strategy\n(Price · Product · Media)"]
    C --> D["Budget & Cash\nValidation"]
    D --> E["Adaptive AI\nCompetitors"]
    E --> F["Softmax Demand\n& Inventory"]
    F --> G["P&L, Cash Flow\n& Unit Economics"]
    G --> H["Decision Journal\n& DNA Audit"]
```

---

## 🧭 Explore Features

<details open>
<summary><strong>15-Page Strategy Workspace</strong></summary>

1. Game Lobby (save/load SQLite & JSON import)
2. Brand Selection (editorial asymmetric profiles & scenario setup)
3. Executive War Room (KPIs, market briefing, decision receipt, quarter close)
4. Brand Strategy Centre (dynamic perceptual map with positioning inertia)
5. Competitive Intelligence (imperfect signals & confidence tiers)
6. Consumer Insights (5 evolving segments)
7. Pricing & Product Lab (MRP, discounts, bundles, R&D, launches)
8. Marketing Command Centre (9 channels with diminishing returns)
9. Distribution Control Room (6 channels, commissions, conflict, cannibalisation)
10. Finance & Operations (P&L waterfall, cash flow, inventory, LTV/CAC, ROAS vs ROI)
11. Decision Journal & Strategic DNA Tracker
12. What-If Lab (counterfactual replay of completed quarters)
13. Boardroom Mode (Q04, Q08, Q12 reviews)
14. Final Strategy Audit (weighted scoring & Excel export)
15. Model Documentation & Source Register

</details>

<details>
<summary><strong>Simulation Engines & Economics</strong></summary>

- **Consumer Choice:** Transparent Softmax weighted-utility model across 5 distinct segments (*Value Seekers*, *Fitness & Performance*, *Fashion-Forward Youth*, *Everyday Urban*, *Family & Practical*).
- **Adaptive AI Competitors:** Explainable, deterministic rule-based agents reacting to player moves, cost shocks, and margin pressure.
- **Connected Market Shocks:** 10 causal events (raw material spikes, digital ad inflation, eco trends, supply delays, marketplace take-rate hikes, etc.).
- **Financial Discipline:** Strictly separates Revenue, Contribution, Operating Profit, Cash Flow, and Working Capital.

</details>

<details>
<summary><strong>19-Sheet Formula-Driven Excel Integration</strong></summary>

Export a live OpenPyXL workbook after any quarter or at campaign close with:
- Live Excel formulas (`SUMIFS`, `AVERAGEIFS`, gross profit, margin & ratio formulas)
- Conditional formatting and embedded comparison chart
- Full separation of assumptions, historical outputs, formula docs, and Source Register

</details>

---

## 🏗 Architecture

```text
brand_wars_india/
├── app.py                   # 15-page Streamlit entry point
├── Start Brand Wars.bat     # Double-click Windows launcher
├── start.ps1                # PowerShell launcher
├── assets/                  # Editorial SVG visuals for README
├── config/                  # Brands, segments, channels, events, settings, sources
├── core/                    # Market, consumer, competitor, financial, DNA, Excel & SQLite engines
├── ui/                      # Design system theme, Plotly analyst charts, 15 pages
└── tests/                   # Pytest validation suite
```

---

## 📊 Data Integrity

All information is separated into three explicit categories inside both the app and the Excel workbook:

1. **PUBLIC DATA** — Qualitative brand positioning themes from official websites and public corporate disclosures.
2. **MODEL ASSUMPTIONS** — Configurable hypothetical starting prices, COGS, equity indices, budgets, and elasticities.
3. **SIMULATION OUTPUTS** — Reproducible model-generated outcomes computed from the player's decisions and seed.
