"""매핑 층 회귀 (순수, DB 불필요). Link = OCEL O2O 불변식 포함."""
from collections import Counter

KNOWN_QUALIFIERS = {
    "belongs_to", "contains", "allocated_to", "assigned_to",
    "implements", "blocks", "located_in", "gates",
}


def test_object_type_counts(bundle):
    c = Counter(o.type for o in bundle.objects)
    assert c["SoCProject"] == 5      # Aurora + Nova/Pulse/Titan/Orion
    assert c["Defect"] == 11
    assert c["SpecRequirement"] == 8
    assert c["Milestone"] == 6
    assert c["IPBlock"] == 3  # ISP v3.2·DPU v2·NPU v4 (data에서 창발, 별도 소스 아님)


def test_traceability_backbone(bundle):
    links = {(l.from_id, l.qualifier, l.to_id) for l in bundle.links}
    # 추적성 백본: WorkItem--implements-->Requirement, Requirement--allocated_to-->IP
    assert ("AUR-101", "implements", "REQ-ISP-001") in links
    assert ("REQ-ISP-001", "allocated_to", "ip:isp-v3-2") in links
    # Defect--located_in-->IP, Milestone--gates-->Requirement
    assert ("AUR-118", "located_in", "ip:isp-v3-2") in links
    assert ("AUR-CS", "gates", "REQ-ISP-001") in links
    # blocks 체인(일정 축 근거)
    assert ("AUR-101", "blocks", "AUR-140") in links


def test_link_qualifiers_are_known(bundle):
    for l in bundle.links:
        assert l.qualifier in KNOWN_QUALIFIERS, l.qualifier


def test_provenance_present(bundle):
    assert all(o.source_system for o in bundle.objects)
    assert all(l.source_system for l in bundle.links)


def test_ocel_events_object_centric(bundle):
    acts = Counter(e.activity for e in bundle.events)
    assert acts["defect_found"] == 11         # ip 보유 defect 수 (전 프로젝트)
    assert acts["milestone_gate_review"] == 6
    # 이벤트는 다중 객체 참조(E2O) — 단일 case-id가 아니다
    review = next(e for e in bundle.events if e.activity == "milestone_gate_review"
                  and e.id == "ev:AUR-CS:review")
    quals = {q for _, q in review.e2o}
    assert "subject" in quals and "gated" in quals and "open" in quals
