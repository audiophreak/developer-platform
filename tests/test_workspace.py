"""`devkit new --workspace`: the managed project-workspace layout.

OUTPUT_DIR/NAME is the project workspace and the application is generated into OUTPUT_DIR/NAME/repo, the only Git
repository in it. devkit creates exactly those two directories, never a sibling (private/, state/, artifacts/,
cache/). The legacy layout stays the default and is covered unchanged by test_generate.py and test_cli.py. After every
refusal nothing may have been created.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from conftest import PLATFORM_ROOT, make_native_repo, make_remote, make_template_repo, make_versioned_template, release, run_git
from devkit import cli
from devkit.errors import OperationError, UsageError
from devkit.generate import NewRequest, generate_project
from devkit.upgrade import UpgradeRequest, read_answers, upgrade_project
from devkit.workspace import REPO_DIR, SIBLINGS, release_empty_workspace, repository_hint, resolve_workspace


def entries(directory: Path) -> list[str]:
    return sorted(p.name for p in directory.iterdir())


@pytest.fixture()
def template(tmp_path: Path) -> str:
    return str(make_template_repo(tmp_path / "tpl", ("v0.1.0",)))


@pytest.fixture()
def out(tmp_path: Path) -> Path:
    directory = tmp_path / "out"
    directory.mkdir()
    return directory


# ------------------------------------------------------------------ generation


def test_the_application_goes_to_repo_inside_a_new_workspace_and_nothing_else_is_created(template: str, out: Path) -> None:
    result = generate_project(NewRequest("ws-app", output_dir=out, template=template, workspace=True))
    workspace = out / "ws-app"
    assert result.workspace == workspace.resolve() and result.destination == workspace.resolve() / REPO_DIR
    assert entries(out) == ["ws-app"] and entries(workspace) == [REPO_DIR]  # no sibling directory is created
    repo = workspace / REPO_DIR
    assert (repo / ".copier-answers.yml").is_file() and "# ws-app" in (repo / "README.md").read_text()
    assert not (workspace / ".copier-answers.yml").exists()  # answers and provenance stay inside the repository
    assert not any((workspace / name).exists() for name in SIBLINGS)
    assert not (repo / ".git").exists() and not (workspace / ".git").exists()  # devkit runs no git


def test_the_legacy_layout_is_still_the_default(template: str, out: Path) -> None:
    result = generate_project(NewRequest("legacy-app", output_dir=out, template=template))
    assert result.workspace is None and result.destination == out.resolve() / "legacy-app"
    assert (out / "legacy-app" / ".copier-answers.yml").is_file() and not (out / "legacy-app" / REPO_DIR).exists()


def test_a_dry_run_names_both_paths_and_creates_nothing(template: str, out: Path, capsys) -> None:
    code = cli.main(["new", "dry-ws", "--workspace", "--dry-run", "--template", template, "--output-dir", str(out)])
    text = capsys.readouterr().out
    assert code == 0 and entries(out) == []
    assert f"Would create: {out.resolve() / 'dry-ws' / REPO_DIR}" in text
    assert f"Project workspace: {out.resolve() / 'dry-ws'}" in text


def test_the_cli_points_git_and_every_later_command_at_repo(template: str, out: Path, capsys) -> None:
    assert cli.main(["new", "cli-ws", "--workspace", "--template", template, "--output-dir", str(out)]) == 0
    text = capsys.readouterr().out
    repo = out.resolve() / "cli-ws" / REPO_DIR
    assert f"Application repository: {repo}" in text
    assert f"  cd {repo}\n  git init && git add -A" in text  # git is initialised in repo/, not in the workspace
    assert "upgrade, status, native add" in text and "private/, state/, artifacts/, cache/" in text


def test_paths_with_spaces_work_and_are_quoted_in_the_instructions(template: str, tmp_path: Path, capsys) -> None:
    out = tmp_path / "My Projects" / "Client Work"
    out.mkdir(parents=True)
    assert cli.main(["new", "spaced", "--workspace", "--template", template, "--output-dir", str(out)]) == 0
    repo = out.resolve() / "spaced" / REPO_DIR
    assert (repo / ".copier-answers.yml").is_file()
    assert f"  cd '{repo}'\n" in capsys.readouterr().out


def test_an_output_directory_reached_through_a_symlink_is_used_at_its_real_location(template: str, tmp_path: Path) -> None:
    """An explicitly chosen location such as an external volume may be a symlink; the checks apply to its target."""
    volume = tmp_path / "Volumes" / "External Disk"
    volume.mkdir(parents=True)
    link = tmp_path / "ext"
    link.symlink_to(volume, target_is_directory=True)
    result = generate_project(NewRequest("on-volume", output_dir=link, template=template, workspace=True))
    assert result.destination == volume.resolve() / "on-volume" / REPO_DIR and (result.destination / "README.md").is_file()


# ------------------------------------------------------------------ refusals


@pytest.mark.parametrize("kind", ["directory", "empty directory", "file", "symlink", "dangling symlink"])
def test_an_existing_workspace_path_of_any_kind_is_refused(template: str, out: Path, tmp_path: Path, kind: str) -> None:
    target = out / "taken"
    if kind == "directory":
        target.mkdir()
        (target / "private").mkdir()
        (target / "private" / "data.csv").write_text("keep me\n")
    elif kind == "empty directory":
        target.mkdir()
    elif kind == "file":
        target.write_text("keep me\n")
    elif kind == "symlink":
        elsewhere = tmp_path / "elsewhere"
        elsewhere.mkdir()
        target.symlink_to(elsewhere, target_is_directory=True)
    else:
        target.symlink_to(tmp_path / "missing", target_is_directory=True)
    before = sorted(str(p.relative_to(out)) for p in out.rglob("*"))
    with pytest.raises(OperationError, match="already exists"):
        generate_project(NewRequest("taken", output_dir=out, template=template, workspace=True))
    assert sorted(str(p.relative_to(out)) for p in out.rglob("*")) == before
    if kind == "symlink":
        assert entries(tmp_path / "elsewhere") == []  # nothing was written through the link


@pytest.mark.parametrize("name", ["../escape", "a/b", "..", ".", "/abs", "-flag", ".hidden", "with space"])
def test_names_that_are_not_one_safe_path_segment_are_refused_before_anything_is_touched(template: str, out: Path, name: str) -> None:
    with pytest.raises(UsageError, match="Invalid name"):
        generate_project(NewRequest(name, output_dir=out, template=template, workspace=True))
    assert entries(out) == [] and not (out.parent / "escape").exists()


def test_a_missing_output_directory_is_refused_and_not_created(template: str, out: Path) -> None:
    with pytest.raises(OperationError, match="does not exist"):
        generate_project(NewRequest("app", output_dir=out / "nope", template=template, workspace=True))
    assert entries(out) == []


@pytest.mark.parametrize("marker", ["git repository", "generated project", "project workspace"])
def test_a_workspace_is_never_nested_inside_another_project(template: str, out: Path, marker: str) -> None:
    holder = out / "existing"
    if marker == "git repository":
        holder.mkdir()
        run_git(holder, "init", "-q")
    elif marker == "generated project":
        holder.mkdir()
        (holder / ".copier-answers.yml").write_text("_commit: v0.1.0\n")
    else:
        (holder / REPO_DIR).mkdir(parents=True)
        (holder / REPO_DIR / ".copier-answers.yml").write_text("_commit: v0.1.0\n")
    inner = holder / "deeper"
    inner.mkdir()
    with pytest.raises(OperationError, match="must not be nested"):
        generate_project(NewRequest("nested", output_dir=inner, template=template, workspace=True))
    assert entries(inner) == []


def test_a_symlinked_output_directory_that_leads_into_a_repository_is_refused(template: str, out: Path, tmp_path: Path) -> None:
    repository = tmp_path / "some-repo"
    (repository / "sub").mkdir(parents=True)
    run_git(repository, "init", "-q")
    link = out / "innocent"
    link.symlink_to(repository / "sub", target_is_directory=True)
    with pytest.raises(OperationError, match="must not be nested"):
        generate_project(NewRequest("escape", output_dir=link, template=template, workspace=True))
    assert entries(repository / "sub") == []


def test_a_workspace_inside_the_platform_checkout_is_refused(template: str) -> None:
    with pytest.raises(OperationError, match="inside"):
        generate_project(NewRequest("inner-ws", output_dir=PLATFORM_ROOT / "docs", template=template, workspace=True))
    assert not (PLATFORM_ROOT / "docs" / "inner-ws").exists()


def test_a_workspace_inside_the_local_template_checkout_is_refused(tmp_path: Path) -> None:
    template = make_template_repo(tmp_path / "standalone-template", ("v0.1.0",))
    # The template checkout is itself a git repository, so the nesting rule refuses first; either way nothing is made.
    with pytest.raises(OperationError, match="inside"):
        generate_project(NewRequest("in-tpl", output_dir=template / "template", template=str(template), workspace=True))
    assert not (template / "template" / "in-tpl").exists()


# ------------------------------------------------------------------ failure handling


def test_a_failed_generation_leaves_no_workspace_behind(tmp_path: Path, point_profile_at) -> None:
    repo = make_template_repo(tmp_path / "tpl", ("v0.1.0",))
    release(repo, "v0.1.1", **{"broken.txt.jinja": "{% endfor %}"})  # template syntax error
    point_profile_at(str(repo))
    out = tmp_path / "out"
    out.mkdir()
    with pytest.raises(OperationError, match="failed"):
        generate_project(NewRequest("fail-ws", output_dir=out, workspace=True))
    assert entries(out) == []  # Copier removed repo/, devkit removed the then-empty workspace it had created


def test_releasing_a_workspace_never_removes_content(tmp_path: Path) -> None:
    workspace = tmp_path / "ws"
    (workspace / "private").mkdir(parents=True)
    (workspace / "private" / "data.csv").write_text("keep me\n")
    assert release_empty_workspace(workspace) is False
    assert (workspace / "private" / "data.csv").read_text() == "keep me\n"
    empty = tmp_path / "empty"
    empty.mkdir()
    assert release_empty_workspace(empty) is True and not empty.exists()


def test_resolving_creates_nothing(out: Path) -> None:
    workspace, repo = resolve_workspace("plan-only", out)
    assert (workspace, repo) == (out.resolve() / "plan-only", out.resolve() / "plan-only" / REPO_DIR)
    assert entries(out) == []


# ------------------------------------------------------------------ native iOS: one repository, two layers


CHOICES = ("--set", "database=postgres")


@pytest.fixture()
def world(tmp_path, point_layers_at):
    web = make_versioned_template(tmp_path / "work" / "web-core-template", through_native=True)
    web_remote = make_remote(web, tmp_path / "remote" / "web-core-template.git")
    native = make_native_repo(tmp_path / "work" / "native-ios-template")
    native_remote = make_remote(native, tmp_path / "remote" / "native-ios-template.git")
    point_layers_at(str(web_remote), str(native_remote))
    out = tmp_path / "out"
    out.mkdir()
    return out


def test_native_ios_puts_both_layers_in_the_one_repository(world: Path, capsys) -> None:
    out = world
    assert cli.main(["new", "nat-ws", "--workspace", "--profile", "native-ios", *CHOICES, "--output-dir", str(out)]) == 0
    workspace, repo = out / "nat-ws", out / "nat-ws" / REPO_DIR
    assert entries(workspace) == [REPO_DIR]  # the staging directory was renamed into place
    assert (repo / ".copier-answers.yml").is_file() and (repo / ".copier-answers.ios.yml").is_file()
    assert (repo / "ios/App.xcodeproj/project.pbxproj").is_file()
    assert not (repo / "ios" / ".git").exists() and not (repo / "ios" / REPO_DIR).exists()  # no second repository or root
    assert "Native iOS layer" in capsys.readouterr().out


def test_full_stack_in_a_workspace(world: Path) -> None:
    out = world
    assert cli.main(["new", "fs-ws", "--workspace", "--profile", "full-stack", *CHOICES, "--output-dir", str(out)]) == 0
    repo = out / "fs-ws" / REPO_DIR
    recorded = read_answers((repo / ".copier-answers.yml").read_text())
    assert (recorded["auth"], recorded["database"]) == ("true", "postgres") and entries(out / "fs-ws") == [REPO_DIR]


def test_a_native_failure_keeps_the_staging_directory_inside_the_workspace_for_inspection(world: Path, capsys) -> None:
    out = world
    code = cli.main(["new", "half-ws", "--workspace", "--profile", "native-ios", *CHOICES, "--native-set", "bundle_identifier=not valid", "--output-dir", str(out)])
    assert code == 2
    err = capsys.readouterr().err
    workspace = out / "half-ws"
    partial = workspace / ".half-ws.devkit-partial"
    assert partial.is_dir() and (partial / ".copier-answers.yml").is_file() and str(partial.resolve()) in err
    assert not (workspace / REPO_DIR).exists()  # never moved into place, never deleted
    assert cli.main(["new", "half-ws", "--workspace", "--profile", "native-ios", *CHOICES, "--output-dir", str(out)]) == 1
    assert "already exists" in capsys.readouterr().err and partial.is_dir()


def test_a_native_dry_run_creates_nothing(world: Path) -> None:
    out = world
    assert cli.main(["new", "dry-nat", "--workspace", "--profile", "native-ios", *CHOICES, "--dry-run", "--output-dir", str(out)]) == 0
    assert entries(out) == []


# ------------------------------------------------------------------ existing-project commands take repo/


def test_upgrade_status_and_native_add_work_on_repo_and_point_from_the_workspace_to_it(world: Path, capsys) -> None:
    out = world
    assert cli.main(["new", "up-ws", "--workspace", "--profile", "full-stack", *CHOICES, "--template-ref", "v0.7.0", "--output-dir", str(out)]) == 0
    workspace, repo = out / "up-ws", out / "up-ws" / REPO_DIR
    run_git(repo, "init", "-q", "-b", "main")
    run_git(repo, "add", "-A")
    run_git(repo, "commit", "-q", "-m", "initial")
    (workspace / "artifacts").mkdir()  # the person's own sibling material is not part of the repository
    (workspace / "artifacts" / "run.log").write_text("log\n")
    capsys.readouterr()

    for argv in (["status", str(workspace)], ["upgrade", str(workspace), "--dry-run"], ["native", "add", str(workspace), "--dry-run"]):
        assert cli.main(argv) == 1
        assert f"pass its application repository instead: {workspace / REPO_DIR}" in capsys.readouterr().err

    assert cli.main(["status", str(repo)]) == 0
    result = upgrade_project(UpgradeRequest(project=repo))
    assert result.plan.target is not None and read_answers((repo / ".copier-answers.yml").read_text())["_commit"] == "v0.7.1"
    assert (workspace / "artifacts" / "run.log").read_text() == "log\n" and entries(workspace) == ["artifacts", REPO_DIR]


def test_the_hint_is_only_given_for_a_real_workspace(tmp_path: Path) -> None:
    assert repository_hint(tmp_path) == ""
    (tmp_path / REPO_DIR).mkdir()
    assert repository_hint(tmp_path) == ""
    (tmp_path / REPO_DIR / ".copier-answers.yml").write_text("_commit: v0.1.0\n")
    assert str(tmp_path / REPO_DIR) in repository_hint(tmp_path)


def test_the_workspace_module_never_creates_siblings() -> None:
    source = (PLATFORM_ROOT / "src" / "devkit" / "workspace.py").read_text()
    assert "makedirs" not in source and source.count("os.mkdir(") == 1 and "rmtree" not in source
    assert os.path.basename(REPO_DIR) == "repo"
