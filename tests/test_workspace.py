from pathlib import Path

import pytest

from studio import workspace


@pytest.fixture
def isolated_workspace(tmp_path, monkeypatch):
    monkeypatch.setattr(workspace, "WORKSPACE_ROOT", tmp_path.resolve())
    (tmp_path / "README.md").write_text("# Jak 4\n", encoding="utf-8")
    (tmp_path / "studio").mkdir()
    (tmp_path / "studio" / "main.py").write_text("from fastapi import FastAPI\n", encoding="utf-8")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").write_text("secret git internals", encoding="utf-8")
    (tmp_path / ".studio-data").mkdir()
    (tmp_path / ".studio-data" / "tasks.jsonl").write_text("private task data", encoding="utf-8")
    (tmp_path / ".env").write_text("API_KEY=do-not-read", encoding="utf-8")
    (tmp_path / ".env.example").write_text("API_KEY=", encoding="utf-8")
    return tmp_path


def test_lists_only_workspace_files_and_excludes_private_paths(isolated_workspace):
    result = workspace.list_workspace()
    paths = {item["path"] for item in result["entries"]}
    assert "README.md" in paths
    assert "studio/main.py" in paths
    assert ".env.example" in paths
    assert ".env" not in paths
    assert ".git/config" not in paths
    assert ".studio-data/tasks.jsonl" not in paths


def test_cannot_browse_excluded_directory_directly(isolated_workspace):
    with pytest.raises(workspace.WorkspaceError):
        workspace.list_workspace(".git")


def test_reads_utf8_text_file(isolated_workspace):
    result = workspace.read_workspace_file("README.md")
    assert result["content"] == "# Jak 4\n"
    assert result["path"] == "README.md"


def test_rejects_parent_path_traversal(isolated_workspace, tmp_path):
    outside = tmp_path.parent / "outside.txt"
    outside.write_text("outside", encoding="utf-8")
    with pytest.raises(workspace.WorkspaceError):
        workspace.read_workspace_file("../outside.txt")


def test_rejects_absolute_paths(isolated_workspace):
    with pytest.raises(workspace.WorkspaceError):
        workspace.read_workspace_file(str(isolated_workspace / "README.md"))


def test_rejects_secret_files(isolated_workspace):
    with pytest.raises(workspace.WorkspaceError):
        workspace.read_workspace_file(".env")


def test_rejects_binary_or_unknown_extensions(isolated_workspace):
    (isolated_workspace / "asset.bin").write_bytes(b"\\x00\\x01")
    with pytest.raises(workspace.WorkspaceError):
        workspace.read_workspace_file("asset.bin")


def test_rejects_symlinks(isolated_workspace, tmp_path):
    outside = tmp_path.parent / "outside-link-target.txt"
    outside.write_text("outside", encoding="utf-8")
    link = isolated_workspace / "linked.txt"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation is not available in this environment")
    with pytest.raises(workspace.WorkspaceError):
        workspace.read_workspace_file("linked.txt")


def test_repository_analysis_assigns_scoped_evidence(isolated_workspace):
    result = workspace.analyze_workspace()
    assert result["file_count"] >= 2
    assert "orchestrator" in result["agents"]
    assert "qa" in result["agents"]
    assert "studio/main.py" in result["agents"]["orchestrator"]["evidence"]
    assert result["agents"]["opengoal"]["evidence_status"] == "missing"
    assert result["agents"]["opengoal"]["gap_notice"]
    assert "studio/models.py" not in result["agents"]["environment"]["evidence"]
    assert result["coverage"]["specialist_count"] == 5
    assert any("deterministica" in item for item in result["limitations"])


def test_specialist_scopes_use_documentation_areas(isolated_workspace):
    (isolated_workspace / "docs" / "opengoal").mkdir(parents=True)
    (isolated_workspace / "docs" / "opengoal" / "README.md").write_text(
        "# OpenGOAL scope\\n", encoding="utf-8"
    )
    (isolated_workspace / "docs" / "environment").mkdir()
    (isolated_workspace / "docs" / "environment" / "README.md").write_text(
        "# Environment scope\\n", encoding="utf-8"
    )
    (isolated_workspace / "docs" / "gameplay").mkdir()
    (isolated_workspace / "docs" / "gameplay" / "README.md").write_text(
        "# Gameplay scope\\n", encoding="utf-8"
    )
    result = workspace.analyze_workspace()
    assert "docs/opengoal/README.md" in result["agents"]["opengoal"]["evidence"]
    assert "docs/environment/README.md" in result["agents"]["environment"]["evidence"]
    assert "docs/gameplay/README.md" in result["agents"]["gameplay"]["evidence"]



def test_analysis_exposes_file_metadata_and_specialist_inventory(isolated_workspace):
    (isolated_workspace / "docs" / "opengoal").mkdir(parents=True)
    (isolated_workspace / "docs" / "opengoal" / "README.md").write_text(
        "# OpenGOAL scope\n", encoding="utf-8"
    )
    (isolated_workspace / "models").mkdir()
    (isolated_workspace / "models" / "region.glb").write_bytes(b"glTF-binary-placeholder")
    result = workspace.analyze_workspace()
    opengoal = result["agents"]["opengoal"]
    assert opengoal["matched_file_count"] == 1
    assert opengoal["evidence_inventory"][0]["path"] == "docs/opengoal/README.md"
    assert result["file_kinds"]["binary_asset_or_data"] == 1
    assert any("asset" in item.lower() for item in result["limitations"])


def test_reads_safe_repository_dotfiles(isolated_workspace):
    (isolated_workspace / ".gitignore").write_text(".env\n", encoding="utf-8")
    assert workspace.read_workspace_file(".gitignore")["path"] == ".gitignore"
    assert workspace.read_workspace_file(".env.example")["content"] == "API_KEY="
