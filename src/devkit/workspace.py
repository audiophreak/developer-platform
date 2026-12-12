"""Managed project workspaces (`devkit new --workspace`).

A project workspace is a directory that holds one application's Git repository in `repo/` and, beside it, the
project's non-versioned material: `private/`, `state/`, `artifacts/` and `cache/`, each created by the person (or
their tooling) only when it has a purpose. devkit creates exactly two directories, `OUTPUT_DIR/NAME/` and
`OUTPUT_DIR/NAME/repo/`, and generates the application into `repo/`. Everything that works on an existing project
(`upgrade`, `status`, `native add`) takes the repository, `OUTPUT_DIR/NAME/repo`, exactly as for a legacy project.

The CLI's default stays the legacy layout (`OUTPUT_DIR/NAME/` is the repository); the workspace layout is opt-in.
"""

from __future__ import annotations

import os
from pathlib import Path

from .errors import OperationError

REPO_DIR = "repo"
SIBLINGS = ("private", "state", "artifacts", "cache")  # documented, never created by devkit
_PROJECT_MARKERS = (".git", ".copier-answers.yml")


def _enclosing_project(directory: Path) -> Path | None:
    """The nearest directory at or above `directory` that is a repository, a generated project, or a workspace."""
    for candidate in (directory, *directory.parents):
        if any(os.path.lexists(candidate / marker) for marker in _PROJECT_MARKERS):
            return candidate
        repo = candidate / REPO_DIR
        if any(os.path.lexists(repo / marker) for marker in _PROJECT_MARKERS):
            return candidate
    return None


def resolve_workspace(name: str, output_dir: Path) -> tuple[Path, Path]:
    """(workspace, repository) for `name` in `output_dir`, refusing anything that could overwrite or nest.

    `name` must already be a validated single path segment. The output directory must exist; it may be on any
    volume and its path may contain spaces. Symlinks in the output directory's own path are resolved first, so
    the checks apply to the real location. Nothing is created here.
    """
    output_dir = Path(output_dir).expanduser()
    if not output_dir.is_dir():
        raise OperationError(f"Output directory does not exist: {output_dir}")
    real = output_dir.resolve()
    workspace = real / name
    if os.path.lexists(workspace):
        raise OperationError(
            f"Destination already exists: {workspace}. Refusing to overwrite it or to generate into it; "
            "choose another name or --output-dir."
        )
    enclosing = _enclosing_project(real)
    if enclosing is not None:
        raise OperationError(
            f"{real} is inside an existing repository, generated project or project workspace ({enclosing}). "
            "A project workspace must not be nested in another project: choose an output directory outside it."
        )
    return workspace, workspace / REPO_DIR


def create_workspace(workspace: Path) -> None:
    """Create the workspace directory itself (one level, never its parents); refuse if it appeared meanwhile."""
    try:
        os.mkdir(workspace)
    except FileExistsError as exc:
        raise OperationError(f"Destination already exists: {workspace}. Refusing to overwrite it.") from exc
    except OSError as exc:
        raise OperationError(f"Cannot create the project workspace {workspace}: {exc.strerror or exc}.") from exc


def release_empty_workspace(workspace: Path) -> bool:
    """After a failed run, remove the workspace directory this run created, but only if it is empty.

    `os.rmdir` cannot remove a directory with anything in it, so partial output (for example a staging directory
    kept for inspection) and anything another process put there are always preserved. True if it was removed.
    """
    try:
        os.rmdir(workspace)
    except OSError:
        return False
    return True


def repository_hint(path: Path) -> str:
    """A pointer to `PATH/repo` when `path` is a project workspace instead of the repository a command needs."""
    candidate = Path(path).expanduser() / REPO_DIR
    if (candidate / ".copier-answers.yml").is_file():
        return f" {path} looks like a project workspace; pass its application repository instead: {candidate}"
    return ""
