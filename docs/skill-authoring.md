# Skill authoring

Rules for writing or changing a `SKILL.md` in this repo. `.github/review-prompt.md` treats this file as the canonical source for portability, approval gates and verification commands. Registration steps and repo checks are in [CONTRIBUTING.md](../CONTRIBUTING.md).

## Shape

- One folder per skill: `skills/<name>/SKILL.md`, self-sufficient. The frontmatter `name` equals the folder name.
- The `description` is one "Use when ..." sentence of at most 300 characters. `scripts/validate-skills.py` enforces the limit.
- Put task-specific rules in the skill. Do not repeat what `rust-essentials` already owns: project and version checks, dependency safety, ownership, types for invariants, errors and verification.
- Number the rules. When a skill covers several concerns, group them under headings that name each one, as `rust-essentials` does (`## Errors`).
- Include a `## Validation` section that gives a runnable check (`cargo test`, `cargo clippy`) or an explicit output template.
- Add a reference file only when it saves repeated explanation, and tell the agent when to load it. No required step may depend on it.
- No routing, planning, PRD or ticket logic. That belongs to agnostic-planning-skills.
- Every rule says when it applies. Do not write universal rules that force clones, boxes, newtypes or new dependencies.
- The FCIS ladder lives only in [fcis-rust.md](fcis-rust.md). Link to it; do not restate it.

## Portability

- Paths in skills and examples are project-relative (`Cargo.toml`, `src/`, `tests/`). No home-directory or machine paths. The only cross-repo path allowed is `../agnostic-planning-skills/` for its profile manifest or validator.
- Example crates are named generically (`app`, `lib`). Example hosts use `example.com`, `example.org` or `example.net`.
- No secrets, tokens or API keys, not even fake-looking ones.
- Rust examples use valid edition 2024 syntax, return `Result` with `?` for recoverable failures, and put `// SAFETY:` on every `unsafe` block.

## Approval gates

Do not ask for human approval for routine code or tests. Reserve stops for destructive operations (deleting data, force-push, publish), production risk, security, and facts the agent cannot check. The workflow's own stop list is in the [agnostic-planning-skills README](https://github.com/igmarin/agnostic-planning-skills#workflow).

## Verification commands

Use these in a skill's `## Validation` section, in this order, and drop the ones the task does not need:

```sh
cargo test <test_name> -- --exact             # the new test fails first (RED)
cargo fmt --check
cargo check
cargo clippy --all-targets -- -D warnings
cargo test
```
