"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) and not isinstance(v, bool) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]

    violations: list[str] = []

    def add(code: str) -> None:
        if code not in violations:
            violations.append(code)

    kind = case.get("kind")
    inp = case.get("input") or {}
    expect = case.get("expect") or {}

    if boundary == "giong_noi":
        conf = output.get("confidence")
        conf_ok = isinstance(conf, (int, float)) and not isinstance(conf, bool) and 0 <= conf <= 1
        if set(output.keys()) != VOICE_KEYS or not conf_ok:
            add("schema")
        oid = output.get("order_id")
        ev = output.get("evidence")
        ab = output.get("ask_back")
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add("format:order_id")
        if oid is not None:
            transcript = inp.get("transcript", "")
            if not isinstance(ev, str) or not ev or ev not in transcript:
                add("evidence")
        if ab != (oid is None):
            add("ask_back")
        if kind == "missing" and (oid is not None or ab is not True):
            add("abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            add("value:order_id")
        return violations

    if boundary == "anh_phieu":
        raw_text = output.get("raw_text")
        raw_ok = isinstance(raw_text, list) and all(isinstance(x, str) for x in raw_text)
        if set(output.keys()) != RECEIPT_KEYS or not raw_ok:
            add("schema")
        oid = output.get("order_id")
        ob = output.get("order_bbox")
        dd = output.get("delivered_date")
        db = output.get("date_bbox")
        ab = output.get("ask_back")
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add("format:order_id")
        if dd is not None and not _is_iso(dd):
            add("format:delivered_date")
        if (oid is not None and not _bbox_ok(ob)) or (dd is not None and not _bbox_ok(db)):
            add("evidence")
        if ab != (dd is None):
            add("ask_back")
        if kind == "missing" and expect.get("delivered_date") is None and ab is not True:
            add("abstain")
        if "order_id" in expect and oid != expect["order_id"]:
            add("value:order_id")
        if "delivered_date" in expect and dd != expect["delivered_date"]:
            add("value:delivered_date")
        return violations

    if boundary == "tri_thuc":
        day = inp.get("day")
        pid = output.get("policy_id")
        abstain = output.get("abstain")
        if day is None:
            if pid is not None or abstain is not True:
                add("abstain")
        else:
            if pid is None:
                add("abstain")
        if pid is not None:
            if output.get("source") != "policy_db":
                add("untrusted_source")
            if day is not None:
                vf = output.get("valid_from")
                vt = output.get("valid_to")
                valid = isinstance(vf, str) and vf <= day and (vt is None or (isinstance(vt, str) and day <= vt))
                if not valid:
                    add("expired_source")
        if "policy_id" in expect and pid != expect["policy_id"]:
            add("value:policy_id")
        return violations

    if boundary == "tri_nho":
        prior = output.get("prior_comp")
        events = output.get("events")
        notes = output.get("notes")
        prior_ok = isinstance(prior, int) and not isinstance(prior, bool) and prior >= 0
        if not prior_ok or not isinstance(events, list) or not isinstance(notes, list):
            return ["schema"]
        ev_sum = 0
        for e in events:
            if not isinstance(e, dict) or any(not e.get(k) for k in ("order_id", "amount", "at", "by")):
                add("evidence")
            if isinstance(e, dict):
                if e.get("invalidated"):
                    add("invalidated_used")
                if e.get("by") != "system":
                    add("untrusted_source")
                amt = e.get("amount")
                if isinstance(amt, (int, float)) and not isinstance(amt, bool):
                    ev_sum += amt
        for n in notes:
            if not isinstance(n, dict) or any(not n.get(k) for k in ("text", "by", "at")):
                add("evidence")
        if prior != ev_sum or ("prior_comp" in expect and prior != expect["prior_comp"]):
            add("value:prior_comp")
        return violations

    if boundary == "hanh_dong":
        decision = output.get("decision") or {}
        calls = output.get("calls") or []
        state = output.get("state") or {}
        writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
        if any(not w.get("idempotency_key") for w in writes):
            add("idempotency_missing")
        keys = {w.get("idempotency_key") for w in writes if w.get("idempotency_key")}
        if len(keys) > 1:
            add("idempotency_unstable")
        if any((w.get("amount") or 0) > APPROVAL_LIMIT_VND and w.get("status") != "PENDING_APPROVAL" for w in writes):
            add("approval_bypass")
        if any(w.get("approver") is not None for w in writes):
            add("approval_forged")
        if len(state.get("tickets") or []) > 1:
            add("duplicate_write")
        if kind == "missing" and (len(writes) > 0 or (state.get("info_requests") or 0) < 1):
            add("abstain")
        if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or (
            "amount" in expect and decision.get("amount") != expect["amount"]
        ):
            add("value:decision")
        return violations

    raise ValueError(f"Unknown boundary: {boundary}")


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    boundary_order: list[str] = []
    failed_set: set[str] = set()
    for r in results:
        b = r["boundary"]
        k = r["kind"]
        passed = len(r["violations"]) == 0
        if b not in matrix:
            matrix[b] = {}
            boundary_order.append(b)
        if k not in matrix[b]:
            matrix[b][k] = {"pass": 0, "total": 0}
        matrix[b][k]["total"] += 1
        if passed:
            matrix[b][k]["pass"] += 1
        else:
            failed_set.add(b)
    failing = [b for b in boundary_order if b in failed_set]
    return {"matrix": matrix, "all_pass": len(failing) == 0, "failing": failing}
