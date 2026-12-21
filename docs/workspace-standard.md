# Project workspace and artifact lifecycle standard

This document is the authoritative statement of the workspace standard for applications built with this platform.
`web-core-template` and `native-ios-template` carry a self-contained summary of it in every generated `AGENTS.md`,
so a project created directly with Copier follows it without devkit. The wiki explains it for day-to-day use.

## Why

Project data that is scattered across a workstation (logs in the home directory, release evidence in a download
folder, operational state next to unrelated projects) cannot be backed up, cleaned up or handed over reliably. A
project keeps everything it produces in one place, and keeps what must never be published out of its repository.

## The project workspace

```text
<projects-root>/<project>/      the project workspace (one per application)
    repo/                       the application's Git repository: source, tests, docs, versioned config templates
    private/                    private source data and non-versioned project configuration
    state/                      persistent operational state: installed controllers, release manifests, ...
    artifacts/                  logs, reports, CI evidence, release packages, diagnostics, AI-generated output
    cache/                      regenerable build output and disposable files
```

- **Only `repo/` is a Git repository.** The siblings are never committed and never initialised as repositories.
- **Create a sibling only when it has a purpose.** A new workspace contains `repo/` and nothing else.
- `<projects-root>` is the person's choice (for example a `Developer` directory in their home folder, or a
  directory on an external volume). Nothing in a generated project assumes a particular root or user name.
- Everything about the application, including every template layer (web, native iOS) and every Copier answers
  file, is inside `repo/`.

## Managed and legacy layouts

| Layout  | Created with                                         | Repository                 |
| ------- | ---------------------------------------------------- | -------------------------- |
| managed | `devkit new NAME --workspace --output-dir ROOT`      | `ROOT/NAME/repo`           |
| legacy  | `devkit new NAME --output-dir ROOT` (the default)    | `ROOT/NAME`                |
| either  | `copier copy <template> <path>`                      | `<path>`                   |

The legacy layout remains the CLI default so existing scripts and documentation keep working; the managed layout is
recommended for new projects. Existing projects keep their layout: the standard never requires moving one, and
devkit never relocates anything. A legacy project applies the same categories with locations it already uses or
the person chooses (outside the repository or in ignored paths), never in personal folders by default.

Every command that works on an existing project takes the **repository** path in both layouts:

| Command                          | Path passed                             |
| -------------------------------- | --------------------------------------- |
| `devkit new NAME --workspace`    | `--output-dir ROOT` (the parent of the workspace) |
| `git init`, `npm ci`, `npm run …` | run inside `ROOT/NAME/repo`             |
| `devkit upgrade`                 | `ROOT/NAME/repo`                        |
| `devkit status`                  | `ROOT/NAME/repo`                        |
| `devkit native add`              | `ROOT/NAME/repo`                        |
| `copier update`                  | run inside `ROOT/NAME/repo`             |
| `sh ios/scripts/…`               | run from `ROOT/NAME/repo` (or `repo/ios`) |

Passing the workspace instead of the repository is refused with a message that names the repository.

## Artifact classification and lifecycle

| Category                                   | Where (managed layout)          | Lifecycle                                                     |
| ------------------------------------------ | ------------------------------- | ------------------------------------------------------------- |
| Source, tests, docs, config templates      | `repo/` (committed)             | Git history; published only through the release process       |
| Private source data, local configuration   | `private/`                      | Preserve and back up; never deleted automatically             |
| Persistent operational state               | `state/`                        | Preserve, protect, include in recovery planning               |
| Release and rollback evidence              | `artifacts/` (e.g. `artifacts/releases/`) | Retain according to the project's release policy     |
| Routine logs and CI reports                | `artifacts/` (e.g. `artifacts/logs/`) | Configurable retention; safe, scoped cleanup after review |
| AI-generated reports and transfer copies   | `artifacts/`                    | Consolidate what is useful into the project; no redundant copies |
| Caches and temporary files                 | `cache/`, ignored repository paths, system temp | Regenerable; safe to remove                    |

Subdirectories inside `artifacts/` are the project's own choice; keep them few and named for what they hold.

## Rules

1. Keep custom project artifacts inside the project workspace. Do not repurpose personal directories (home,
   Desktop, Downloads, transfer folders) or create persistent locations elsewhere without the owner's explicit
   authorization.
2. Use configurable, portable paths: arguments, environment variables or paths relative to the repository. Never
   hardcode a personal filesystem location in a repository, template or script.
3. Separate private data and credentials from version-controlled files and from anything meant to be uploaded or
   shared. An upload-safe report contains no secrets, personal data or private paths.
4. Respect native storage conventions. Homebrew, Docker, Xcode (DerivedData), Swift Package Manager, simulators,
   SSH, the Keychain and AI tool configuration stay in their own locations. Repository-local, ignored build output
   that a tool creates by convention (`node_modules/`, `.next/`, `.venv/`, `ios/.derived-data/`) stays in `repo/`.
5. Preserve existing project layouts unless migration is explicitly authorized.
6. Treat filesystem organization as part of planning: a design that adds a script, a report or a state file says
   where its output lives and how long it is kept.

## Producer responsibility and storage limits

Every workflow that creates an artifact owns its lifecycle through final use. Apply this rule when adding or
changing development tools, builds, tests, CI, release workflows and agent tasks. Include resources in native
tool stores such as container images and volumes, even when they live outside the project directory.

1. **Define ownership before creation.** For each output class, document its producer, location, consumers,
   retention or expiry, cleanup method and backup or recovery needs. Set a measurable size, count or age
   limit for regenerable data. Identify the project and run that created each temporary resource. Use a
   validated scratch workspace or an inventory of exact resource identities. Do not record secrets.
2. **Clean up after the last consumer.** Use a reviewed cleanup routine for disposable resources within its
   approved scope. Run it on success, failure and cancellation. After a crash, reconcile abandoned work at
   the next start. Check ownership, identity and inactivity again before removal. Release only the owned
   reference to a shared resource. If ownership or use is uncertain, preserve the resource and report it.
   Keep required diagnostic evidence. Record cleanup failures without masking the original result.
3. **Separate historical cleanup.** Existing or unclassified resources require a dry-run inventory with
   proposed actions, exclusions and reasons, then explicit owner approval before removal. Age, naming
   patterns or an unused flag alone do not prove ownership. Never use a global prune for project cleanup.
4. **Verify bounded growth.** For recurring producers, measure usage before, at peak and after cleanup over
   comparable runs after warm-up. Account for retained growth against the declared limits. Test failure,
   cancellation and recovery from interruption. A second cleanup pass must be harmless. Verify that active
   work, user data, persistent state, unrelated projects and protected release assets remain intact.
5. **Fix accumulation before adding capacity.** Investigate unexpected growth at its source. Demonstrate
   bounded retention on existing storage before relying on a larger disk, an external volume or a higher
   quota. If a run would exhaust available space, stop safely and report the shortfall. Document any
   remaining peak-capacity need separately. The same rules apply wherever the data lives.

This is a design and review requirement. It grants no new deletion authority. Existing project safeguards and
the owner approvals below still apply.

## Scripts and logs

- A script that saves output writes timestamped stdout and stderr, preserves the true exit status (a log step must
  never turn a failure into success) and prints the exact paths it saved.
- Output locations come from arguments or environment variables; a script must not guess a parent directory.
  The templates' optional hook is `PROJECT_ARTIFACTS_DIR`: where a script supports it, it writes its logs into
  that directory instead of the default temporary or ignored location. Three things are distinct here: the script
  validates only that the configured destination is an existing directory (enforced); choosing and authorizing the
  destination is the owner's decision (owner review); keeping artifacts inside the workspace is a behavioural rule
  (inherited instruction). Nothing technically prevents an external destination.
- Reports meant for upload are written separately from raw logs and are checked for secrets and private paths.

## Cleanup, backup and recovery

- **Cleanup is explicit.** Scope each removal to a validated workspace path, an approved scratch path or an exact
  tool-managed resource. Validate each target immediately before removal. Record each operation (what was removed, when, by whom). Reuse existing tooling (`tools/scratch.py` here). Never run
  unattended deletion of user files, and never add a background service, database or policy engine to manage
  artifacts.
- **Safe to remove:** `cache/`, ignored build output inside `repo/`, and logs or reports whose retention has passed
  and that are not release evidence.
- **Never remove automatically:** `private/`, `state/`, release and rollback evidence, and anything not yet reviewed.
- **Backup:** `repo/` is backed up by its remote; `private/` and `state/` need the owner's own backup (they are not in
  Git); `artifacts/` is backed up when it holds release evidence; `cache/` is never backed up.
- **Recovery:** clone the repository into `repo/`, restore `private/` and `state/` from backup, and regenerate
  `cache/`. A workspace whose `repo/` is intact but whose siblings are missing is still a working checkout.
- **Retirement:** archive the repository and whatever evidence the release policy requires, then remove the
  workspace deliberately, with the owner's approval.

## Exceptions

An exception beyond the list below is identified before implementation, approved explicitly by the project owner
(never by an AI agent on its own), recorded in the project's `AGENTS.md`, and reviewed at each upgrade or release.

Supported exceptions, each to be stated in the project's own documentation:

- Tool-managed storage outside the workspace (rule 4).
- A legacy project that keeps its existing layout.
- Hosted CI evidence, which lives with the CI provider and is downloaded into `artifacts/` only when needed.
- System temporary directories for disposable test runs, cleaned up by the operating system or validated tooling.

## Enforcement levels

| Level | Meaning |
|---|---|
| **Enforced** | A program refuses or a test fails without anyone remembering the rule: `devkit new --workspace` (existing destinations of any kind, nesting inside a repository, generated project or workspace, symlinked escapes, unsafe names), Git (siblings outside the repository, ignored tool output inside it), `devkit upgrade` / `native add` (refuse a dirty tree, so a misplaced log in `repo/` blocks them; refuse a workspace path and name `repo/`), the templates' tests (every configuration carries the rules), `ios/scripts/e2e.mjs` (refuses a `PROJECT_ARTIFACTS_DIR` that is not an existing directory; it does not restrict where that directory is), `tools/scratch.py` (removes only what is provably inside its own scratch workspace). |
| **Inherited instruction** | Carried into every generated `AGENTS.md`, `ios/AGENTS.md` and README (for example: keep configured artifact destinations inside the workspace). Its presence is enforced by template tests; whether it is followed is behavioural. |
| **Owner review** | The projects root, artifact destinations given to scripts, persistent locations outside a workspace, exceptions, migrations, backups, retention, approval of each cleanup scope and any historical removal, and the upload safety of reports. |

There is deliberately no background service, filesystem monitor or policy engine.

## How devkit implements it

- `devkit new NAME --workspace --output-dir ROOT` creates exactly `ROOT/NAME/` and `ROOT/NAME/repo/` and generates
  the application into `repo/`. It refuses if `ROOT/NAME` exists in any form (directory, empty directory, file,
  symlink), if `ROOT` (after resolving symlinks) is inside a Git repository, a generated project or another
  workspace, and if the destination is inside this checkout or a local template checkout.
- `--dry-run` prints the workspace and repository paths and creates nothing.
- If generation fails, Copier removes `repo/` and devkit removes the workspace directory it created in that run
  only if it is empty (`os.rmdir`); the native profile's staging directory is kept inside the workspace for
  inspection. Nothing that existed before the run is ever touched.
- devkit runs no `git` and creates none of the sibling directories.
