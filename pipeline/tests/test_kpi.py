"""3/6 실측 축(def·sch·spec) 임계 로직 + posture(worst-child) + 정직표기 (순수, fake store)."""
import pytest

from soc_twin.kpi.axes import axis_board, def_axis, posture, sch_axis, spec_axis


class FakeStore:
    def __init__(self, sev=None, chain=0, blocked=0, churn=0):
        self._sev = sev or {}
        self._chain = chain
        self._blocked = blocked
        self._churn = churn

    def open_defect_severities(self, project_id):
        return self._sev

    def blocking_chain_stats(self, project_id):
        return {"max_chain": self._chain, "blocked_open": self._blocked}

    def post_gate_requirement_churn(self, project_id):
        return self._churn


@pytest.mark.parametrize("sev,expected", [
    ({}, "good"), ({"Major": 3}, "good"), ({"Major": 7}, "warning"),
    ({"Critical": 1}, "warning"), ({"Critical": 2}, "serious"),
    ({"Critical": 3}, "serious"), ({"Critical": 4}, "critical"),
])
def test_def_axis_thresholds(sev, expected):
    assert def_axis(FakeStore(sev=sev), "p")["status"] == expected


@pytest.mark.parametrize("chain,expected", [
    (0, "good"), (1, "warning"), (2, "serious"), (3, "critical"), (5, "critical"),
])
def test_sch_axis_thresholds(chain, expected):
    assert sch_axis(FakeStore(chain=chain), "p")["status"] == expected


@pytest.mark.parametrize("churn,expected", [
    (0, "good"), (1, "warning"), (2, "serious"), (3, "serious"), (4, "critical"),
])
def test_spec_axis_thresholds(churn, expected):
    assert spec_axis(FakeStore(churn=churn), "p")["status"] == expected


def test_axis_board_is_honest():
    # Aurora: def=serious(2 Crit), sch=warning(체인1), spec=good(변경0)
    board = axis_board(FakeStore(sev={"Critical": 2}, chain=1, churn=0), "p")
    assert len(board) == 6
    connected = [a for a in board if a["source"] == "connected"]
    assert {a["axis"] for a in connected} == {"def", "sch", "spec"}
    # cov·reg·ppa는 실측처럼 위장하지 않는다
    assert sum(1 for a in board if a["status"] == "unconnected") == 3


def test_posture_is_worst_child_over_connected():
    board = axis_board(FakeStore(sev={"Critical": 2}, chain=1, churn=0), "p")
    assert posture(board) == "serious"   # def=serious 지배(worst-child)
    # 미연결(cov=unconnected)이 판정을 오염시키지 않는다
    good = axis_board(FakeStore(sev={}, chain=0, churn=0), "p")
    assert posture(good) == "good"
