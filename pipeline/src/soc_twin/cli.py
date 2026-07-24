"""soc-twin CLI — run(합성→매핑→적재→OCEL) · report(검증 쿼리)."""
from __future__ import annotations

import click

from .config import settings
from .kpi.axes import axis_board
from .ocel.export import export_ocel, try_pm4py_summary, validate_structure
from .ontology.store import OntologyStore
from .pipeline import DEFAULT_FIELD_MAP, PROJECT_ID, ingest
from .queries import defect_heatmap, traceability

OCEL_OUT = "out/ocel.json"
_ICON = {"good": "🟢", "warning": "🟡", "serious": "🟠", "critical": "🔴", "unconnected": "⚪"}


def _store() -> OntologyStore:
    return OntologyStore(settings.database_url)


@click.group()
def main() -> None:
    """SoC 개발 Operational Ontology — 데이터 파이프라인 스켈레톤(Direction A, 합성)."""


@main.command()
@click.option("--field-map", default=DEFAULT_FIELD_MAP, show_default=True)
@click.option("--reset/--no-reset", default=False, show_default=True,
              help="적재 전 스키마 초기화(dev). 기본은 alembic 스키마 존중 + 멱등 적재")
def run(field_map: str, reset: bool) -> None:
    """합성 소스 → 매핑 → Postgres 적재 → OCEL 2.0 export."""
    store = _store()
    bundle = ingest(store, field_map_path=field_map, reset=reset)
    c = store.counts()
    click.echo(f"적재 완료: objects={c['objects']} o2o={c['o2o_links']} "
               f"events={c['events']} e2o={c['e2o']}")
    ocel = export_ocel(store, OCEL_OUT)
    problems = validate_structure(ocel)
    click.echo(f"OCEL export → {OCEL_OUT} "
               f"(objects={len(ocel['objects'])} events={len(ocel['events'])}) "
               + ("✓ 구조 검증 통과" if not problems else f"✗ {problems}"))
    summ = try_pm4py_summary(OCEL_OUT)
    if summ:
        click.echo(f"  {summ}")


@main.command()
@click.option("--root", default="REQ-ISP-001", show_default=True, help="추적성 이웃 root 객체")
@click.option("--depth", default=2, show_default=True)
def report(root: str, depth: int) -> None:
    """검증 쿼리 — 객체 인벤토리 · def축 · defect 히트맵 · 추적성 이웃."""
    store = _store()

    click.echo("── 객체 인벤토리 (온톨로지 커버리지) ──")
    for t, n in store.counts_by_type():
        click.echo(f"  {t:<16} {n}")

    click.echo("\n── 6축 게이트 신호 (def·sch·spec=실측, cov·reg·ppa=소스 미연결 정직표기) ──")
    for a in axis_board(store, PROJECT_ID):
        click.echo(f"  {_ICON.get(a['status'],'?')} {a['axis']:<5} {a['status']:<11} "
                   f"{a['value']:<8} {a['detail']}")

    click.echo("\n── Defect 히트맵 (IPBlock별 severity) ──")
    for r in defect_heatmap(store):
        click.echo(f"  {r['label']:<12} Crit={r['Critical']} Major={r['Major']} Minor={r['Minor']}")

    click.echo(f"\n── 추적성 이웃 (A4): {root} depth={depth} ──")
    tr = traceability(store, root, depth)
    lab = tr["labels"]
    click.echo(f"  root: {root} — {tr['root_label']}")
    for e in tr["edges"]:
        fl = lab.get(e["from_object"], e["from_object"])
        tl = lab.get(e["to_object"], e["to_object"])
        click.echo(f"    [{e['from_type']}] {fl}  --{e['qualifier']}-->  [{e['to_type']}] {tl}")


@main.command()
@click.option("--host", default="127.0.0.1", show_default=True)
@click.option("--port", default=8099, show_default=True)
def serve(host: str, port: int) -> None:
    """FastAPI read-model 서버 (read-only A0~A2/A4). 프론트가 이 API를 소비."""
    import uvicorn
    uvicorn.run("soc_twin.api.app:app", host=host, port=port, reload=False)


if __name__ == "__main__":
    main()
