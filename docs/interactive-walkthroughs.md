# Interactive walkthrough standard

Every owner walkthrough across Developer Platform projects must let the reviewer try the change
as if it were live. This applies to design options, implementation reviews, and acceptance.
Use one local entry point. Screenshots, videos, and written summaries are supporting evidence only.
This standard defines how to deliver a walkthrough. It creates no additional review milestones.

## What the reviewer must be able to do

1. **Start anywhere.** Provide a short Start page and persistent navigation to every changed flow,
   each design alternative, and a consolidated Decisions view. Give each example a direct link or
   equivalent bookmark. Identify the baseline version, proposal, and build.
2. **Compare the same task.** Offer Current, Proposed, and Side by side, with an independent
   full-size Open alone view. Use matched data, state, and starting points. Keep the selected
   example when switching comparisons. For a new feature, identify what is new and compare
   alternatives when available. Never invent a prior version.
3. **Combine the controls.** Make every applicable combination of screen, variant, example,
   viewport, and theme selectable in the same session. Include Phone, Tablet, Desktop, Fit window,
   and supported light and dark modes. Show the actual preview width. Render responsive layouts
   at the selected width. Do not scale a desktop screenshot to simulate a phone. Keep unrelated
   selections stable when changing one dimension. Explain unavailable combinations.
4. **Operate the feature.** Use real components and functional controls with realistic, repeatable
   sample data. Let reviewers navigate, edit, save, cancel, reset, and try again wherever applicable.
   Include normal, empty, loading, partial, error, and boundary examples relevant to the change.
   Switch states immediately without rebuilding, restarting, typing commands, or requesting a new
   agent turn. Label simulated behavior and limitations. Acceptance must exercise the actual candidate.
5. **Decide in context.** Provide a collapsible Notes panel with example shortcuts, what changed,
   why, tradeoffs, a recommendation when appropriate, and links to numbered decisions. Link each
   decision back to its example. Allow the reviewer to hide notes and review the product unobstructed.
   Capture choices and requested revisions in a concise handoff. A preview selection is never approval.

For example, a reviewer can compare an empty list side by side on a phone in dark mode, change
only the example to a populated list, open the proposal alone, try an edit, and reset the example.
They can then revisit that exact combination from the decision list.

## Delivery and verification

- Serve browser reviews on loopback at an available port. Give one working URL, a short tour, and
  exact restart and stop instructions. Keep the preview available during review. For native apps,
  command-line tools, APIs, or background services, provide the equivalent interactive simulator,
  sandbox, or local runner with selectable inputs, live results, and safe reset. Omit only controls
  that genuinely do not apply and explain why.
- Keep review controls out of production. Isolate writes, use synthetic or approved sanitized data,
  and prevent external delivery, real transactions, and production changes. Use project-owned
  artifacts and follow the [workspace standard](workspace-standard.md) for retention and cleanup.
- Before handoff, verify each changed flow, comparison mode, selector, standalone view, navigation
  link, and reset. Check combined states including narrow and wide layouts, supported themes,
  keyboard focus, touch, and readable contrast. Verify that changing one control preserves the
  others. Report what was exercised, any blocked combinations, and any simulated device coverage.
  Selectable combinations are required even when automated testing samples only a subset.
- Provide the review entry point, tested build, known limits, and one consolidated decision list.
  Do not mark a static or broken walkthrough ready. If an interactive flow is blocked, explain
  the blocker and obtain explicit approval before substituting another review format.
