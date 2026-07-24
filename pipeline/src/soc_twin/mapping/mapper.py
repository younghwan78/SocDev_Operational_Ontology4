"""Mapper — 소스(Jira/Confluence 모양) → object/link + OCEL 이벤트. (다중 프로젝트)

설정(field-map)은 회사별 '방언'을, 이 코드는 온톨로지 '의미'를 담당한다.
Link = OCEL O2O(qualifier). Object/Link/Event 모두 provenance(source_system) 보유.
프로젝트 귀속: 이슈=fields.project.key, 페이지=projectKey. IPBlock은 공용(프로젝트 무관, systemic 근거).
"""
from __future__ import annotations

from datetime import datetime, timezone

from ..connectors.base import SourceConnector
from ..ontology.models import Bundle, OntEvent, OntLink, OntObject
from .fieldmap import FieldMap, resolve

JIRA = "jira"
CONF = "confluence"
_OPEN_STATES_EXCLUDED = {"Done", "Closed", "Resolved"}


def _dt(s: str | None) -> datetime | None:
    if not s:
        return None
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _slug(name: str) -> str:
    return name.lower().replace(" ", "-").replace(".", "-")


def _proj_id(key: str) -> str:
    return "proj:" + key.lower()


class Mapper:
    def __init__(self, connector: SourceConnector, field_map: FieldMap):
        self.c = connector
        self.fm = field_map
        self.b = Bundle()
        self._seen: set[str] = set()

    def _add_object(self, obj: OntObject) -> str:
        if obj.id not in self._seen:
            self._seen.add(obj.id)
            self.b.objects.append(obj)
        return obj.id

    def _ensure_ip(self, name: str) -> str:
        oid = "ip:" + _slug(name)
        if oid not in self._seen:
            self._add_object(OntObject(id=oid, type="IPBlock", source_system=CONF,
                                       source_id=name, attributes={"label": name, "name": name}))
        return oid

    def _ensure_person(self, account_id: str, display: str | None = None) -> str:
        oid = "person:" + account_id
        if oid not in self._seen:
            self._add_object(OntObject(id=oid, type="Person", source_system=JIRA,
                                       source_id=account_id,
                                       attributes={"label": display or account_id}))
        return oid

    def _link(self, frm: str, to: str, qual: str, src: str) -> None:
        self.b.links.append(OntLink(from_id=frm, to_id=to, qualifier=qual, source_system=src))

    def run(self) -> Bundle:
        self._map_projects()
        self._map_pages()
        self._map_issues()
        self._map_gate_reviews()
        return self.b

    def _map_projects(self) -> None:
        for p in self.c.fetch_projects():
            self._add_object(OntObject(
                id=_proj_id(p["key"]), type="SoCProject", source_system=CONF, source_id=p["key"],
                attributes={"label": p["codename"], "node": p.get("node"),
                            "market": p.get("market"), "gate": p.get("gate")},
            ))

    def _map_pages(self) -> None:
        for page in self.c.fetch_pages():
            doc_id = page["id"]
            proj = _proj_id(page["projectKey"])
            versions = page.get("history", {}).get("versions", [])
            created = _dt(versions[0]["when"]) if versions else None
            self._add_object(OntObject(
                id=doc_id, type="SpecDocument", source_system=CONF, source_id=doc_id,
                created_at=created,
                attributes={"label": page["title"], "version": page.get("version", {}).get("number")},
            ))
            self._link(doc_id, proj, "belongs_to", CONF)

            for req in page.get("requirements", []):
                rid = req["key"]
                self._add_object(OntObject(
                    id=rid, type="SpecRequirement", source_system=CONF, source_id=rid,
                    created_at=created,
                    attributes={"label": req["text"], "category": req.get("category"),
                                "target": req.get("target"), "status": req.get("status")},
                ))
                self._link(doc_id, rid, "contains", CONF)
                self._link(rid, proj, "belongs_to", CONF)
                if req.get("allocated_to"):
                    ip = self._ensure_ip(req["allocated_to"])
                    self._link(rid, ip, "allocated_to", CONF)
                    self.b.events.append(OntEvent(
                        id=f"ev:{rid}:allocated", activity="requirement_allocated",
                        ts=created or _dt("2026-01-01T00:00:00+00:00"),
                        e2o=[(rid, "subject"), (ip, "target")],
                    ))

            for uc in page.get("use_cases", []):
                ucid = uc["key"]
                self._add_object(OntObject(
                    id=ucid, type="UseCaseScenario", source_system=CONF, source_id=ucid,
                    created_at=created, attributes={"label": uc["name"], "kpi": uc.get("kpi")},
                ))
                self._link(doc_id, ucid, "contains", CONF)
                self._link(ucid, proj, "belongs_to", CONF)

            # spec_revised (v2부터). affected = 그 버전에서 실제 변경된 요구만.
            for v in versions[1:]:
                self.b.events.append(OntEvent(
                    id=f"ev:{doc_id}:rev:{v['number']}", activity="spec_revised",
                    ts=_dt(v["when"]), attributes={"version": v["number"]},
                    e2o=[(doc_id, "subject")] + [(rk, "affected") for rk in v.get("changed", [])],
                ))

    def _map_issues(self) -> None:
        self._milestones: list[dict] = []
        self._open_defects: dict[str, list[str]] = {}
        for issue in self.c.fetch_issues():
            itype = resolve(issue, "fields.issuetype.name")
            otype = self.fm.object_type_for(itype)
            if otype is None:
                continue
            key = issue["key"]
            proj = _proj_id(resolve(issue, "fields.project.key") or key.split("-")[0])
            attrs = self.fm.extract_attributes(otype, issue)
            attrs["label"] = attrs.get("summary", key)
            created = _dt(resolve(issue, "fields.created"))
            self._add_object(OntObject(id=key, type=otype, source_system=JIRA, source_id=key,
                                       created_at=created, attributes=attrs))
            self._link(key, proj, "belongs_to", JIRA)

            reporter = resolve(issue, "fields.reporter.accountId")
            pid = self._ensure_person(reporter, resolve(issue, "fields.reporter.displayName")) if reporter else None
            assignee = resolve(issue, "fields.assignee.accountId")
            if assignee:
                aid = self._ensure_person(assignee, resolve(issue, "fields.assignee.displayName"))
                self._link(key, aid, "assigned_to", JIRA)

            e2o = [(key, "subject")] + ([(pid, "reporter")] if pid else [])
            self.b.events.append(OntEvent(id=f"ev:{key}:created", activity="issue_created",
                                          ts=created, e2o=e2o))

            for lname, lspec in self.fm.links.items():
                if otype not in lspec.get("from_types", []):
                    continue
                for il in resolve(issue, lspec["via"]) or []:
                    if resolve(il, "type.name") == lspec["link_type"]:
                        target = resolve(il, "outwardIssue.key")
                        if target:
                            self._link(key, target, lname, JIRA)

            if otype == "Defect":
                ipname = attrs.get("ip")
                if ipname:
                    ip = self._ensure_ip(ipname)
                    self._link(key, ip, "located_in", JIRA)
                    self.b.events.append(OntEvent(
                        id=f"ev:{key}:found", activity="defect_found", ts=created,
                        attributes={"severity": attrs.get("severity"),
                                    "found_stage": attrs.get("found_stage")},
                        e2o=[(key, "subject"), (ip, "located_in")],
                    ))
                if (attrs.get("status") or "") not in _OPEN_STATES_EXCLUDED:
                    self._open_defects.setdefault(proj, []).append(key)

            if otype == "Milestone":
                for rid in attrs.get("gated", []) or []:
                    self._link(key, rid, "gates", JIRA)
                self._milestones.append({"key": key, "attrs": attrs, "created": created, "proj": proj})

            for i, h in enumerate(resolve(issue, "changelog.histories") or []):
                actor = resolve(h, "author.accountId")
                status_item = next((it for it in h.get("items", []) if it.get("field") == "status"), None)
                if status_item is None:
                    continue
                ev_e2o = [(key, "subject")] + ([(self._ensure_person(actor), "actor")] if actor else [])
                self.b.events.append(OntEvent(
                    id=f"ev:{key}:trans:{i}", activity="issue_transitioned", ts=_dt(h["created"]),
                    attributes={"from": status_item.get("fromString"), "to": status_item.get("toString")},
                    e2o=ev_e2o,
                ))

    def _map_gate_reviews(self) -> None:
        for ms in getattr(self, "_milestones", []):
            key, attrs, proj = ms["key"], ms["attrs"], ms["proj"]
            gated = attrs.get("gated", []) or []
            ts = _dt(attrs.get("date")) or ms["created"]
            e2o = [(key, "subject")] + [(r, "gated") for r in gated]
            e2o += [(d, "open") for d in self._open_defects.get(proj, [])]
            self.b.events.append(OntEvent(
                id=f"ev:{key}:review", activity="milestone_gate_review", ts=ts,
                attributes={"gate": attrs.get("mtype")}, e2o=e2o,
            ))
