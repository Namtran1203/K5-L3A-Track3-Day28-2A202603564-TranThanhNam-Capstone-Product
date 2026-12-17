"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

import math
from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    common = [c for c in before if c in after]
    both_pass = sum(1 for c in common if before[c] and after[c])
    both_fail = sum(1 for c in common if not before[c] and not after[c])
    fixed = sum(1 for c in common if not before[c] and after[c])
    broken = sum(1 for c in common if before[c] and not after[c])
    return {"both_pass": both_pass, "both_fail": both_fail, "fixed": fixed, "broken": broken}


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    n = fixed + broken
    if n == 0:
        return 1.0
    k = min(fixed, broken)
    tail = sum(comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    b, a, f = sha_before.strip(), sha_after.strip(), frozen_sha.strip()
    return bool(f) and b == f and a == f


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    b_cases = before["case_pass_hat_k"]
    a_cases = after["case_pass_hat_k"]
    p = paired_table(b_cases, a_cases)
    mp = round(mcnemar_exact_p(p["fixed"], p["broken"]), 6)
    delta_phk = round(after["pass_hat_k"] - before["pass_hat_k"], 4)
    cb, ca = before["cost_per_solved_vnd"], after["cost_per_solved_vnd"]
    delta_cps = round(ca - cb, 4) if (math.isfinite(ca) and math.isfinite(cb)) else None
    regressed = sorted(c for c in b_cases if c in a_cases and b_cases[c] and not a_cases[c])
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": p,
        "mcnemar_p": mp,
        "delta_pass_hat_k": delta_phk,
        "delta_cost_per_solved_vnd": delta_cps,
        "regressed_cases": regressed,
    }
