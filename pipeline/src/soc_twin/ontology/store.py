"""OntologyStore — repository 인터페이스 + PostgreSQL 구현.

하류(매핑·OCEL·KPI·쿼리)는 이 인터페이스에만 의존한다. 사내 전환은 DB URL 교체뿐.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.dialects.postgresql import insert as pg_insert

from .models import Bundle
from .schema import (
    e2o,
    event_attributes,
    events,
    metadata,
    o2o,
    object_attributes,
    objects,
)

# created_at이 없는 객체의 attribute valid_from 기본값 — 결정적이어야 멱등 재적재 시
# (object_id,name,valid_from) PK가 안정되어 속성 중복이 생기지 않는다.
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


class OntologyStore:
    def __init__(self, url: str):
        self.engine = create_engine(url, future=True)

    # ---- schema lifecycle ----------------------------------------------------
    def create_schema(self) -> None:
        metadata.create_all(self.engine)

    def reset(self) -> None:
        metadata.drop_all(self.engine)
        metadata.create_all(self.engine)

    # ---- ingest --------------------------------------------------------------
    def load(self, bundle: Bundle) -> None:
        now = datetime.now(timezone.utc)
        obj_rows, attr_rows = [], []
        for o in bundle.objects:
            obj_rows.append(
                dict(
                    id=o.id,
                    type=o.type,
                    created_at=o.created_at,
                    source_system=o.source_system,
                    source_id=o.source_id,
                )
            )
            vf = o.created_at or _EPOCH
            for name, value in o.attributes.items():
                attr_rows.append(dict(object_id=o.id, name=name, value=value, valid_from=vf))

        link_rows = [
            dict(from_object=l.from_id, to_object=l.to_id, qualifier=l.qualifier, source_system=l.source_system)
            for l in bundle.links
        ]
        ev_rows, eattr_rows, e2o_rows = [], [], []
        for e in bundle.events:
            ev_rows.append(dict(id=e.id, activity=e.activity, ts=e.ts))
            for name, value in e.attributes.items():
                eattr_rows.append(dict(event_id=e.id, name=name, value=value))
            for object_id, qualifier in e.e2o:
                e2o_rows.append(dict(event_id=e.id, object_id=object_id, qualifier=qualifier))

        with self.engine.begin() as conn:
            if obj_rows:
                conn.execute(pg_insert(objects).on_conflict_do_nothing(index_elements=["id"]), obj_rows)
            if attr_rows:
                conn.execute(pg_insert(object_attributes).on_conflict_do_nothing(), attr_rows)
            if link_rows:
                conn.execute(pg_insert(o2o).on_conflict_do_nothing(), link_rows)
            if ev_rows:
                conn.execute(pg_insert(events).on_conflict_do_nothing(index_elements=["id"]), ev_rows)
            if eattr_rows:
                conn.execute(pg_insert(event_attributes).on_conflict_do_nothing(), eattr_rows)
            if e2o_rows:
                conn.execute(pg_insert(e2o).on_conflict_do_nothing(), e2o_rows)

    # ---- queries -------------------------------------------------------------
    def counts(self) -> dict[str, int]:
        with self.engine.connect() as conn:
            return {
                "objects": conn.execute(text("SELECT count(*) FROM objects")).scalar_one(),
                "o2o_links": conn.execute(text("SELECT count(*) FROM o2o")).scalar_one(),
                "events": conn.execute(text("SELECT count(*) FROM events")).scalar_one(),
                "e2o": conn.execute(text("SELECT count(*) FROM e2o")).scalar_one(),
            }

    def counts_by_type(self) -> list[tuple[str, int]]:
        with self.engine.connect() as conn:
            rows = conn.execute(
                text("SELECT type, count(*) c FROM objects GROUP BY type ORDER BY c DESC, type")
            ).all()
        return [(r[0], r[1]) for r in rows]

    def labels(self) -> dict[str, str]:
        with self.engine.connect() as conn:
            rows = conn.execute(
                text("SELECT object_id, value #>> '{}' FROM object_attributes WHERE name='label'")
            ).all()
        return {r[0]: r[1] for r in rows}

    def neighborhood(self, root_id: str, max_depth: int = 2) -> list[dict[str, Any]]:
        """A4 '이웃' — root에서 max_depth 이내로 도달 가능한 객체 사이의 o2o 간선(재귀 CTE)."""
        sql = text(
            """
            WITH RECURSIVE edges_u AS (
                SELECT from_object AS a, to_object AS b FROM o2o
                UNION ALL
                SELECT to_object AS a, from_object AS b FROM o2o
            ),
            reach(id, depth) AS (
                SELECT CAST(:root AS text) AS id, 0 AS depth
                UNION
                SELECT eu.b, r.depth + 1
                FROM reach r JOIN edges_u eu ON eu.a = r.id
                WHERE r.depth < :maxdepth
            )
            SELECT e.from_object, of.type AS from_type, e.qualifier,
                   e.to_object, ot.type AS to_type
            FROM o2o e
            JOIN objects of ON of.id = e.from_object
            JOIN objects ot ON ot.id = e.to_object
            WHERE e.from_object IN (SELECT id FROM reach)
              AND e.to_object   IN (SELECT id FROM reach)
            ORDER BY e.qualifier, e.from_object
            """
        )
        with self.engine.connect() as conn:
            rows = conn.execute(sql, {"root": root_id, "maxdepth": max_depth}).mappings().all()
        return [dict(r) for r in rows]

    def defect_heatmap(self, project_id: str | None = None) -> list[dict[str, Any]]:
        """Defect --located_in--> IPBlock 별 severity 집계. project_id 주면 그 프로젝트 범위."""
        proj_join = (
            "JOIN o2o pb ON pb.from_object = d.id AND pb.qualifier = 'belongs_to' "
            "AND pb.to_object = :proj"
            if project_id else ""
        )
        sql = text(
            f"""
            SELECT ip.id AS ip_id,
                   (sev.value #>> '{{}}') AS severity,
                   count(*) AS n
            FROM o2o l
            JOIN objects d  ON d.id = l.from_object AND d.type = 'Defect'
            {proj_join}
            JOIN objects ip ON ip.id = l.to_object AND ip.type = 'IPBlock'
            LEFT JOIN object_attributes sev ON sev.object_id = d.id AND sev.name = 'severity'
            WHERE l.qualifier = 'located_in'
            GROUP BY ip.id, (sev.value #>> '{{}}')
            ORDER BY ip.id, severity
            """
        )
        params = {"proj": project_id} if project_id else {}
        with self.engine.connect() as conn:
            return [dict(r) for r in conn.execute(sql, params).mappings().all()]

    def open_defect_severities(self, project_id: str) -> dict[str, int]:
        """def축 입력 — 프로젝트의 open(=미완료) Defect severity 카운트."""
        sql = text(
            """
            SELECT (sev.value #>> '{}') AS severity, count(*) AS n
            FROM objects d
            JOIN o2o bl ON bl.from_object = d.id AND bl.qualifier = 'belongs_to' AND bl.to_object = :proj
            LEFT JOIN object_attributes sev ON sev.object_id = d.id AND sev.name = 'severity'
            LEFT JOIN object_attributes st  ON st.object_id  = d.id AND st.name = 'status'
            WHERE d.type = 'Defect'
              AND coalesce(st.value #>> '{}', '') NOT IN ('Done', 'Closed', 'Resolved')
            GROUP BY (sev.value #>> '{}')
            """
        )
        with self.engine.connect() as conn:
            rows = conn.execute(sql, {"proj": project_id}).all()
        return {(r[0] or "Unknown"): r[1] for r in rows}

    def blocking_chain_stats(self, project_id: str) -> dict[str, int]:
        """sch축 입력 — open WorkItem 간 blocks 체인 최장 길이 + blocked_open (재귀 CTE)."""
        sql = text(
            """
            WITH RECURSIVE open_wi AS (
                SELECT d.id
                FROM objects d
                JOIN o2o bl ON bl.from_object = d.id AND bl.qualifier = 'belongs_to'
                            AND bl.to_object = :proj
                LEFT JOIN object_attributes st ON st.object_id = d.id AND st.name = 'status'
                WHERE d.type = 'WorkItem'
                  AND coalesce(st.value #>> '{}', '') NOT IN ('Done', 'Closed', 'Resolved')
            ),
            bedges AS (
                SELECT from_object AS a, to_object AS b FROM o2o
                WHERE qualifier = 'blocks'
                  AND from_object IN (SELECT id FROM open_wi)
                  AND to_object   IN (SELECT id FROM open_wi)
            ),
            chain(node, depth) AS (
                SELECT b, 1 FROM bedges
                UNION ALL
                SELECT e.b, c.depth + 1
                FROM chain c JOIN bedges e ON e.a = c.node
                WHERE c.depth < 50
            )
            SELECT coalesce((SELECT max(depth) FROM chain), 0) AS max_chain,
                   (SELECT count(DISTINCT b) FROM bedges) AS blocked_open
            """
        )
        with self.engine.connect() as conn:
            r = conn.execute(sql, {"proj": project_id}).mappings().one()
        return {"max_chain": r["max_chain"], "blocked_open": r["blocked_open"]}

    def latest_completed_gate_date(self, project_id: str) -> str | None:
        sql = text(
            """
            SELECT max((d.value #>> '{}')) AS dt
            FROM objects m
            JOIN o2o bl ON bl.from_object = m.id AND bl.qualifier = 'belongs_to'
                        AND bl.to_object = :proj
            LEFT JOIN object_attributes st ON st.object_id = m.id AND st.name = 'status'
            LEFT JOIN object_attributes d  ON d.object_id = m.id AND d.name = 'date'
            WHERE m.type = 'Milestone'
              AND coalesce(st.value #>> '{}', '') IN ('Done', 'Closed', 'Resolved')
            """
        )
        with self.engine.connect() as conn:
            return conn.execute(sql, {"proj": project_id}).scalar_one_or_none()

    def post_gate_requirement_churn(self, project_id: str) -> int:
        """spec축 입력 — 마지막 완료 게이트 이후 변경된 SpecRequirement 수(distinct)."""
        baseline = self.latest_completed_gate_date(project_id)
        if baseline is None:
            return 0
        sql = text(
            """
            SELECT count(DISTINCT r.object_id)
            FROM events e
            JOIN e2o r ON r.event_id = e.id AND r.qualifier = 'affected'
            JOIN objects req ON req.id = r.object_id AND req.type = 'SpecRequirement'
            JOIN o2o bl ON bl.from_object = req.id AND bl.qualifier = 'belongs_to'
                        AND bl.to_object = :proj
            WHERE e.activity = 'spec_revised' AND e.ts > CAST(:baseline AS timestamptz)
            """
        )
        with self.engine.connect() as conn:
            return conn.execute(sql, {"proj": project_id, "baseline": baseline}).scalar_one()

    def list_projects(self) -> list[dict[str, Any]]:
        sql = text(
            """
            SELECT o.id,
                   (lbl.value #>> '{}') AS codename,
                   (gate.value #>> '{}') AS gate,
                   (mkt.value #>> '{}') AS market
            FROM objects o
            LEFT JOIN object_attributes lbl  ON lbl.object_id = o.id AND lbl.name = 'label'
            LEFT JOIN object_attributes gate ON gate.object_id = o.id AND gate.name = 'gate'
            LEFT JOIN object_attributes mkt  ON mkt.object_id = o.id AND mkt.name = 'market'
            WHERE o.type = 'SoCProject'
            ORDER BY o.id
            """
        )
        with self.engine.connect() as conn:
            return [dict(r) for r in conn.execute(sql).mappings().all()]

    def sample_requirement(self, project_id: str) -> str | None:
        """프로젝트의 대표 요구 1건 (A4 근거 기본 root)."""
        sql = text(
            """
            SELECT req.id FROM objects req
            JOIN o2o bl ON bl.from_object = req.id AND bl.qualifier = 'belongs_to'
                        AND bl.to_object = :proj
            WHERE req.type = 'SpecRequirement' ORDER BY req.id LIMIT 1
            """
        )
        with self.engine.connect() as conn:
            return conn.execute(sql, {"proj": project_id}).scalar_one_or_none()

    def project_summary(self, project_id: str) -> dict[str, Any] | None:
        for p in self.list_projects():
            if p["id"] == project_id:
                return p
        return None

    def systemic_ip_risks(self, min_projects: int = 2) -> list[dict[str, Any]]:
        """R3 systemic — 공용 IPBlock이 ≥min_projects 프로젝트에서 open Critical/Major defect."""
        sql = text(
            """
            SELECT ip.id AS ip_id,
                   count(DISTINCT proj.to_object) AS project_count,
                   array_agg(DISTINCT proj.to_object) AS projects,
                   bool_or((sev.value #>> '{}') = 'Critical') AS has_critical
            FROM o2o loc
            JOIN objects ip ON ip.id = loc.to_object AND ip.type = 'IPBlock'
            JOIN objects d  ON d.id = loc.from_object AND d.type = 'Defect'
            JOIN o2o proj ON proj.from_object = d.id AND proj.qualifier = 'belongs_to'
            LEFT JOIN object_attributes sev ON sev.object_id = d.id AND sev.name = 'severity'
            LEFT JOIN object_attributes st  ON st.object_id  = d.id AND st.name = 'status'
            WHERE loc.qualifier = 'located_in'
              AND (sev.value #>> '{}') IN ('Critical', 'Major')
              AND coalesce(st.value #>> '{}', '') NOT IN ('Done', 'Closed', 'Resolved')
            GROUP BY ip.id
            HAVING count(DISTINCT proj.to_object) >= :minproj
            ORDER BY project_count DESC, ip.id
            """
        )
        labels = self.labels()
        with self.engine.connect() as conn:
            rows = conn.execute(sql, {"minproj": min_projects}).mappings().all()
        out = []
        for r in rows:
            out.append({
                "ip": r["ip_id"],
                "label": labels.get(r["ip_id"], r["ip_id"]),
                "severity": "critical" if r["has_critical"] else "serious",
                "project_count": r["project_count"],
                "projects": [labels.get(p, p) for p in r["projects"]],
            })
        return out

    # ---- OCEL export sources -------------------------------------------------
    def export_rows(self) -> dict[str, list[dict[str, Any]]]:
        with self.engine.connect() as conn:
            objs = conn.execute(text("SELECT id, type FROM objects ORDER BY id")).mappings().all()
            oattr = conn.execute(
                text("SELECT object_id, name, value, valid_from FROM object_attributes")
            ).mappings().all()
            o2os = conn.execute(text("SELECT from_object, to_object, qualifier FROM o2o")).mappings().all()
            evs = conn.execute(text("SELECT id, activity, ts FROM events ORDER BY ts, id")).mappings().all()
            eattr = conn.execute(text("SELECT event_id, name, value FROM event_attributes")).mappings().all()
            e2os = conn.execute(text("SELECT event_id, object_id, qualifier FROM e2o")).mappings().all()
        return {
            "objects": [dict(r) for r in objs],
            "object_attributes": [dict(r) for r in oattr],
            "o2o": [dict(r) for r in o2os],
            "events": [dict(r) for r in evs],
            "event_attributes": [dict(r) for r in eattr],
            "e2o": [dict(r) for r in e2os],
        }
