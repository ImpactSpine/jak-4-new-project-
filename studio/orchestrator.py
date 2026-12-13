from studio.agents import AGENTS
from studio.models import TaskRecord, TaskRequest, TaskStatus


KEYWORDS = {
    "opengoal": ("opengoal", "goal code", "engine", "compiler", "kernel"),
    "environment": ("3d", "model", "mesh", "geometry", "collision", "level", "environment", "texture"),
    "gameplay": ("gameplay", "player", "combat", "weapon", "morph gun", "vehicle", "mission", "boss", "puzzle"),
    "qa": ("test", "qa", "bug", "regression", "crash", "validation", "verify"),
    "git_build": ("git", "branch", "commit", "build", "ci", "pipeline", "repository"),
}


def choose_agent(request: TaskRequest) -> str:
    if request.preferred_agent in AGENTS:
        return request.preferred_agent

    text = f"{request.title} {request.description}".lower()
    scores = {
        agent_id: sum(1 for word in words if word in text)
        for agent_id, words in KEYWORDS.items()
    }
    winner = max(scores, key=scores.get)
    return winner if scores[winner] else "qa"


def create_plan(request: TaskRequest) -> TaskRecord:
    agent_id = choose_agent(request)
    agent = AGENTS[agent_id]

    plan = [
        "Inspect the current branch, working tree and relevant project documentation.",
        f"Define a bounded implementation approach for the {agent.specialty.lower()} scope.",
        "List expected file changes before editing; preserve unrelated user work.",
        "Run only the checks appropriate to the task and record their exact results.",
        "Prepare a task report with limitations, risks and a reviewable change reference.",
    ]
    criteria = [
        "The task stays within its declared scope.",
        "Changes are reviewable and do not modify protected branches directly.",
        "Validation results distinguish passed checks from checks not run.",
        "No proprietary game data, credentials or machine-specific paths are added.",
    ]
    safety = [
        "Planning-only mode: no files are modified and no commands are executed.",
        "No merge, force-push, release, destructive cleanup or OpenGOAL installation changes without human approval.",
        "Tasks involving retail game data or extracted proprietary assets must stop for review.",
    ]
    return TaskRecord(
        title=request.title,
        description=request.description,
        assigned_agent=agent_id,
        status=TaskStatus.PLANNED,
        plan=plan,
        acceptance_criteria=criteria,
        safety_notes=safety,
    )
