"""6축 exit 모델 KPI.

스켈레톤 실측: **def·sch·spec (3/6축)** — Jira/Confluence 소스로 계산 가능한 전부.
cov·reg·ppa는 랩 데이터(P2)라 '소스 미연결'로 정직 표기(대원칙 2). 6축을 다 실측처럼
보이게 만드는 것이 트윈이 거짓말하는 순간. 임계는 프로토타입 VMAP/서사를 반영.
"""
from __future__ import annotations

from typing import Any, Protocol

# 상태 랭크(작을수록 나쁨) — worst-child 롤업용
RANK = {"critical": 0, "serious": 1, "warning": 2, "good": 3}

# axis id -> (라벨, 소스 상태 문구). connected = 실측.
AXES = {
    "def": ("Open Defect", "connected"),
    "sch": ("일정", "connected"),
    "spec": ("Spec 안정성", "connected"),
    "cov": ("기능 커버리지", "P2: 검증 farm (미연결)"),
    "reg": ("Regression", "P2: 회귀 farm (미연결)"),
    "ppa": ("PPA 마진", "P2: 전력/성능 랩 (미연결)"),
}
_CONNECTED = [a for a, (_, s) in AXES.items() if s == "connected"]


class _StoreLike(Protocol):
    def open_defect_severities(self, project_id: str) -> dict[str, int]: ...
    def blocking_chain_stats(self, project_id: str) -> dict[str, int]: ...
    def post_gate_requirement_churn(self, project_id: str) -> int: ...


def _thresh(n: int, warn: int, serious: int, critical: int) -> str:
    if n >= critical:
        return "critical"
    if n >= serious:
        return "serious"
    if n >= warn:
        return "warning"
    return "good"


def def_axis(store: _StoreLike, project_id: str) -> dict[str, Any]:
    sev = store.open_defect_severities(project_id)
    crit, major, minor = sev.get("Critical", 0), sev.get("Major", 0), sev.get("Minor", 0)
    if crit == 0:
        status = "good" if major <= 5 else "warning"
    else:
        status = _thresh(crit, 1, 2, 4)
    return {"axis": "def", "name": AXES["def"][0], "status": status,
            "value": f"{crit} Crit", "detail": f"Critical {crit} · Major {major} · Minor {minor}",
            "source": "connected"}


def sch_axis(store: _StoreLike, project_id: str) -> dict[str, Any]:
    st = store.blocking_chain_stats(project_id)
    mc = st["max_chain"]
    status = _thresh(mc, 1, 2, 3)
    return {"axis": "sch", "name": AXES["sch"][0], "status": status,
            "value": f"체인 {mc}", "detail": f"최장 블로킹 체인 {mc} · 블록된 open {st['blocked_open']}",
            "source": "connected"}


def spec_axis(store: _StoreLike, project_id: str) -> dict[str, Any]:
    n = store.post_gate_requirement_churn(project_id)
    status = _thresh(n, 1, 2, 4)
    return {"axis": "spec", "name": AXES["spec"][0], "status": status,
            "value": f"변경 {n}", "detail": f"마지막 게이트 이후 요구 변경 {n}건",
            "source": "connected"}


def axis_board(store: _StoreLike, project_id: str) -> list[dict[str, Any]]:
    """A1 상황판형 6축 — def·sch·spec 실측, cov·reg·ppa는 '소스 미연결' 정직 표기."""
    board = [def_axis(store, project_id), sch_axis(store, project_id), spec_axis(store, project_id)]
    for aid, (label, src) in AXES.items():
        if aid in _CONNECTED:
            continue
        board.append({"axis": aid, "name": label, "status": "unconnected",
                      "value": "—", "detail": label, "source": src})
    return board


def posture(board: list[dict[str, Any]]) -> str:
    """worst-child — 연결된(실측) 축만으로 판정. 미연결축은 판정에서 제외."""
    connected = [a["status"] for a in board if a["source"] == "connected"]
    if not connected:
        return "unknown"
    return min(connected, key=lambda s: RANK.get(s, 99))
