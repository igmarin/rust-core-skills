# Repository guidance

- `directory.json` is the registry; keep registered paths valid.
- This pack is a project profile, not an independent router or workflow engine.
- `rust-essentials` owns the shared baseline: crate-version checks, dependency safety, ownership, type design, and error handling. `async-tokio` owns async rules.
- Skill descriptions are one "Use when ..." sentence of at most 300 characters; the validator enforces the limit.
- Do not state universal rules that force unnecessary clones, boxes, newtypes, or dependencies.
- Run `python3 ../agnostic-planning-skills/scripts/validate-profiles.py` from the supported sibling checkouts before release.
