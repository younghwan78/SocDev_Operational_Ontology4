"""스토어 통합 (Postgres 필요 — 미가용 시 스킵). 적재·재귀CTE 이웃·히트맵·def축."""
from soc_twin.kpi.axes import def_axis
from soc_twin.ocel.builder import validate_structure
from soc_twin.ocel.export import build_ocel  # noqa: F401 (re-export 확인용)
from soc_twin.pipeline import PROJECT_ID


def test_counts(loaded_store):
    c = loaded_store.counts()
    assert c["objects"] == 56       # 5개 프로젝트
    assert c["o2o_links"] == 118
    assert c["events"] == 63


def test_neighborhood_recursive_cte(loaded_store):
    edges = loaded_store.neighborhood("REQ-ISP-001", 2)
    triples = {(e["from_object"], e["qualifier"], e["to_object"]) for e in edges}
    assert ("REQ-ISP-001", "allocated_to", "ip:isp-v3-2") in triples
    # depth 2로 IP를 거쳐 defect까지 이웃에 들어온다
    assert ("AUR-118", "located_in", "ip:isp-v3-2") in triples


def test_defect_heatmap(loaded_store):
    # 프로젝트 범위(Aurora): ISP v3.2 Critical == 2
    raw = loaded_store.defect_heatmap("proj:aur")
    isp_crit = sum(r["n"] for r in raw if r["ip_id"] == "ip:isp-v3-2" and r["severity"] == "Critical")
    assert isp_crit == 2
    # 글로벌(공용 IP): Aurora 2 + Pulse 1 = 3
    g = loaded_store.defect_heatmap()
    g_crit = sum(r["n"] for r in g if r["ip_id"] == "ip:isp-v3-2" and r["severity"] == "Critical")
    assert g_crit == 3


def test_def_axis_serious(loaded_store):
    a = def_axis(loaded_store, PROJECT_ID)
    assert a["status"] == "serious"  # 2 Critical


def test_sch_axis_warning(loaded_store):
    from soc_twin.kpi.axes import sch_axis
    a = sch_axis(loaded_store, PROJECT_ID)
    assert a["status"] == "warning"  # AUR-101 blocks AUR-140 (open 체인 1)


def test_spec_axis_good(loaded_store):
    from soc_twin.kpi.axes import spec_axis
    a = spec_axis(loaded_store, PROJECT_ID)
    assert a["status"] == "good"  # 마지막 게이트(ES) 이후 요구 변경 0


def test_idempotent_reload(loaded_store):
    from soc_twin.pipeline import build_bundle
    from soc_twin.connectors.synthetic import SyntheticConnector
    loaded_store.load(build_bundle(SyntheticConnector()))  # 재적재
    assert loaded_store.counts()["objects"] == 56          # 객체 중복 없음
    # 속성도 중복 없어야 함(valid_from 결정적) — 아니면 list_projects가 곱해진다
    assert len(loaded_store.list_projects()) == 5


def test_ocel_export_valid(loaded_store):
    from soc_twin.ocel.builder import build_ocel
    ocel = build_ocel(loaded_store.export_rows())
    assert validate_structure(ocel) == []
    assert len(ocel["events"]) == 63
