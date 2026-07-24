"""FastAPI read-model 계약. loaded_store 픽스처가 DB 게이팅(미가용 시 스킵)을 담당."""
import pytest


@pytest.fixture(scope="module")
def client(loaded_store):  # loaded_store가 DB 게이팅 + 적재를 담당
    from fastapi.testclient import TestClient
    from soc_twin.api.app import app
    return TestClient(app)


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_projects(client):
    projs = client.get("/projects").json()
    assert any(p["id"] == "proj:aur" and p["codename"] == "Aurora" for p in projs)


def test_board_contract(client):
    r = client.get("/project/proj:aur/board")
    assert r.status_code == 200
    b = r.json()
    # 계약: project · posture · axes[6] · meta
    assert b["project"]["codename"] == "Aurora"
    assert b["posture"] == "serious"                 # worst-child(연결축)
    assert len(b["axes"]) == 6
    assert b["meta"]["connected_axes"] == 3
    by = {a["axis"]: a for a in b["axes"]}
    assert by["def"]["status"] == "serious"
    assert by["sch"]["status"] == "warning"
    assert by["spec"]["status"] == "good"
    assert by["ppa"]["status"] == "unconnected"      # 위장 금지


def test_board_404(client):
    assert client.get("/project/ghost/board").status_code == 404


def test_evidence_neighborhood(client):
    ev = client.get("/project/proj:aur/evidence", params={"root": "REQ-ISP-001"}).json()
    triples = {(e["from_object"], e["qualifier"], e["to_object"]) for e in ev["edges"]}
    assert ("REQ-ISP-001", "allocated_to", "ip:isp-v3-2") in triples
