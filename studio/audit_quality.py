from __future__ import annotations

import re
from typing import Any

EXPECTED_SPECIALISTS = ("opengoal", "environment", "gameplay", "qa", "git_build")
CONTRADICTION_PATTERNS = (
    r"non sono stati forniti gli altri quattro",
    r"non sono disponibili gli altri quattro report",
    r"mancano gli altri quattro report",
    r"solo un report specialistico",
    r"soltanto un report specialistico",
)


def _possibly_truncated(content: str) -> bool:
    text = content.rstrip()
    if not text:
        return True
    last_line = text.splitlines()[-1].strip()
    if not last_line:
        return True
    if last_line.endswith(("|", ">", ")", "]", "}")):
        return False
    return not bool(re.search(r"[.!?;:]$", last_line))


def validate_analysis_result(result: dict[str, Any]) -> dict[str, Any]:
    """Attach deterministic quality findings; never rewrite model-authored claims."""
    reports = result.get("specialist_reports") or []
    counts: dict[str, int] = {}
    for report in reports:
        agent_id = str(report.get("agent_id", ""))
        counts[agent_id] = counts.get(agent_id, 0) + 1

    issues: list[str] = []
    missing = [agent for agent in EXPECTED_SPECIALISTS if counts.get(agent, 0) == 0]
    duplicates = [agent for agent, count in counts.items() if count > 1]
    unexpected = [agent for agent in counts if agent not in EXPECTED_SPECIALISTS]
    if missing:
        issues.append("Report specialistici mancanti: " + ", ".join(missing) + ".")
    if duplicates:
        issues.append("Report specialistici duplicati: " + ", ".join(duplicates) + ".")
    if unexpected:
        issues.append("Identificativi specialistici inattesi: " + ", ".join(unexpected) + ".")

    truncated: list[str] = []
    failed: list[str] = []
    for report in reports:
        agent_id = str(report.get("agent_id", "sconosciuto"))
        if report.get("status") != "completed":
            failed.append(agent_id)
        if report.get("content_truncated") or report.get("output_incomplete") or _possibly_truncated(str(report.get("content", ""))):
            truncated.append(agent_id)
    if failed:
        issues.append("Report non completati o con stato non valido: " + ", ".join(failed) + ".")
    if truncated:
        issues.append("Possibile troncamento del testo da verificare manualmente: " + ", ".join(sorted(set(truncated))) + ".")

    orchestrator = result.get("orchestrator_report") or {}
    orchestrator_text = str(orchestrator.get("content", ""))
    if orchestrator and orchestrator.get("status") == "completed":
        if missing or duplicates or unexpected or failed or truncated:
            issues.append("Il consolidamento AI è stato declassato: non tutte le evidenze specialistiche superano i controlli di completezza.")
        lowered = orchestrator_text.casefold()
        if len(reports) == len(EXPECTED_SPECIALISTS) and all(counts.get(agent, 0) == 1 for agent in EXPECTED_SPECIALISTS):
            if any(re.search(pattern, lowered) for pattern in CONTRADICTION_PATTERNS):
                issues.append("Il Lead dichiara che mancano report specialistici, ma il payload contiene tutti e cinque i report.")

    quality_status = "passed" if not issues else "review_required"
    result["quality_gate"] = {
        "status": quality_status,
        "expected_specialists": len(EXPECTED_SPECIALISTS),
        "received_specialists": len(reports),
        "unique_specialists": len(counts),
        "issues": issues,
        "limitations": [
            "Il controllo è deterministico e strutturale: non certifica la veridicità tecnica delle affermazioni.",
            "Il possibile troncamento è un indicatore euristico basato sulla chiusura del testo, non una prova certa.",
            "Le contraddizioni semantiche non riconosciute dalle regole automatiche richiedono revisione umana.",
        ],
    }
    if issues and orchestrator.get("status") == "completed":
        orchestrator["status"] = "review_required"
    if orchestrator:
        orchestrator["quality_status"] = quality_status
        orchestrator["quality_issues"] = issues
        result["orchestrator_report"] = orchestrator
    return result
