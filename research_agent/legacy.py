"""Optional native PD-RW-Agent context bridge, not an execution authority."""
from pathlib import Path


def read_context(project_id, approved_root, project_map, workflow_root):
    """Use the installed native reader after matching the operator-approved root.

    Call only when the host has already authorized the registered project read.
    Prefer native MCP compact resume where available; this is a fallback.
    The registry and source paths must be host-controlled and stable during the call.
    """
    from pdrw_agent import __version__
    from pdrw_agent.config import Settings
    from pdrw_agent.projects import get_project_context

    expected = Path(approved_root).expanduser().resolve(strict=True)
    settings = Settings.load(project_map=str(project_map), workflow_root=str(workflow_root))
    actual, _ = settings.project(project_id)
    if actual != expected:
        raise ValueError("registered project root differs from operator-approved root")
    result = get_project_context(settings, project_id)
    if result.get("project_root") != str(expected) or result.get("project_id") != project_id:
        raise ValueError("native context identity changed or is incomplete")
    if result.get("status") == "IDENTITY_CONFLICT":
        raise ValueError("native project identity conflict")
    return {"source": "pdrw_agent.projects.get_project_context", "native_version": __version__,
            "context": result, "authorization_verified": False,
            "scientific_validity_verified": False, "execution_authorized": False}
