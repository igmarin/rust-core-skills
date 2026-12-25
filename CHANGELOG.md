# Changelog

## [Unreleased]

- `rust-essentials` 2.1.0: added a Tests section covering test layout, exact error assertions, when `rstest`, `proptest`, `mockall` or `criterion` earns its place, and `cargo llvm-cov` for finding untested branches rather than a coverage target.
- Docs: rewrote README.md, CONTRIBUTING.md and docs/skill-authoring.md with mermaid diagrams for skill loading and dependency checks; folded docs/architecture.md into CONTRIBUTING.md and removed docs/index.md.
- Review prompt: adding a crate is no longer an approval gate. It needs a reason `std` or an existing dep does not cover and a reviewed `Cargo.lock` diff, matching docs/skill-authoring.md and `rust-essentials`.

## [2.0.0] - 2026-12-20

- Breaking: folded `ownership-borrowing`, `type-driven-design`, and `error-handling` into `rust-essentials` and removed them. The pack now has two skills: `rust-essentials` and `async-tokio`. See README.md for the migration map.
- Skill descriptions are one "Use when ..." sentence; `validate-skills.py` now caps descriptions at 300 characters.
- README and review prompt point to the agnostic workflow skills (`intake`, `heads-down`, `ship-gate`) instead of the removed `work-router`.
- Added `async-tokio`: no blocking on worker threads, owned spawned tasks, cancel-safe `select!`, bounded channels and timeouts, deliberate shutdown, paused-time tests.

## [1.0.0] - 2026-09-26

- Breaking profile release: reduced the pack to four Rust cards and removed `load-context`, `tdd`, and `rust-skill-router`. See README.md for the migration map.
- Removed the bundled macOS rs-guard binary and checksums; CI and the smoke script install pinned crates.io version 1.8.0.
- White-canvas catalog: FCIS docs, taxonomy, `directory.json`, language spine skills, TDD playbook.
- Preserve catalog identities while linking every skill to a portable execution contract: existing authorization, truthful test evidence, project conventions, and resumable handoffs.
- Repair routing and instruction contradictions without changing supported capabilities.
- rs-guard 1.8.0: `.reviewer.toml`, `.github/review-prompt.md`, PR workflow, pre-commit hook, install/smoke scripts.
- `skills.sh.json` groupings for a skills.sh repo page (written skills only).
- Catalog review: `directory.json` lists only skills on disk; FCIS ladder only in `docs/fcis-rust.md`; quality commands in `docs/skill-authoring.md`; playbook review path reserved as `code-review-playbook`.
- `.markdownlint.yaml` (MD013/MD060 off, matching rails-agent-skills); `CLAUDE.md` first-line heading.
- Pack name: `igmarin/rust-core-skills` (catalog, README, skills.sh, rs-guard prompt).
- Flatten `skills/<name>/SKILL.md` and drop root `SKILL.md` so `npx skills add` can install all or one skill.
- README, AGENTS.md, and docs match the slim pack layout used by rails-agent-skills and agnostic-planning-skills (catalog table, install picker, Docs table, host stubs).
