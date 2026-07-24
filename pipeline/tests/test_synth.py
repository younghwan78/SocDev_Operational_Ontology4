"""합성이 '소스 모양'인지 — 온톨로지 모양이면 매핑 층이 검증되지 않는다(대원칙 1)."""
from soc_twin.synth import generators


def test_issues_are_jira_shaped():
    for issue in generators.issues():
        assert "key" in issue and "fields" in issue
        assert "issuetype" in issue["fields"] and "name" in issue["fields"]["issuetype"]
        # 온톨로지 타입이 소스에 새어들면 안 된다
        assert "type" not in issue
        assert issue["fields"]["issuetype"]["name"] in {"Story", "Task", "Bug", "Milestone"}


def test_defect_carries_company_custom_fields():
    bugs = [i for i in generators.issues() if i["fields"]["issuetype"]["name"] == "Bug"]
    assert bugs
    for b in bugs:
        # severity/found_stage/ip는 회사별 custom field(방언) — Phase 0 감사 대상
        assert "customfield_10032" in b["fields"]
        assert "customfield_10041" in b["fields"]


def test_pages_are_confluence_shaped():
    for p in generators.pages():
        assert "id" in p and "version" in p and "history" in p
        for req in p.get("requirements", []):
            assert {"key", "text", "allocated_to"} <= set(req)
