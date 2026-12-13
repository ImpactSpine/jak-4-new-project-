from studio.models import TaskRequest
from studio.orchestrator import create_plan, choose_agent, choose_agents


def test_routes_opengoal_task():
    request = TaskRequest(title="OpenGOAL compiler audit", description="Inspect the engine compiler build setup")
    assert choose_agent(request) == "opengoal"


def test_routes_environment_task():
    request = TaskRequest(title="Collision mesh review", description="Review 3D geometry and collision setup")
    assert choose_agent(request) == "environment"


def test_respects_valid_preferred_agent():
    request = TaskRequest(title="General task", description="A bounded task", preferred_agent="gameplay")
    assert choose_agent(request) == "gameplay"
    assert choose_agents(request) == ["gameplay"]


def test_project_wide_task_uses_orchestrator_and_specialists():
    request = TaskRequest(
        title="Analisi completa del progetto Jak 4 AI Studio",
        description=(
            "Analizza l'architettura, collega gli agenti a GitHub, definisci "
            "test automatici e pipeline build OpenGOAL."
        ),
    )
    selected = choose_agents(request)
    assert selected[0] == "orchestrator"
    assert "opengoal" in selected
    assert "qa" in selected
    assert "git_build" in selected


def test_cross_functional_plan_has_workstreams_and_reason():
    request = TaskRequest(
        title="AI Studio architecture roadmap",
        description="Coordinate all agents and define a project-wide end-to-end roadmap.",
    )
    task = create_plan(request)
    assert task.assigned_agent == "orchestrator"
    assert task.assigned_agents[0] == "orchestrator"
    assert task.workstreams
    assert task.routing_reason


def test_single_domain_task_does_not_add_orchestrator():
    request = TaskRequest(title="Collision mesh review", description="Review 3D geometry and collision setup")
    assert choose_agents(request) == ["environment"]


def test_unknown_task_falls_back_to_qa():
    request = TaskRequest(title="Organize notes", description="Sort some general notes")
    assert choose_agent(request) == "qa"


def test_plan_is_explicitly_planning_only():
    task = create_plan(TaskRequest(title="QA test plan", description="Define a smoke test plan"))
    assert task.status.value == "planned"
    assert any("Planning-only" in note for note in task.safety_notes)
