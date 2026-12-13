from dataclasses import dataclass


@dataclass(frozen=True)
class Agent:
    id: str
    name: str
    specialty: str
    capabilities: tuple[str, ...]
    mode: str = "planning-only"


AGENTS: dict[str, Agent] = {
    "orchestrator": Agent(
        id="orchestrator",
        name="Lead Orchestrator",
        specialty="Project-wide analysis, task decomposition and agent coordination",
        capabilities=("cross-functional task analysis", "dependency planning", "specialist coordination"),
    ),
    "opengoal": Agent(
        id="opengoal",
        name="OpenGOAL Engineer",
        specialty="Engine and GOAL code analysis",
        capabilities=("inspect source", "propose scoped code changes", "document build requirements"),
    ),
    "environment": Agent(
        id="environment",
        name="Environment / 3D Engineer",
        specialty="Original environments, geometry, materials and collision",
        capabilities=("asset pipeline planning", "geometry validation planning", "collision review"),
    ),
    "gameplay": Agent(
        id="gameplay",
        name="Gameplay Engineer",
        specialty="Player systems, combat, weapons, vehicles and missions",
        capabilities=("gameplay task decomposition", "behavior specifications", "acceptance criteria"),
    ),
    "qa": Agent(
        id="qa",
        name="QA / Validation Engineer",
        specialty="Test strategy, regression and reproducibility",
        capabilities=("test planning", "risk review", "reproducible validation criteria"),
    ),
    "git_build": Agent(
        id="git_build",
        name="Git / Build Engineer",
        specialty="Branch hygiene, build automation and CI",
        capabilities=("repository checks", "build pipeline planning", "task report preparation"),
    ),
}


def public_agent(agent: Agent) -> dict:
    return {
        "id": agent.id,
        "name": agent.name,
        "specialty": agent.specialty,
        "mode": agent.mode,
        "capabilities": list(agent.capabilities),
    }
