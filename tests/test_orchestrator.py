from studio.models import TaskRequest
from studio.orchestrator import create_plan, choose_agent


def test_routes_opengoal_task():
    request = TaskRequest(title="OpenGOAL compiler audit", description="Inspect the engine compiler build setup")
    assert choose_agent(request) == "opengoal"


def test_routes_environment_task():
    request = TaskRequest(title="Collision mesh review", description="Review 3D geometry and collision setup")
    assert choose_agent(request) == "environment"


def test_respects_valid_preferred_agent():
    request = TaskRequest(title="General task", description="A bounded task", preferred_agent="gameplay")
    assert choose_agent(request) == "gameplay"


def test_plan_is_explicitly_planning_only():
    task = create_plan(TaskRequest(title="QA test plan", description="Define a smoke test plan"))
    assert task.status.value == "planned"
    assert any("no files are modified" in note for note in task.safety_notes)
