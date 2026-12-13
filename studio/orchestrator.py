from studio.agents import AGENTS
from studio.models import TaskRecord, TaskRequest, TaskStatus, TaskWorkstream


GLOBAL_KEYWORDS = (
    "project-wide", "whole project", "entire project", "complete project",
    "architecture", "architectural", "ai studio", "multi-agent", "multi agent",
    "orchestrator", "orchestration", "coordinate", "coordination",
    "roadmap", "end-to-end", "cross-functional", "all agents",
    "analisi completa", "progetto", "architettura", "tutti gli agenti", "coordinare",
)

SPECIALIST_KEYWORDS = {
    "opengoal": (
        "opengoal", "goal code", "engine", "compiler", "kernel", "runtime",
    ),
    "environment": (
        "3d", "model", "mesh", "geometry", "collision", "level design",
        "environment", "texture", "material", "gltf",
    ),
    "gameplay": (
        "gameplay", "player", "combat", "weapon", "morph gun", "vehicle",
        "mission", "boss", "puzzle", "movement",
    ),
    "qa": (
        "test", "tests", "qa", "bug", "regression", "crash", "validation",
        "verify", "verification", "acceptance criteria",
    ),
    "git_build": (
        "git", "github", "branch", "commit", "build", "ci", "pipeline",
        "repository", "pull request", "worktree",
    ),
}

WORKSTREAMS = {
    "opengoal": (
        "Analizzare l'integrazione con OpenGOAL e i relativi vincoli tecnici.",
        ["Mappa dei componenti OpenGOAL coinvolti", "Prerequisiti e rischi tecnici"],
    ),
    "environment": (
        "Definire gli impatti sulla pipeline degli ambienti e degli asset 3D.",
        ["Requisiti della pipeline asset", "Controlli su geometria, materiali e collisioni"],
    ),
    "gameplay": (
        "Definire gli impatti sui sistemi di gameplay e sulle dipendenze condivise.",
        ["Mappa dei sistemi gameplay coinvolti", "Interfacce e criteri comportamentali"],
    ),
    "qa": (
        "Definire verifiche riproducibili e criteri di accettazione indipendenti.",
        ["Piano di test", "Criteri di accettazione e regressione"],
    ),
    "git_build": (
        "Definire il flusso Git, la CI e le verifiche di build in sicurezza.",
        ["Strategia branch/worktree e revisione", "Piano CI/build e report verificabili"],
    ),
}


def _request_text(request: TaskRequest) -> str:
    return f"{request.title} {request.description}".casefold()


def score_specialists(request: TaskRequest) -> dict[str, int]:
    text = _request_text(request)
    return {
        agent_id: sum(1 for phrase in phrases if phrase in text)
        for agent_id, phrases in SPECIALIST_KEYWORDS.items()
    }


def choose_agents(request: TaskRequest) -> list[str]:
    if request.preferred_agent in AGENTS:
        return [request.preferred_agent]

    text = _request_text(request)
    scores = score_specialists(request)
    is_cross_functional = any(phrase in text for phrase in GLOBAL_KEYWORDS)
    is_broad_scope = any(phrase in text for phrase in (
        "complessiv", "architettur", "architecture", "architectural",
        "roadmap", "strategia", "strategy", "overall", "end-to-end",
        "intero progetto", "intera progetto", "whole project", "entire project",
        "all agents", "tutti gli agenti",
    ))

    if is_cross_functional:
        specialists = [
            agent_id for agent_id, score in scores.items()
            if score > 0
        ]
        # Broad architecture/roadmap requests are inherently cross-domain:
        # assign the full specialist team even if incidental wording happens
        # to match only one specialist's keywords.
        if is_broad_scope or not specialists:
            specialists = list(SPECIALIST_KEYWORDS)
        return ["orchestrator", *specialists]

    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    if not ranked or ranked[0][1] == 0:
        return ["qa"]

    highest = ranked[0][1]
    selected = [agent_id for agent_id, score in ranked if score == highest]
    return selected


def choose_agent(request: TaskRequest) -> str:
    """Backward-compatible primary-agent selector."""
    return choose_agents(request)[0]


def create_plan(request: TaskRequest) -> TaskRecord:
    assigned_agents = choose_agents(request)
    primary_agent = assigned_agents[0]
    scores = score_specialists(request)

    if primary_agent == "orchestrator":
        routing_reason = (
            "Richiesta trasversale: il Lead Orchestrator coordina gli specialisti "
            "selezionati in base ai domini rilevati."
        )
    elif request.preferred_agent:
        routing_reason = f"Assegnazione manuale allo specialista {primary_agent}."
    else:
        routing_reason = (
            f"Dominio principale rilevato: {primary_agent} "
            f"(punteggio {scores.get(primary_agent, 0)})."
        )

    workstreams = []
    for agent_id in assigned_agents:
        if agent_id == "orchestrator":
            continue
        objective, deliverables = WORKSTREAMS[agent_id]
        workstreams.append(TaskWorkstream(
            agent_id=agent_id,
            objective=objective,
            deliverables=deliverables,
            depends_on=["orchestrator"] if primary_agent == "orchestrator" else [],
        ))

    plan = [
        "Il Lead Orchestrator interpreta l'obiettivo, delimita lo scope e identifica le dipendenze.",
        f"Coordinare {len(workstreams)} workstream specialistici: "
        + (", ".join(stream.agent_id for stream in workstreams) if workstreams else primary_agent)
        + ".",
        "Ogni specialista produce deliverable e criteri verificabili per il proprio ambito.",
        "Il QA verifica copertura, rischi, dipendenze e criteri di accettazione.",
        "Consolidare i risultati in un piano unico; nessun workstream viene eseguito in modalità planning-only.",
    ]
    criteria = [
        "Ogni workstream ha un responsabile, deliverable e dipendenze esplicite.",
        "Lo scope resta limitato all'obiettivo dichiarato.",
        "I risultati distinguono evidenze disponibili, ipotesi e verifiche non eseguite.",
        "Le modifiche future devono essere isolate, revisionabili e non applicate direttamente a main.",
        "Nessun dato proprietario, credenziale o percorso macchina-specifico viene aggiunto.",
    ]
    safety = [
        "Planning-only: gli agenti non leggono né modificano file e non eseguono comandi.",
        "Nessun accesso LLM, shell, scrittura Git o build OpenGOAL è abilitato in questa fase.",
        "Merge, force-push, release, pulizie distruttive e modifiche all'installazione OpenGOAL richiedono approvazione umana.",
        "Le attività che coinvolgono dati retail o asset proprietari devono fermarsi per revisione.",
    ]
    return TaskRecord(
        title=request.title,
        description=request.description,
        assigned_agent=primary_agent,
        assigned_agents=assigned_agents,
        routing_reason=routing_reason,
        workstreams=workstreams,
        status=TaskStatus.PLANNED,
        plan=plan,
        acceptance_criteria=criteria,
        safety_notes=safety,
    )
