# Next session handoff

Written at the end of the Zod / feature-composition / release-hardening session and kept as the record of
that checkpoint. Read this first when resuming maintenance. Paths are relative to a directory that holds
the repositories side by side (for example `~/Developer`). It contains no credentials or personal data.

**Status update for the workspace release.** devkit `v0.9.0` (`devkit new --workspace`, the managed project-workspace
layout; `docs/workspace-standard.md`, `docs/agent-instructions.md`), web-core-template `v0.7.2` and native-ios-template
`v0.1.2` (generated workspace rules) are prepared as local candidates; publication order: web, native, devkit, then the
wiki. Ranges and snapshots are unchanged. Native iOS (devkit `v0.8.x`, web `v0.7.x`, native `v0.1.x`) and the releases
below are history; the current state is in the tags and `CHANGELOG.md`.

**Status update for the authentication release.** Template `v0.6.0` (optional `auth`: Better Auth on either database
provider, a least-privilege runtime role, owner-scoped data, a protected `/api/v1` API; requires `zod`, `rest_api` and a
`database`) and devkit `v0.7.0` (`auth` option, sticky, range `>=0.1.0,<0.7.0`, `0.6.0.json` snapshot from the tag) are
the current releases; see `release-strategy.md` ("The authentication release"), `architecture.md` (the decision to use
Better Auth rather than Supabase Auth) and `CHANGELOG.md`.

**Earlier status update (the database release).** Template `v0.5.0` (optional choice feature `database`: `postgres` or
`supabase`, requires `zod`) and devkit `v0.6.0` (`database` option, range `>=0.1.0,<0.6.0`, `0.5.0.json` snapshot from
the tag, `upgrade` keeps an established provider) are the current releases; see `release-strategy.md` ("The database
release") and `CHANGELOG.md`.

**Earlier status update (the REST API release).** Template `v0.4.0` (optional `rest_api`, requires `zod`) and devkit
`v0.5.0` (`rest_api` option, range `>=0.1.0,<0.5.0`, `0.4.0.json` snapshot from the tag) are the current
releases; see `release-strategy.md` ("The REST API release") and `CHANGELOG.md`.

**Earlier status update (the Forms release).** Template `v0.3.0` (optional `forms`, requires `zod`) and devkit `v0.4.0`
(`forms` option, range `>=0.1.0,<0.4.0`, `0.3.0.json` snapshot from the tag) are the current releases; see
`release-strategy.md` ("The Forms release") and `CHANGELOG.md`. The text below is the earlier v0.3.0 handoff.

**Status update for the v0.3.0 release.** Template `v0.2.0` is published (annotated tag at merge commit
`f78f009`, CI green on Python 3.12 and 3.14). Platform pull request #1 is the `v0.3.0` release: version
metadata bumped to 0.3.0, `uv.lock` updated for the version only, and the 0.2.0 contract snapshot
re-captured from the `v0.2.0` tag (it differed from the provisional one only in `captured_from`). The
annotated tag `v0.3.0` is created on that pull request's merge commit after CI passes on `main`.
Sections 2, 3, 7 and 8 below record the checkpoint that preceded the release and are kept as history;
the current state is in the repositories' tags and `CHANGELOG.md`.

## 1. Where everything is

| What | Location | Notes |
| ---- | -------- | ----- |
| Platform (CLI, tools, docs) | `developer-platform/` | `github.com/audiophreak/developer-platform` |
| Web Core template | `web-core-template/` | `github.com/audiophreak/web-core-template` |
| Reference application | a separate application repository | **read-only** input the template was first derived from; never modified |

Architecture in one paragraph: two repositories with separate version lines. `devkit` (this
repository) generates and upgrades projects from a profile's template and enforces which template
releases it supports (`src/devkit/profiles.py`); the template (`web-core-template`) owns every rule
about a project's content in its `copier.yml`, and offers optional features (`zod` so far) as strict
boolean questions backed by one committed lockfile per distinct npm dependency set. The dependency
is one-way (the platform declares, the template knows nothing of it). Details: `docs/architecture.md`,
`docs/feature-composition.md`; roadmap: `docs/full-stack-plan.md`; releases: `docs/release-strategy.md`.

## 2. Published versus proposed

| | Published (immutable tags) | Proposed next | Status of the proposal |
| --- | --- | --- | --- |
| `web-core-template` | `v0.1.0` at `057d608` | `v0.2.0` | committed on a feature branch, draft PR open, **not tagged** |
| `developer-platform` | `v0.2.0` at `11caaef` | `v0.3.0` | committed on a feature branch, draft PR open, **not tagged** |

`pyproject.toml` and `src/devkit/__init__.py` still say 0.2.0 (the published version); they are bumped
to 0.3.0 at release time. The template changelog heading says "0.2.0 (unreleased)"; the platform's says
"0.3.0 (unreleased)". Neither `main` has moved.

## 3. Branches, commits and draft PRs

| Repository | Branch | Commit | Draft PR (do not merge yet) |
| ---------- | ------ | ------ | --------------------------- |
| `web-core-template` | `feat/optional-zod-validation` | `9529777` | https://github.com/audiophreak/web-core-template/pull/1 |
| `developer-platform` | `feat/feature-composition` | tip of the branch (`git log -1`; this file is part of that commit, so it cannot name its own hash) | https://github.com/audiophreak/developer-platform/pull/1 |

CI (Linux, Python 3.12 and 3.14) runs on each PR. At the time of writing it was still running; read the
results first (section 9).

## 4. Completed this milestone

- **Optional Zod validation** (template): `zod` question, exact-pinned `zod` 4.6.7, shared schema module
  `src/lib/schemas/` with 18 tests, guidance in README and `AGENTS.md`; default output byte-identical
  to v0.1.0 (`tools/compare_release.py`).
- **Feature composition**: `features.yml`, `tools/features.py`, lockfile matrix (`locks/base.json`,
  `locks/zod.json`) generated by `tools/refresh_locks.py`, selected by a computed `lock_key`.
- **Strict booleans** in the template: `type: yaml` + `choices` + `is boolean` validator.
- **Backward compatibility**: devkit supports template `>=0.1.0,<0.3.0`; options declare `since`.
- **`devkit upgrade`** (`--dry-run`, `--to`, `--set`): clean-git requirement, range enforcement,
  selection preservation, conflict reporting with exit 3.
- **Offline contract snapshots** (`tests/contracts/web-core/`, `tools/capture_contract.py`) and a live
  release gate (`pytest -m integration`).
- **Safety**: `tools/scratch.py`, a destructive-command lint test in both repositories, and a
  "Destructive commands" section in both `AGENTS.md` files (after the `rm -rf /dev/null` incident,
  analysed in `docs/milestone-release-hardening.md`).

## 5. Exact test results at the checkpoint (all exit 0)

| Suite | Result |
| ----- | ------ |
| Template `uv run --locked pytest` | **226 passed**, 0 skipped (includes 5 end-to-end configurations) |
| Platform `uv run --locked pytest` | **236 passed, 1 skipped** |
| Platform live gate `pytest -m integration` | 8 passed, 1 skipped (the same test) |
| CI-like clean copy (no template checkout, no `.git`) | 228 passed, 9 skipped (all live-gate tests); the offline contract tests ran |
| `refresh_locks.py --check`, `compare_release.py v0.1.0`, `capture_contract.py --ref v0.1.0 --check`, `devkit doctor` | exit 0 each |
| Generated plain and Zod apps (through `devkit`) | `npm ci` 0, `npm run check` 0 (3 and 21 tests), `npm audit --omit=dev` 0 vulnerabilities |

**Remaining skip (1):** `test_published_releases_are_not_older_than_the_supported_range` skips while the
template checkout has unreleased work; it runs once `v0.2.0` is tagged. **In CI** the nine live-gate tests
skip because they need a template checkout; compatibility itself is covered by the offline snapshots.

`npm audit` (everything) reports the known dev-only `minimatch` advisory (GHSA-g3hv-75wg-m249) through the
lint and shadcn tooling; production audits are clean.

## 6. Unresolved technical decisions

1. **PyYAML.** `devkit` reads `copier.yml` question names and `.copier-answers.yml` with small regex readers
   instead of a YAML library. Checked at the checkpoint: they agree with a real YAML parser on every real
   file (template v0.1.0 tag, working tree, fixtures) and cannot execute anything, so there is no
   demonstrated problem. Declaring `pyyaml==6.0.3` (already locked through Copier) would be a one-line
   change but needs approval (the platform's rules require it). Decide in a future review.
2. `devkit upgrade` goes to one target release; chaining several is deferred. It cannot switch a feature off.
3. Layering add-on templates (for native iOS) is a hypothesis with no prototype.
4. The lockfile matrix is capped at 16 by a test; beyond that, curated presets.
5. Whether to pin `ubuntu-latest` in both CI workflows (GitHub announced a label migration).
6. Branch protection on both repositories: not created at this checkpoint (it has since been configured
   with repository rulesets; see `SECURITY.md`).

## 7. Outstanding release prerequisites

1. Both draft PRs have green CI on Python 3.12 and 3.14 (first real test of the declared 3.12 floor
   with these changes), or failures are understood.
2. Template: set the changelog heading to `0.2.0`, run the full suite, `compare_release.py v0.1.0`,
   `refresh_locks.py --check`.
3. Platform, **after** the template tag exists: capture the 0.2.0 contract snapshot **from the `v0.2.0`
   tag** (`uv run python tools/capture_contract.py --template ../web-core-template --ref v0.2.0 --write`).
   The committed `0.2.0.json` was taken from the *unreleased working tree* and is provisional (its
   `captured_from` field says so); do not release the platform with it. Then bump the version to 0.3.0 in
   `pyproject.toml` and `src/devkit/__init__.py`, set the changelog heading, run `pytest -m integration`
   (the previously skipped test runs) and `capture_contract.py --ref v0.2.0 --check`.
4. The acceptance run against the published pair (`docs/release-strategy.md`, section 7).

## 8. Publication sequence: template first, platform second

1. Merge the template PR after CI is green and you approve; on updated `main` create the annotated tag
   `v0.2.0` and push it. Tag only a commit CI has passed.
2. Re-capture the platform's 0.2.0 snapshot from that tag (prerequisite 3), bump, commit, push, wait for CI.
3. Merge the platform PR and tag `v0.3.0` on the passing commit.
4. Run the acceptance check against the published pair.

Never move or delete a published tag; fix forward. Mechanics and commands: `docs/publishing.md` and
`docs/release-strategy.md`.

## 9. Commands to resume

```bash
cd developer-platform && git status && git log --oneline -3
gh pr checks 1                                       # platform draft PR
gh pr checks 1 --repo audiophreak/web-core-template  # template draft PR
uv sync --locked && uv run --locked pytest           # platform tests
cd ../web-core-template && uv sync --locked && uv run --locked pytest
uv run python tools/compare_release.py v0.1.0        # default output unchanged?
uv run python tools/refresh_locks.py --check         # feature lockfiles reproducible?
```

Git authentication, where a repository needs it, goes through the machine's credential helper (no
credentials are stored in either repository). To rehearse a published flow without publishing, serve the real registry URL from a
scratch repository with git's URL rewriting (see the rehearsal described in
`docs/milestone-release-hardening.md`, section 8). For scratch space use `uv run python tools/scratch.py
new` and `clean`; never delete by hand.

## 10. Next recommended task

**First action:** read the CI results of both draft PRs (section 9). If both are green, review and approve
the two PRs; the release sequence in section 8 then publishes template `v0.2.0` and `devkit` `v0.3.0`.
If CI fails, the likeliest causes are Linux or Python 3.12 differences in the new tests (the scratch
helper's temp-directory handling, `os.mkfifo`, git defaults); fix forward on the feature branches.

After the release: `devkit` increment 4 in `docs/full-stack-plan.md`, the `forms` feature, the first with
a real prerequisite (`requires: [zod]`) and with development dependencies, which will exercise the
lockfile matrix and the first real rule between features.

## Work Package 4 (devkit 0.8.0): native iOS

Done: web `v0.7.0`, native `v0.1.0`, devkit `v0.8.0` (`full-stack`, `native-ios`, `native add`, `status`, `upgrade --layer`). The real
end-to-end scenario (`ios/scripts/e2e.mjs`) is a **local release gate** (it needs Docker, Node and a simulator); CI on the native
repository runs everything else on a macOS runner. Next: deployment is deliberately not part of the platform.
