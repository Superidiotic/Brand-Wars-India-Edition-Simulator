# BRAND WARS: INDIA EDITION
## The Competitive Brand Strategy Simulator

*You don't manage a brand in isolation.*

An interactive 12-quarter competitive brand management simulator featuring three educational brand archetypes inspired by public disclosures from **Campus Activewear**, **RedTape**, and **Asian Footwear**.

> **Disclaimer:** Educational simulation only. Not affiliated with or endorsed by Campus Activewear, RedTape, or Asian Footwears. All numerical starting values, elasticities, budgets, costs, and outcomes are **Model Assumptions** or **Simulation Outputs**, never actual company financials or market shares.

---

## Features
- **3 Real Brand Archetypes** with distinct editorial workspaces (Campus Activewear, RedTape, Asian Footwear)
- **Dark Executive War Room** and **Light Editorial Reports** workspace switcher
- **5 Evolving Customer Segments** driven by a transparent **Softmax weighted-utility choice model**
- **Adaptive AI Competitors** with explainable rule-based reactions and imperfect intelligence tiers
- **9 Marketing Channels** (with exponential diminishing returns) & **6 Distribution Channels** (with commissions, retailer margins, conflict, and cannibalisation)
- **Financial & Operations Engine**: Revenue, COGS, Contribution Margin, Operating Profit, Cash Flow, Working Capital, ROAS vs. Marketing ROI, CAC, LTV, Inventory Turnover, Stockouts, Returns
- **Connected Market Shocks** with traceable causal chains
- **Strategic DNA & Decision Journal** tracking expected vs. actual outcomes and execution inconsistencies
- **What-If Lab** for counterfactual quarter replay without altering your live campaign
- **Boardroom Mode** (Q04, Q08, Q12) with evidence-backed evaluation
- **Final Strategy Audit** with configurable scoring weights
- **19-Sheet Formula-Driven Excel Workbook** (OpenPyXL) with live Excel formulas, conditional formatting, and charts
- **SQLite Persistence** + JSON campaign export/import

---

## Run Locally

### Quick Start (Windows)
Double-click **`Start Brand Wars.bat`** in the project folder to automatically check/install dependencies and launch the app in your browser.

### Manual Start (PowerShell / Terminal)

```powershell
cd C:\Users\bhaga\.gemini\antigravity\scratch\brand_wars_india
python -m pip install -r requirements.txt
streamlit run app.py
```

## Run Automated Tests

```powershell
pytest -v
```

---

## Architecture

- `config/` — Brands, segments, channels, events, settings, source register
- `core/` — Market, consumer, pricing, marketing, distribution, inventory, financial, competitor, events, DNA, boardroom, scoring, Excel, and persistence engines
- `ui/` — Editorial design system, analyst charts, and 15 Streamlit pages
- `tests/` — Pytest validation suite covering invariants, reproducibility, persistence, and Excel reconciliation
