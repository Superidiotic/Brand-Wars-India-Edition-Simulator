"""SQLite persistence + JSON export/import for saving and loading campaigns."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional
from core.models import CampaignState

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "brand_wars.db"


def _ensure_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS campaigns (
                campaign_id TEXT PRIMARY KEY,
                player_brand_id TEXT NOT NULL,
                current_quarter INTEGER NOT NULL,
                completed INTEGER NOT NULL,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                payload_json TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_campaign(campaign: CampaignState) -> None:
    _ensure_db()
    payload = json.dumps(campaign.to_dict())
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO campaigns (campaign_id, player_brand_id, current_quarter, completed, updated_at, payload_json)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, ?)
            ON CONFLICT(campaign_id) DO UPDATE SET
                current_quarter = excluded.current_quarter,
                completed = excluded.completed,
                updated_at = CURRENT_TIMESTAMP,
                payload_json = excluded.payload_json
            """,
            (
                campaign.campaign_id,
                campaign.player_brand_id,
                campaign.current_quarter,
                1 if campaign.completed else 0,
                payload,
            ),
        )
        conn.commit()


def list_campaigns() -> List[Dict[str, Any]]:
    _ensure_db()
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT campaign_id, player_brand_id, current_quarter, completed, updated_at FROM campaigns ORDER BY updated_at DESC"
        ).fetchall()
    return [
        {
            "campaign_id": r[0],
            "player_brand_id": r[1],
            "current_quarter": r[2],
            "completed": bool(r[3]),
            "updated_at": r[4],
        }
        for r in rows
    ]


def load_campaign(campaign_id: str) -> Optional[CampaignState]:
    _ensure_db()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT payload_json FROM campaigns WHERE campaign_id = ?", (campaign_id,)
        ).fetchone()
    if not row:
        return None
    return CampaignState.from_dict(json.loads(row[0]))


def export_campaign_json(campaign: CampaignState) -> str:
    return json.dumps(campaign.to_dict(), indent=2)


def import_campaign_json(raw_json: str) -> CampaignState:
    return CampaignState.from_dict(json.loads(raw_json))
