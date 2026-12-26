"""
Real Indian footwear brand archetypes for educational simulation.
Strictly separates PUBLIC DATA from MODEL ASSUMPTIONS.
Do not imply official affiliation or endorsement.
"""

BRAND_IDS = ["campus", "redtape", "asian"]

BRANDS = {
    "campus": {
        "id": "campus",
        "name": "Campus Activewear",
        "short_name": "Campus",
        "accent_color": "#B4D66B",  # lime accent (proposed simulation theme)
        "theme": {
            "primary": "#173B2B",     # forest green
            "surface": "#242A27",     # graphite
            "paper": "#E8F0E8",       # chalk
            "accent": "#B4D66B",      # lime
            "chart_color": "#4F9D69",
            "visual_note": "Athletic editorial · movement & accessibility",
        },
        "tagline": "Accessible sports & athleisure built for young India",
        # PUBLIC DATA (grounded in annual reports / official site)
        "public_data": {
            "positioning": "Accessible sports and athleisure footwear brand in India.",
            "strategic_themes": [
                "Trend-led design and youth appeal",
                "Functionality and everyday comfort",
                "Value-fashion and affordability",
                "Omnichannel reach (trade distribution, EBOs, digital/D2C)",
                "Vertically integrated, agile manufacturing",
            ],
            "portfolio": "Sports shoes, running shoes, sneakers, sandals, slippers, and athleisure.",
            "strategic_tension": "Premiumisation without losing accessibility.",
            "disclaimer": "Educational simulation archetype based on public disclosures. Not confidential strategy.",
        },
        # MODEL ASSUMPTIONS (clearly hypothetical starting parameters in ₹ crore / ₹ per pair / 0-100 scale)
        "assumptions": {
            "starting_awareness": 74.0,
            "starting_equity": 66.0,
            "starting_quality": 64.0,
            "starting_design": 68.0,
            "starting_innovation": 58.0,
            "starting_comfort": 66.0,
            "starting_durability": 63.0,
            "starting_sustainability": 42.0,
            "starting_list_price": 1499.0,
            "starting_unit_cogs": 685.0,
            "starting_cash_cr": 180.0,
            "quarterly_budget_cap_cr": 140.0,
            "starting_inventory_lakhs": 24.0,
            "starting_retailer_satisfaction": 70.0,
            "starting_loyalty": 56.0,
            "starting_defect_rate": 0.032,
            "starting_return_rate": 0.065,
            "positioning": {
                "affordability_vs_premium": 42.0,   # 0 = ultra-affordable, 100 = premium
                "functional_vs_fashion": 56.0,      # 0 = pure functional, 100 = pure fashion
                "mass_vs_aspirational": 48.0,       # 0 = mass-market, 100 = aspirational
                "performance_vs_lifestyle": 46.0,   # 0 = performance, 100 = lifestyle
                "value_vs_innovation": 48.0,        # 0 = pure value, 100 = pure innovation
            },
            "distribution_coverage": {
                "d2c_web": 48.0,
                "ebo": 38.0,
                "mbr": 78.0,
                "lfr": 58.0,
                "marketplaces": 76.0,
                "regional_dist": 74.0,
            },
        },
        # AI Competitor Personality (used when not player-controlled)
        "competitor_profile": {
            "archetype": "Balanced Growth Leader",
            "strategic_personality": "Agile defender that balances accessible pricing with trend-led launches and omnichannel reach.",
            "financial_objective": "Defend volume share while gradually improving average selling price (ASP) and gross margin.",
            "preferred_segment": "fashion_youth",
            "secondary_segment": "everyday_urban",
            "risk_appetite": 0.55,
            "pricing_philosophy": "Disciplined accessible pricing; matches sharp discounts selectively to protect core share.",
            "marketing_preference": ["instagram", "youtube", "retail_visibility", "marketplace_ads"],
            "distribution_strategy": "Balanced omnichannel with strong MBR, marketplace, and growing EBO footprint.",
            "base_aggressiveness": 0.60,
        },
    },
    "redtape": {
        "id": "redtape",
        "name": "RedTape",
        "short_name": "RedTape",
        "accent_color": "#702C39",  # burgundy (proposed simulation theme)
        "theme": {
            "primary": "#702C39",     # burgundy
            "surface": "#292722",     # ink
            "paper": "#E9E5DF",       # bone
            "accent": "#A69A8B",      # taupe
            "chart_color": "#9B4454",
            "visual_note": "Contemporary fashion editorial · aspiration & lifestyle",
        },
        "tagline": "Mid-premium mainstream lifestyle & fashion destination",
        "public_data": {
            "positioning": "Mid-premium mainstream lifestyle footwear and fashion brand.",
            "strategic_themes": [
                "International styling and fashion appeal",
                "Comfort across casual, athleisure, and lifestyle",
                "Multi-sub-brand architecture across price tiers",
                "Transition from footwear core to full lifestyle",
                "Strong EBO and digital marketplace synergy",
            ],
            "portfolio": "Casual shoes, sneakers, athleisure footwear, leather footwear, apparel, and accessories.",
            "strategic_tension": "Maintaining aspiration while defending value.",
            "disclaimer": "Educational simulation archetype based on public disclosures. Not confidential strategy.",
        },
        "assumptions": {
            "starting_awareness": 70.0,
            "starting_equity": 71.0,
            "starting_quality": 70.0,
            "starting_design": 73.0,
            "starting_innovation": 56.0,
            "starting_comfort": 68.0,
            "starting_durability": 67.0,
            "starting_sustainability": 44.0,
            "starting_list_price": 1999.0,
            "starting_unit_cogs": 890.0,
            "starting_cash_cr": 195.0,
            "quarterly_budget_cap_cr": 150.0,
            "starting_inventory_lakhs": 20.0,
            "starting_retailer_satisfaction": 68.0,
            "starting_loyalty": 59.0,
            "starting_defect_rate": 0.028,
            "starting_return_rate": 0.072,
            "positioning": {
                "affordability_vs_premium": 66.0,
                "functional_vs_fashion": 74.0,
                "mass_vs_aspirational": 72.0,
                "performance_vs_lifestyle": 76.0,
                "value_vs_innovation": 52.0,
            },
            "distribution_coverage": {
                "d2c_web": 54.0,
                "ebo": 64.0,
                "mbr": 56.0,
                "lfr": 68.0,
                "marketplaces": 74.0,
                "regional_dist": 52.0,
            },
        },
        "competitor_profile": {
            "archetype": "Aspirational Margin Protector",
            "strategic_personality": "Style-led competitor that defends aspiration through EBO presence, fashion imagery, and tactical promotional bursts.",
            "financial_objective": "Maximise contribution margin and brand equity while defending Tier-1/Tier-2 lifestyle share.",
            "preferred_segment": "fashion_youth",
            "secondary_segment": "everyday_urban",
            "risk_appetite": 0.50,
            "pricing_philosophy": "Anchor higher on MRP with selective seasonal promotions rather than permanent price cuts.",
            "marketing_preference": ["influencer", "instagram", "collaborations", "events"],
            "distribution_strategy": "EBO-led and LFR-supported lifestyle retail with curated marketplace presence.",
            "base_aggressiveness": 0.55,
        },
    },
    "asian": {
        "id": "asian",
        "name": "Asian Footwear",
        "short_name": "Asian",
        "accent_color": "#F07832",  # orange accent (proposed simulation theme)
        "theme": {
            "primary": "#222222",     # black
            "surface": "#2A2B2E",     # retail steel dark
            "paper": "#E8E8E8",       # white
            "accent": "#F07832",      # orange
            "chart_color": "#F07832",
            "visual_note": "Accessible retail · everyday value & urban utility",
        },
        "tagline": "Made to Move. Built for Everyday India.",
        "public_data": {
            "positioning": "Affordable sports, running, walking, and casual footwear brand.",
            "strategic_themes": [
                "Pocket-friendly comfort and memory-foam everyday tech",
                "High-velocity sports, walking, and casual sneakers",
                "Strong digital marketplace traction",
                "Durable everyday wear for value-conscious India",
            ],
            "portfolio": "Running shoes, walking shoes, gym/training shoes, casual sneakers, sandals, and slippers.",
            "strategic_tension": "Differentiation and brand preference without losing affordability.",
            "disclaimer": "Educational simulation archetype based on public disclosures. Not confidential strategy.",
        },
        "assumptions": {
            "starting_awareness": 58.0,
            "starting_equity": 52.0,
            "starting_quality": 58.0,
            "starting_design": 57.0,
            "starting_innovation": 51.0,
            "starting_comfort": 64.0,
            "starting_durability": 61.0,
            "starting_sustainability": 36.0,
            "starting_list_price": 1049.0,
            "starting_unit_cogs": 505.0,
            "starting_cash_cr": 140.0,
            "quarterly_budget_cap_cr": 115.0,
            "starting_inventory_lakhs": 26.0,
            "starting_retailer_satisfaction": 67.0,
            "starting_loyalty": 50.0,
            "starting_defect_rate": 0.039,
            "starting_return_rate": 0.078,
            "positioning": {
                "affordability_vs_premium": 22.0,
                "functional_vs_fashion": 42.0,
                "mass_vs_aspirational": 26.0,
                "performance_vs_lifestyle": 38.0,
                "value_vs_innovation": 36.0,
            },
            "distribution_coverage": {
                "d2c_web": 44.0,
                "ebo": 22.0,
                "mbr": 62.0,
                "lfr": 36.0,
                "marketplaces": 82.0,
                "regional_dist": 68.0,
            },
        },
        "competitor_profile": {
            "archetype": "Value Velocity Challenger",
            "strategic_personality": "Hungry price-value challenger pushing marketplace visibility, fast turnover, and comfort-first affordability.",
            "financial_objective": "Accelerate unit volume and awareness while protecting cash conversion.",
            "preferred_segment": "value_seekers",
            "secondary_segment": "family_practical",
            "risk_appetite": 0.68,
            "pricing_philosophy": "Undercut rivals on effective selling price; aggressively deploy marketplace promos.",
            "marketing_preference": ["marketplace_ads", "search", "youtube", "influencer"],
            "distribution_strategy": "Marketplace-first velocity supported by regional distributors and growing MBR reach.",
            "base_aggressiveness": 0.72,
        },
    },
}
