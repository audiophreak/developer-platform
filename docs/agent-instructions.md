# Agent instruction hierarchy

The reusable rules for how AI-agent instructions are layered in projects built with this platform. The wiki's
"Instruction hierarchy" page explains them for day-to-day use.

| Layer | Where | Rule |
|---|---|---|
| Global (personal or organizational) | outside every repository, e.g. Codex's global `AGENTS.md`, imported by Claude Code's user `CLAUDE.md` with `@path` | One canonical file per person or organization; agent-specific runtime rules stay in that agent's own file; never copied into repositories |
| Repository | `AGENTS.md` at the repository root; `CLAUDE.md` contains exactly `@AGENTS.md` | Supplements the global layer with project-specific requirements |
| Layer | `ios/AGENTS.md`, `ios/CLAUDE.md` = `@AGENTS.md` | Supplements the repository rules for that directory |

- **Precedence:** where layers overlap, the stricter rule applies. A repository or layer file never silently relaxes a
  broader control; a relaxation is valid only with its owner's explicit approval, recorded in that file.
- **Every `AGENTS.md` in this platform says so**: the three source repositories, the wiki and every generated
  `AGENTS.md` and `ios/AGENTS.md` (template tests check the generated ones).
- **Public repositories carry no personal policy** or filesystem details; the generic engineering standard lives
  here (`docs/workspace-standard.md`, this file).
- **Instructions are not enforcement.** Controls that matter are also enforced by tools and tests (see
  `workspace-standard.md`, "Enforcement levels"); an instruction never authorizes bypassing them.
- **Verification after a change:** start a fresh session of each agent and ask it to quote the headings and last line
  of the instructions it loaded; keep instruction files well below Codex's combined size limit (32 KiB by default)
  and end each with a marker line so truncation is visible; make sure no `AGENTS.override.md` shadows a file.

## Walkthroughs across projects

Apply the [interactive walkthrough standard](interactive-walkthroughs.md) to every owner walkthrough.
Include the requirement in shared agent instructions and project handoffs. Keep project-specific
examples and launch commands with their project. A platform checkout does not automatically update
global instructions, independent templates or existing applications.
