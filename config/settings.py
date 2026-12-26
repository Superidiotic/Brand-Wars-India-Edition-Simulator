"""
Global simulation assumptions, financial parameters, and scoring weights.
All values are configurable MODEL ASSUMPTIONS.
"""

DEFAULT_SCENARIO_CONFIG = {
    "total_quarters": 12,
    "base_market_consumers_lakhs": 145.0,   # active quarterly shoppers across 3-brand overlapping consideration set
    "base_quarterly_market_growth": 0.024,  # 2.4% per quarter (~10% annualised category growth assumption)
    "softmax_temperature": 0.72,            # controls sharpness of choice model
    "competitor_aggressiveness": 0.62,      # global multiplier 0.2 - 1.2
    "enable_market_shocks": True,
    "random_seed": 2026,
    "intelligence_tier_costs_cr": {
        "basic": 0.0,       # noisy public signals only
        "standard": 1.2,    # retail audit & panel sample
        "deep": 3.0,        # syndicated competitive intelligence
    },
    "intelligence_error_std": {
        "basic": 0.22,
        "standard": 0.11,
        "deep": 0.05,
    },
}

DEFAULT_FINANCIAL_PARAMS = {
    "tax_rate": 0.25,
    "working_capital_days_receivable": 22,
    "working_capital_days_payable": 30,
    "inventory_holding_cost_per_pair_q": 28.0,
    "stockout_penalty_rate": 0.18,         # retailer dissatisfaction impact scaler
    "replenishment_lead_time_share": 0.85, # share of ordered stock arriving same quarter
    "min_price_inr": 599.0,
    "max_price_inr": 3999.0,
    "max_discount_pct": 0.45,
    "fixed_corporate_opex_cr": 14.0,
    "overdraft_interest_rate_q": 0.032,
}

DEFAULT_SCORING_WEIGHTS = {
    "cumulative_contribution": 0.20,
    "market_share_development": 0.15,
    "brand_equity": 0.15,
    "customer_loyalty_retention": 0.15,
    "marketing_efficiency": 0.10,
    "strategic_consistency": 0.10,
    "financial_discipline": 0.10,
    "decision_quality_learning": 0.05,
}

SCORE_LABELS = {
    "cumulative_contribution": "Cumulative Contribution",
    "market_share_development": "Market Share Development",
    "brand_equity": "Brand Equity",
    "customer_loyalty_retention": "Customer Loyalty & Retention",
    "marketing_efficiency": "Marketing Efficiency",
    "strategic_consistency": "Strategic Consistency",
    "financial_discipline": "Financial Discipline",
    "decision_quality_learning": "Decision Quality & Learning",
}

POSITIONING_AXES = [
    ("affordability_vs_premium", "Affordable", "Premium"),
    ("functional_vs_fashion", "Functional", "Fashionable"),
    ("mass_vs_aspirational", "Mass-Market", "Aspirational"),
    ("performance_vs_lifestyle", "Performance", "Lifestyle"),
    ("value_vs_innovation", "Value", "Innovation"),
]
