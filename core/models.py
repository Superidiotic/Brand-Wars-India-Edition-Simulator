"""Core dataclasses for BRAND WARS: INDIA EDITION."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional


@dataclass
class BrandState:
    brand_id: str
    name: str
    quarter: int
    awareness: float
    equity: float
    quality: float
    design: float
    innovation: float
    comfort: float
    durability: float
    sustainability: float
    list_price: float
    effective_price: float
    unit_cogs: float
    cash_cr: float
    inventory_lakhs: float
    in_transit_lakhs: float
    retailer_satisfaction: float
    loyalty: float
    defect_rate: float
    return_rate: float
    active_variants: int
    positioning: Dict[str, float]
    target_positioning: Dict[str, float]
    distribution_coverage: Dict[str, float]
    last_units_sold_lakhs: float = 0.0
    last_revenue_cr: float = 0.0
    last_contribution_cr: float = 0.0
    last_operating_profit_cr: float = 0.0
    last_market_share: float = 0.333
    last_channel_shares: Dict[str, float] = field(default_factory=dict)
    last_segment_shares: Dict[str, float] = field(default_factory=dict)
    last_marketing_total_cr: float = 0.0
    consecutive_discount_quarters: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BrandState":
        return cls(**data)


@dataclass
class QuarterDecision:
    brand_id: str
    quarter: int
    # Product strategy
    list_price: float
    discount_pct: float  # 0.0 - 0.45
    bundle_offer: bool = False
    segment_offer_target: str = "none"  # none or segment_id
    segment_offer_discount_pct: float = 0.0  # extra 0 - 0.15
    quality_invest_cr: float = 2.0
    design_invest_cr: float = 1.5
    innovation_invest_cr: float = 1.5
    comfort_durability_invest_cr: float = 1.5
    sustainability_invest_cr: float = 0.8
    defect_control_invest_cr: float = 1.0
    new_launches: int = 1
    variant_delta: int = 0  # -2 to +6
    # Marketing (₹ crore across 9 channels)
    marketing_spend: Dict[str, float] = field(default_factory=dict)
    # Distribution coverage change requests (percentage points delta per channel)
    distribution_invest_pts: Dict[str, float] = field(default_factory=dict)
    # Customer strategy (₹ crore)
    loyalty_program_cr: float = 0.8
    repeat_campaign_cr: float = 0.6
    customer_service_cr: float = 0.6
    influencer_community_cr: float = 0.4
    referral_program_cr: float = 0.4
    # Operations
    production_order_lakhs: float = 24.0
    # Target brand positioning (moves gradually toward this)
    target_positioning: Dict[str, float] = field(default_factory=dict)
    positioning_invest_cr: float = 0.5
    # Competitive intelligence purchase
    intelligence_tier: str = "basic"  # basic | standard | deep

    def total_product_invest_cr(self) -> float:
        launch_cost = self.new_launches * 1.6
        variant_cost = max(0, self.variant_delta) * 0.45
        return (
            self.quality_invest_cr
            + self.design_invest_cr
            + self.innovation_invest_cr
            + self.comfort_durability_invest_cr
            + self.sustainability_invest_cr
            + self.defect_control_invest_cr
            + launch_cost
            + variant_cost
        )

    def total_marketing_cr(self) -> float:
        return sum(max(0.0, v) for v in self.marketing_spend.values())

    def total_customer_invest_cr(self) -> float:
        return (
            self.loyalty_program_cr
            + self.repeat_campaign_cr
            + self.customer_service_cr
            + self.influencer_community_cr
            + self.referral_program_cr
        )

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "QuarterDecision":
        return cls(**data)


@dataclass
class DecisionJournalEntry:
    quarter: int
    market_diagnosis: str
    strategic_objective: str
    key_decision: str
    expected_revenue_cr: float
    expected_share_pct: float
    expected_contribution_cr: float
    assumptions: str
    main_risk: str
    actual_revenue_cr: Optional[float] = None
    actual_share_pct: Optional[float] = None
    actual_contribution_cr: Optional[float] = None
    prediction_accuracy_score: Optional[float] = None
    reflection_note: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DecisionJournalEntry":
        return cls(**data)


@dataclass
class CampaignState:
    campaign_id: str
    player_brand_id: str
    current_quarter: int
    total_quarters: int
    scenario_config: Dict[str, Any]
    financial_params: Dict[str, Any]
    scoring_weights: Dict[str, float]
    brands: Dict[str, BrandState]
    segment_shares_state: Dict[str, float]
    history: List[Dict[str, Any]] = field(default_factory=list)
    journal: List[DecisionJournalEntry] = field(default_factory=list)
    boardroom_responses: List[Dict[str, Any]] = field(default_factory=list)
    competitor_memory: Dict[str, Any] = field(default_factory=dict)
    pending_event_id: Optional[str] = None
    completed: bool = False
    what_if_snapshots: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "campaign_id": self.campaign_id,
            "player_brand_id": self.player_brand_id,
            "current_quarter": self.current_quarter,
            "total_quarters": self.total_quarters,
            "scenario_config": self.scenario_config,
            "financial_params": self.financial_params,
            "scoring_weights": self.scoring_weights,
            "brands": {k: v.to_dict() for k, v in self.brands.items()},
            "segment_shares_state": self.segment_shares_state,
            "history": self.history,
            "journal": [j.to_dict() for j in self.journal],
            "boardroom_responses": self.boardroom_responses,
            "competitor_memory": self.competitor_memory,
            "pending_event_id": self.pending_event_id,
            "completed": self.completed,
            "what_if_snapshots": self.what_if_snapshots,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CampaignState":
        return cls(
            campaign_id=data["campaign_id"],
            player_brand_id=data["player_brand_id"],
            current_quarter=data["current_quarter"],
            total_quarters=data["total_quarters"],
            scenario_config=data["scenario_config"],
            financial_params=data["financial_params"],
            scoring_weights=data["scoring_weights"],
            brands={k: BrandState.from_dict(v) for k, v in data["brands"].items()},
            segment_shares_state=data["segment_shares_state"],
            history=data.get("history", []),
            journal=[DecisionJournalEntry.from_dict(j) for j in data.get("journal", [])],
            boardroom_responses=data.get("boardroom_responses", []),
            competitor_memory=data.get("competitor_memory", {}),
            pending_event_id=data.get("pending_event_id"),
            completed=data.get("completed", False),
            what_if_snapshots=data.get("what_if_snapshots", []),
        )
