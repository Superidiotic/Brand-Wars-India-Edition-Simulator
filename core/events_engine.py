"""Connected market shocks & causal events engine."""

from __future__ import annotations

import random
from typing import Dict, Any, Optional
from config.events import MARKET_EVENTS


def get_event_by_id(event_id: str) -> Dict[str, Any]:
    for ev in MARKET_EVENTS:
        if ev["id"] == event_id:
            return ev
    return MARKET_EVENTS[-1]


def select_quarter_event(
    quarter: int,
    seed: int,
    enable_shocks: bool = True,
    override_event_id: Optional[str] = None,
) -> Dict[str, Any]:
    if override_event_id:
        return get_event_by_id(override_event_id)
    if not enable_shocks or quarter == 1:
        # Keep Q1 clean so players learn baseline mechanics first
        return get_event_by_id("steady_festive_quarter")

    rng = random.Random(seed + quarter * 97)
    weights = [ev["probability"] for ev in MARKET_EVENTS]
    chosen = rng.choices(MARKET_EVENTS, weights=weights, k=1)[0]
    return chosen
