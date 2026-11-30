# Progress

## Current

Phase 1 implementation is pushed to AgentTraceMesh `main`, but remains **in progress / not yet verified**. The implementation now preserves recorded Skill markers in problem-compression cases and links a marker to a tool attempt only when both belong to the same tool-use message. No later phase has started.

Current AgentTraceMesh main: `0515d925cd7fd92750d398061b1d17083fee290c`.

## Done

- Completed the initial read-only review of SpecMesh, AgentTraceMesh, ControlMesh/T3 and the relevant Cursor plugins.
- Confirmed the missing link: Skill markers were indexed, but the problem-compression projection discarded them.
- Updated AgentTraceMesh `history_core/markers.py` with bounded exact-message filtering for marker reads.
- Updated `history_core/problem_compression.py` to preserve safe marker fields and source locators in `trace_events`, link same-message Skill tool events to attempts, and expose `trace_marker_coverage`.
- Kept two different relationships explicit: `same_tool_message` and `same_problem_segment_context`. Neither establishes causality; `effect_assessment` remains `not_performed`.
- Updated problem-case reference validation and Markdown rendering; added synthetic tests for event retention, attempt links, redaction, page boundaries and non-causal interpretation.
- Updated AgentTraceMesh documentation for the new evidence fields.
- Pushed the implementation directly to AgentTraceMesh main in four commits: `fe72d932d7db10710830a1b4147073dbc1b83be6`, `7357157b2ae2014bb6ceea38ed6c7b26276c3c82`, `86f23d9eb1b9d5ca00656c05bf12427a3eeeeed6`, `0515d925cd7fd92750d398061b1d17083fee290c`.

## Not done

- The new tests have **not been executed** in this session.
- GitHub reports no Actions run or check-runs associated with the implementation commits. The repository's `Regression checks` workflow is configured for pushes to main, but no successful run is visible; CI must not be described as passed.
- No real private transcript/history was read; no claim is made that a user's historical Skill failures have been identified.
- No historical rule hash is fabricated when the original event did not record one.
- Phase 2 cross-session recurrence, Phase 3 SpecMesh candidate review and Phase 4 promotion have not started.
- No SpecMesh normative text, template, machine interface, runtime release, ControlMesh/T3 code or user-machine installation was changed.

## Next

1. Run `TZ=UTC python -m pytest -q tests` on the current AgentTraceMesh main with Python 3.11 and 3.12, matching the repository workflow.
2. Run the remaining workflow checks: `python scripts/verify_release.py --report work/release-smoke.json`, frontend tests and the optional memory-plugin checks.
3. Fix any failures without lowering test standards; obtain an actual CI/test result before marking Phase 1 complete.
4. Only after Phase 1 passes, design and test independent cross-session recurrence. Do not begin SpecMesh rule-patch generation yet.

## Acceptance boundary

The code is source-delivered, not test-accepted. A marker event proves only that the indexed recording contains that marker; an attempt link proves only that both refer to the same recorded tool-use message. Same-problem-segment co-occurrence does not prove a Skill caused a failure. Missing markers do not prove a Skill was not used. Source delivery, tests, CI, private-history effectiveness and user-machine installation remain separate acceptance claims.
