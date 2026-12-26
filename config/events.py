"""
Connected market shocks and causal events.
Each event has traceable causal consequences across costs, demand, channels, or segments.
"""

MARKET_EVENTS = [
    {
        "id": "raw_material_spike",
        "title": "EVA & Synthetic Raw Material Inflation",
        "category": "Cost Shock",
        "probability": 0.16,
        "description": "Petrochemical derivative prices surge, increasing sole and upper manufacturing costs.",
        "causal_chain": "Higher input costs -> Higher COGS per pair (+11%) -> Gross margin pressure -> Pricing/discount trade-off -> Demand & competitor reaction.",
        "effects": {
            "cogs_multiplier": 1.11,
            "market_growth_delta": -0.015,
        },
        "affected_segments": ["value_seekers", "family_practical"],
    },
    {
        "id": "digital_ad_inflation",
        "title": "Festive Digital Ad Auction Spike",
        "category": "Marketing Cost Shock",
        "probability": 0.15,
        "description": "Increased advertiser bidding raises CPMs across Instagram, YouTube, Search, and Marketplaces.",
        "causal_chain": "Higher digital CPMs (+18%) -> Lower effective reach per rupee -> Higher CAC -> Need to optimise channel mix or shift offline/retail.",
        "effects": {
            "digital_ad_cost_multiplier": 1.18,
            "market_growth_delta": 0.025,
        },
        "affected_segments": ["fashion_youth", "everyday_urban"],
    },
    {
        "id": "sustainability_wave",
        "title": "Eco-Conscious Footwear Trend",
        "category": "Consumer Shift",
        "probability": 0.12,
        "description": "Urban youth and fitness consumers increasingly reward recycled uppers and lower-impact packaging.",
        "causal_chain": "Rising eco preference -> Sustainability weight increases across segments -> Low-eco brands lose preference edge -> Product R&D payoff rises.",
        "effects": {
            "sustainability_weight_boost": 0.14,
            "equity_bonus_sustainable": 2.0,
        },
        "affected_segments": ["fashion_youth", "fitness_performance"],
    },
    {
        "id": "fashion_retro_shift",
        "title": "Chunky Retro Sneaker Wave",
        "category": "Trend Shift",
        "probability": 0.14,
        "description": "Social media trends accelerate demand for bold, fashion-forward lifestyle sneakers.",
        "causal_chain": "Retro fashion wave -> Fashion-Forward Youth expands (+4%) -> Design & collaboration sensitivity rises -> Functional-only lines lose traction.",
        "effects": {
            "segment_growth": {"fashion_youth": 0.04, "fitness_performance": -0.01},
            "fashion_weight_boost": 0.10,
        },
        "affected_segments": ["fashion_youth"],
    },
    {
        "id": "influencer_controversy",
        "title": "Category Influencer Credibility Backlash",
        "category": "Reputation Event",
        "probability": 0.09,
        "description": "Viral backlash against over-sponsored product reviews lowers consumer trust in paid creator ads.",
        "causal_chain": "Creator scepticism -> Influencer channel effectiveness drops (-22%) -> Brands reliant on creators face lower conversion & equity risk.",
        "effects": {
            "channel_eff_multiplier": {"influencer": 0.78},
            "equity_risk_high_influencer": -1.5,
        },
        "affected_segments": ["fashion_youth", "everyday_urban"],
    },
    {
        "id": "supply_chain_disruption",
        "title": "Regional Logistics & Component Delay",
        "category": "Operations Shock",
        "probability": 0.11,
        "description": "Monsoon and component bottlenecks slow factory replenishment and extend lead times.",
        "causal_chain": "Replenishment delay (-12% received stock) -> Higher stockout risk -> Unfulfilled demand spills to better-stocked rivals -> Retailer friction.",
        "effects": {
            "replenishment_multiplier": 0.88,
            "fulfilment_cost_multiplier": 1.07,
        },
        "affected_segments": ["everyday_urban", "family_practical"],
    },
    {
        "id": "economic_slowdown",
        "title": "Consumer Discretionary Slowdown",
        "category": "Macro Shock",
        "probability": 0.12,
        "description": "Tighter household budgets dampen overall category expansion and heighten price sensitivity.",
        "causal_chain": "Lower discretionary spend -> Market growth softens (-3.5%) -> Price sensitivity rises (+12%) -> Value Seekers grow while premium MRPs face resistance.",
        "effects": {
            "market_growth_delta": -0.035,
            "price_sensitivity_boost": 0.12,
            "segment_growth": {"value_seekers": 0.03, "fashion_youth": -0.02},
        },
        "affected_segments": ["value_seekers", "family_practical", "fashion_youth"],
    },
    {
        "id": "fitness_boom",
        "title": "Urban Running & Wellness Surge",
        "category": "Category Tailwind",
        "probability": 0.13,
        "description": "Rising marathon participation and gym culture lift demand for cushioned performance shoes.",
        "causal_chain": "Wellness surge -> Fitness & Performance segment expands (+5%) -> Quality & comfort sensitivity rises -> Performance innovations command better ASP.",
        "effects": {
            "market_growth_delta": 0.025,
            "segment_growth": {"fitness_performance": 0.05, "everyday_urban": 0.02},
            "quality_weight_boost": 0.08,
        },
        "affected_segments": ["fitness_performance", "everyday_urban"],
    },
    {
        "id": "marketplace_commission_hike",
        "title": "Marketplace Take-Rate & Fee Revision",
        "category": "Channel Shock",
        "probability": 0.11,
        "description": "Major online marketplaces raise commission rates and fulfilment surcharges.",
        "causal_chain": "Marketplace commission rises (+4.0 pp) -> Channel contribution margin compresses -> Over-indexed brands must push D2C, MBR, or adjust promo depth.",
        "effects": {
            "marketplace_commission_delta": 0.04,
            "marketplace_fulfilment_delta": 14.0,
        },
        "affected_segments": ["value_seekers", "fashion_youth"],
    },
    {
        "id": "steady_festive_quarter",
        "title": "Normal Seasonal Trading Quarter",
        "category": "Baseline",
        "probability": 0.20,
        "description": "Balanced consumer sentiment with steady athleisure replacement demand and stable input costs.",
        "causal_chain": "Stable macro baseline -> Outcomes driven primarily by player strategy, execution consistency, and competitor responses.",
        "effects": {
            "market_growth_delta": 0.015,
        },
        "affected_segments": ["everyday_urban", "family_practical", "fashion_youth"],
    },
]
