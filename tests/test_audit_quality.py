from studio.audit_quality import validate_analysis_result


def make_report(agent_id, content="Report completo."):
    return {"agent_id": agent_id, "agent_name": agent_id, "status": "completed", "content": content, "evidence_files": ["README.md"]}


def make_result(orchestrator_content="Tutti e cinque i report sono stati considerati."):
    return {
        "specialist_reports": [make_report(agent) for agent in ("opengoal", "environment", "gameplay", "qa", "git_build")],
        "orchestrator_report": {"agent_id": "orchestrator", "status": "completed", "content": orchestrator_content},
    }


def test_complete_consistent_analysis_passes_quality_gate():
    result = validate_analysis_result(make_result())
    assert result["quality_gate"]["status"] == "passed"
    assert result["orchestrator_report"]["status"] == "completed"


def test_orchestrator_is_downgraded_when_it_claims_four_reports_missing():
    result = validate_analysis_result(make_result("Non sono stati forniti gli altri quattro report specialistici."))
    assert result["quality_gate"]["status"] == "review_required"
    assert result["orchestrator_report"]["status"] == "review_required"
    assert any("payload contiene tutti e cinque" in issue for issue in result["quality_gate"]["issues"])


def test_missing_specialist_blocks_completed_status():
    result = make_result()
    result["specialist_reports"].pop()
    checked = validate_analysis_result(result)
    assert checked["orchestrator_report"]["status"] == "review_required"
    assert any("mancanti" in issue for issue in checked["quality_gate"]["issues"])


def test_duplicate_specialist_is_reported():
    result = make_result()
    result["specialist_reports"].append(make_report("qa"))
    checked = validate_analysis_result(result)
    assert checked["quality_gate"]["status"] == "review_required"
    assert any("duplicati" in issue for issue in checked["quality_gate"]["issues"])


def test_probable_mid_sentence_truncation_requires_review():
    result = make_result()
    result["specialist_reports"][2]["content"] = "Il sistema di movimento è stato"
    checked = validate_analysis_result(result)
    assert checked["quality_gate"]["status"] == "review_required"
    assert checked["orchestrator_report"]["status"] == "review_required"
    assert any("troncamento" in issue for issue in checked["quality_gate"]["issues"])
