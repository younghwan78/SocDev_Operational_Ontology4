"""소스형(source-shaped) 합성 데이터 — Jira REST v3 / Confluence page 모양.

결정적(고정 날짜/키)이라 테스트가 안정적이다. 프로토타입 Aurora(ISP v3.2 · Critical 2건 ·
커버리지/전력 요구 · CS 게이트)를 Jira/Confluence가 실제로 보유할 형태로만 재현한다.
(커버리지/전력 '실측'은 랩 데이터라 여기 없음 — P2에서 합류.)
"""
from __future__ import annotations


def _iso(y: int, m: int, d: int, h: int = 9) -> str:
    return f"{y:04d}-{m:02d}-{d:02d}T{h:02d}:00:00+00:00"


PROJECT = {
    "key": "AUR",
    "codename": "Aurora",
    "node": "N4",
    "market": "Mobile Flagship",
    "gate": "CS",
}

PERSONS = {
    "u_arch": "Aurora Architect",
    "u_verif": "Verif Lead",
    "u_pm": "Project PM",
    "u_isp": "ISP Engineer",
    "u_pwr": "Power Engineer",
}


def _person(account_id: str) -> dict:
    return {"accountId": account_id, "displayName": PERSONS.get(account_id, account_id)}


# ---- Confluence pages (SpecDocument + 구조화 requirement rows) ------------------
def pages() -> list[dict]:
    return [
        {
            "id": "CONF-ISP-8K",
            "type": "page",
            "projectKey": "AUR",
            "title": "ISP 8K Pipeline Spec",
            "version": {"number": 4, "when": _iso(2026, 6, 10)},
            "history": {
                "versions": [
                    {"number": 1, "when": _iso(2026, 2, 3), "changed": []},
                    {"number": 2, "when": _iso(2026, 2, 20), "changed": ["REQ-ISP-001"]},  # pre-ES 정제
                    {"number": 3, "when": _iso(2026, 5, 2), "changed": []},   # post-gate 편집(요구 불변)
                    {"number": 4, "when": _iso(2026, 6, 10), "changed": []},
                ]
            },
            "requirements": [
                {"key": "REQ-ISP-001", "text": "8K60 decode within power budget",
                 "category": "power", "target": "<=1800mW", "allocated_to": "ISP v3.2",
                 "status": "approved"},
                {"key": "REQ-ISP-002", "text": "ISP 8K corner functional coverage >= 95%",
                 "category": "coverage", "target": ">=95%", "allocated_to": "ISP v3.2",
                 "status": "approved"},
                {"key": "REQ-ISP-003", "text": "No Critical defect at CS gate",
                 "category": "quality", "target": "0 Critical", "allocated_to": "ISP v3.2",
                 "status": "approved"},
            ],
            "use_cases": [
                {"key": "UC-8K60", "name": "8K60 capture+decode",
                 "kpi": {"fps": 60, "mW": 1800, "ms": 16}},
            ],
        },
        {
            "id": "CONF-DPU",
            "type": "page",
            "projectKey": "AUR",
            "title": "DPU v2 Display Spec",
            "version": {"number": 2, "when": _iso(2026, 4, 20)},
            "history": {"versions": [
                {"number": 1, "when": _iso(2026, 2, 10), "changed": []},
                {"number": 2, "when": _iso(2026, 4, 20), "changed": []},  # post-gate 편집(요구 불변)
            ]},
            "requirements": [
                {"key": "REQ-DPU-001", "text": "Display latency <= 16ms @ 8K",
                 "category": "latency", "target": "<=16ms", "allocated_to": "DPU v2",
                 "status": "approved"},
            ],
            "use_cases": [],
        },
    ]


# ---- Jira issues (WorkItem / Defect / Milestone) -------------------------------
def _created(key, itype, summary, status, created, reporter, assignee=None, extra=None,
             issuelinks=None, changelog=None):
    fields = {
        "issuetype": {"name": itype},
        "project": {"key": key.split("-")[0]},  # 다중 프로젝트 belongs_to 근거
        "summary": summary,
        "status": {"name": status},
        "created": created,
        "reporter": _person(reporter),
        "assignee": _person(assignee) if assignee else None,
        "issuelinks": issuelinks or [],
    }
    if extra:
        fields.update(extra)
    return {"key": key, "fields": fields, "changelog": {"histories": changelog or []}}


def _link(link_type: str, out_key: str) -> dict:
    return {"type": {"name": link_type}, "outwardIssue": {"key": out_key}}


def _trans(when, author, frm, to) -> dict:
    return {"created": when, "author": _person(author),
            "items": [{"field": "status", "fromString": frm, "toString": to}]}


def issues() -> list[dict]:
    out: list[dict] = []

    # WorkItems implementing requirements (일부는 blocks 체인 = 일정 축 근거)
    out.append(_created(
        "AUR-101", "Story", "Implement 8K ISP pipeline power path", "In Progress",
        _iso(2026, 3, 1), "u_arch", "u_isp",
        issuelinks=[_link("implements", "REQ-ISP-001"), _link("blocks", "AUR-140")],
        changelog=[_trans(_iso(2026, 3, 5), "u_isp", "To Do", "In Progress")],
    ))
    out.append(_created(
        "AUR-102", "Task", "Close ISP 8K corner coverage holes", "In Progress",
        _iso(2026, 3, 8), "u_verif", "u_verif",
        issuelinks=[_link("implements", "REQ-ISP-002")],
        changelog=[_trans(_iso(2026, 3, 10), "u_verif", "To Do", "In Progress")],
    ))
    out.append(_created(
        "AUR-140", "Task", "DVFS operating point tuning for 8K60", "To Do",
        _iso(2026, 4, 2), "u_pwr", "u_pwr",
        issuelinks=[_link("implements", "REQ-ISP-001")],
    ))
    out.append(_created(
        "AUR-150", "Story", "DPU display latency path", "Done",
        _iso(2026, 2, 15), "u_arch", "u_isp",
        issuelinks=[_link("implements", "REQ-DPU-001")],
        changelog=[_trans(_iso(2026, 3, 1), "u_isp", "In Progress", "Done")],
    ))

    # Defects — 2 Critical in ISP v3.2 (프로토타입 Aurora 서사), emulation 단계 유출
    out.append(_created(
        "AUR-118", "Bug", "8K60 intermittent corruption (ISP)", "In Progress",
        _iso(2026, 5, 20), "u_verif", "u_isp",
        extra={"customfield_10032": "Critical", "customfield_10041": "emulation",
               "customfield_10060": "ISP v3.2"},
        changelog=[_trans(_iso(2026, 5, 22), "u_isp", "Open", "In Progress")],
    ))
    out.append(_created(
        "AUR-124", "Bug", "ISP pipeline hang at 8K60 rare path", "Open",
        _iso(2026, 6, 1), "u_verif", "u_isp",
        extra={"customfield_10032": "Critical", "customfield_10041": "emulation",
               "customfield_10060": "ISP v3.2"},
    ))
    out.append(_created(
        "AUR-131", "Bug", "Power rail overshoot at 8K60", "Open",
        _iso(2026, 6, 5), "u_pwr", "u_pwr",
        extra={"customfield_10032": "Major", "customfield_10041": "simulation",
               "customfield_10060": "ISP v3.2"},
    ))
    out.append(_created(
        "AUR-160", "Bug", "DPU minor gamma mismatch", "Done",
        _iso(2026, 4, 1), "u_isp", "u_isp",
        extra={"customfield_10032": "Minor", "customfield_10041": "simulation",
               "customfield_10060": "DPU v2"},
        changelog=[_trans(_iso(2026, 4, 10), "u_isp", "Open", "Done")],
    ))

    # Milestone (CS gate) — gates REQ-ISP-001/002/003
    out.append(_created(
        "AUR-CS", "Milestone", "CS Gate Review", "Open",
        _iso(2026, 1, 10), "u_pm", "u_pm",
        extra={"customfield_10050": "CS", "duedate": "2026-08-01",
               "customfield_10070": ["REQ-ISP-001", "REQ-ISP-002", "REQ-ISP-003"]},
    ))
    out.append(_created(
        "AUR-ES", "Milestone", "ES Gate Review", "Done",
        _iso(2025, 11, 1), "u_pm", "u_pm",
        extra={"customfield_10050": "ES", "duedate": "2026-03-01",
               "customfield_10070": ["REQ-DPU-001"]},
        changelog=[_trans(_iso(2026, 3, 1), "u_pm", "Open", "Done")],
    ))
    return out


# ---- 다중 프로젝트 (포트폴리오 롤업 · systemic 탐지용) --------------------------
# ISP v3.2를 Aurora·Nova·Pulse 3개가 공유 → systemic 승격(프로토타입 SYSTEMIC[] 재현).
# NPU v4는 Titan 단독 → 승격 안 됨(임계 판별 검증).
OTHER_SPECS = [
    {"key": "NOV", "codename": "Nova", "market": "Mobile Flagship", "gate": "ES",
     "req": ("REQ-NOV-1", "ISP 8K power headroom", "power", "<=1900mW", "ISP v3.2"),
     "defects": [("NOV-11", "ISP 8K power overshoot", "Major", "simulation", "ISP v3.2", "Open")]},
    {"key": "PUL", "codename": "Pulse", "market": "IoT / Wearable", "gate": "CS",
     "req": ("REQ-PUL-1", "ISP always-on capture", "quality", "0 Critical", "ISP v3.2"),
     "defects": [("PUL-21", "ISP corruption on wake", "Critical", "emulation", "ISP v3.2", "Open")]},
    {"key": "TIT", "codename": "Titan", "market": "Compute / AI", "gate": "TO",
     "req": ("REQ-TIT-1", "NPU timing closure", "quality", "0 Critical", "NPU v4"),
     "defects": [("TIT-31", "NPU timing violation", "Critical", "simulation", "NPU v4", "Open"),
                 ("TIT-32", "NPU RTL freeze miss", "Critical", "simulation", "NPU v4", "Open"),
                 ("TIT-33", "NPU coverage hole", "Critical", "simulation", "NPU v4", "Open"),
                 ("TIT-34", "NPU power spike", "Critical", "simulation", "NPU v4", "Open")],
     "blocks": ("TIT-40", "TIT-41", "TIT-42")},  # 3-노드 블로킹 체인 → sch 악화
    {"key": "ORI", "codename": "Orion", "market": "Mobile Flagship", "gate": "MP",
     "req": ("REQ-ORI-1", "DPU stable display", "latency", "<=16ms", "DPU v2"),
     "defects": [("ORI-51", "DPU minor tint", "Minor", "simulation", "DPU v2", "Done")]},
]


def _build_project(spec: dict) -> dict:
    key = spec["key"]
    project = {"key": key, "codename": spec["codename"], "node": "N4",
               "market": spec["market"], "gate": spec["gate"]}
    rk, rtext, rcat, rtgt, rip = spec["req"]
    page = {
        "id": f"CONF-{key}", "type": "page", "projectKey": key,
        "title": f"{spec['codename']} Spec", "version": {"number": 1, "when": _iso(2026, 2, 5)},
        "history": {"versions": [{"number": 1, "when": _iso(2026, 2, 5), "changed": []}]},
        "requirements": [{"key": rk, "text": rtext, "category": rcat, "target": rtgt,
                          "allocated_to": rip, "status": "approved"}],
        "use_cases": [],
    }
    issues: list[dict] = []
    # 요구 구현 workitem 1개
    issues.append(_created(f"{key}-1", "Story", f"Implement {rtext}", "In Progress",
                           _iso(2026, 3, 3), "u_arch", "u_isp",
                           issuelinks=[_link("implements", rk)]))
    # 선택적 블로킹 체인 (sch 신호)
    if spec.get("blocks"):
        a, b, c = spec["blocks"]
        issues.append(_created(a, "Task", "Blocking A", "In Progress", _iso(2026, 3, 4), "u_arch", "u_isp",
                               issuelinks=[_link("blocks", b)]))
        issues.append(_created(b, "Task", "Blocking B", "To Do", _iso(2026, 3, 5), "u_arch", "u_isp",
                               issuelinks=[_link("blocks", c)]))
        issues.append(_created(c, "Task", "Blocking C", "To Do", _iso(2026, 3, 6), "u_arch", "u_isp"))
    # defects
    for dk, dsum, sev, stage, ip, dstatus in spec["defects"]:
        issues.append(_created(dk, "Bug", dsum, dstatus, _iso(2026, 5, 15), "u_verif", "u_isp",
                               extra={"customfield_10032": sev, "customfield_10041": stage,
                                      "customfield_10060": ip}))
    # upcoming 게이트 마일스톤
    issues.append(_created(f"{key}-GATE", "Milestone", f"{spec['gate']} Gate Review", "Open",
                           _iso(2026, 1, 10), "u_pm", "u_pm",
                           extra={"customfield_10050": spec["gate"], "duedate": "2026-09-01",
                                  "customfield_10070": [rk]}))
    return {"project": project, "pages": [page], "issues": issues}


def fetch_all() -> dict:
    projects = [PROJECT]
    all_pages = pages()
    all_issues = issues()
    for spec in OTHER_SPECS:
        built = _build_project(spec)
        projects.append(built["project"])
        all_pages.extend(built["pages"])
        all_issues.extend(built["issues"])
    return {"projects": projects, "pages": all_pages, "issues": all_issues}
