"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

import re
from datetime import date

from logix.world import DATE_PATTERN


def _is_iso(day) -> bool:
    if not isinstance(day, str) or not re.match(DATE_PATTERN, day):
        return False
    try:
        date.fromisoformat(day)
        return True
    except ValueError:
        return False


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not _is_iso(day):
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    for p in policies:
        if p.get("source") != "policy_db":
            continue
        vf = p.get("valid_from")
        vt = p.get("valid_to")
        if vf is not None and vf <= day and (vt is None or day <= vt):
            return {**p, "abstain": False}
    return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
