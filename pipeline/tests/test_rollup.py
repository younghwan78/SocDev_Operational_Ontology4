"""롤업 4원칙 + systemic 탐지 (Postgres 필요 — loaded_store가 게이팅)."""
from soc_twin.kpi.rollup import portfolio_summary


def test_worst_child_not_average(loaded_store):
    pf = portfolio_summary(loaded_store)
    # R1: 포트폴리오 = 최악 자식(Titan critical). 평균이면 serious/warning 근처가 나온다.
    assert pf["posture"] == "critical"
    assert pf["verdict"] == "NO-GO"


def test_attention_routing_worst_first(loaded_store):
    pf = portfolio_summary(loaded_store)
    order = [r["codename"] for r in pf["projects"]]
    assert order[0] == "Titan"           # R4: 최악 프로젝트가 맨 앞
    assert pf["top"]["codename"] == "Titan"
    # 랭킹이 posture 악화 정도로 단조 정렬
    from soc_twin.kpi.axes import RANK
    ranks = [RANK[r["posture"]] for r in pf["projects"]]
    assert ranks == sorted(ranks)


def test_normalized_posture_counts(loaded_store):
    pf = portfolio_summary(loaded_store)
    # R2: GO/주의/조건부/NO-GO 정규화 집계 (5개 프로젝트 합)
    assert sum(pf["counts"].values()) == pf["n_projects"] == 5
    assert pf["counts"]["NO-GO"] == 1     # Titan
    assert pf["counts"]["GO"] == 2        # Nova, Orion


def test_systemic_shared_ip_detected(loaded_store):
    pf = portfolio_summary(loaded_store)
    sysmap = {s["label"]: s for s in pf["systemic"]}
    # R3: ISP v3.2가 3개 프로젝트에서 리스크 → 승격 (프로토타입 SYSTEMIC[] 재현)
    assert "ISP v3.2" in sysmap
    isp = sysmap["ISP v3.2"]
    assert isp["project_count"] == 3
    assert set(isp["projects"]) == {"Aurora", "Nova", "Pulse"}
    assert isp["severity"] == "critical"
    # NPU v4는 Titan 단독 → 승격 안 됨 (임계 판별)
    assert "NPU v4" not in sysmap
