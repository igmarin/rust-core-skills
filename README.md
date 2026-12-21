# Rust Core Skills

Two Rust skills for coding agents (Claude Code, Codex, Cursor, Cline and others) that read `SKILL.md` files, for people who want the agent to check the crate's edition and locked dependency versions before it writes Rust.

Install them with the `rust` profile from [agnostic-planning-skills](https://github.com/igmarin/agnostic-planning-skills):

```sh
git clone https://github.com/igmarin/agnostic-planning-skills.git
cd agnostic-planning-skills
bash scripts/setup-profile.sh rust
```

The script clones this repo next to the planning repo and copies the profile into `~/.agents/skills`. Claude Code users, `npx skills` users and people who need Ruby/Rails as well (`ruby-rails-rust` profile) should follow the [planning repo's install section](https://github.com/igmarin/agnostic-planning-skills#install).

## Skills

| Skill | What it does |
|---|---|
| `rust-essentials` | Baseline for every Rust change. Reads `Cargo.toml` (`edition`, `rust-version`), `Cargo.lock` and the toolchain file, and checks each crate API against the locked version. Vets dependency changes before building. Covers ownership (borrow to read, own to keep, no clones only to silence the borrow checker), types for real invariants (`TryFrom`/`FromStr` at the boundary), errors (`Result` and `?`, the crate's existing error type, no `unwrap` on input) and a `// SAFETY:` comment on every `unsafe` block. Ends with `cargo fmt --check`, `cargo check`, tests and `cargo clippy --all-targets -- -D warnings`. |
| `async-tokio` | Async code on tokio: no blocking calls on worker threads, every spawned task awaited or held in a `JoinSet`, cancel-safe `select!` branches, bounded channels, timeouts on network calls, and shutdown through a cancellation token or `watch` channel. Tests use `#[tokio::test(start_paused = true)]` instead of real sleeps. |

## How a skill gets loaded

The agent reads each skill's one-line description and loads the full file only when the task matches. This pack has no router and no workflow of its own: the workflow (`intake`, `heads-down`, `ship-gate`) lives in [agnostic-planning-skills](https://github.com/igmarin/agnostic-planning-skills). `heads-down` loads `rust-essentials` when the diff touches a directory with a `Cargo.toml`. `async-tokio` loads when the task is async tokio code, either from its description or from the last line of `rust-essentials`.

```mermaid
flowchart TD
  task["Rust task"] --> hd["heads-down: diff touches a Cargo.toml crate"]
  task --> desc["Task matches a skill description"]
  hd --> re["rust-essentials"]
  desc --> re
  desc --> at
  re --> async{"Async code on tokio?"}
  async -->|"yes"| at["async-tokio"]
  async -->|"no"| done["rust-essentials Validation step"]
  at --> done
```

Example requests:

| You ask | Skill |
|---|---|
| "Add retry support using the `reqwest` version we already have." | `rust-essentials` |
| "Why does the borrow checker reject this loop? Fix it without cloning everything." | `rust-essentials` |
| "Port numbers keep arriving as zero. Make that impossible." | `rust-essentials` |
| "Replace these `unwrap()` calls in the config loader with proper errors." | `rust-essentials` |
| "The worker hangs on shutdown and sometimes stalls under load. Fix it." | `async-tokio` |

To force a skill, name it: "Use `async-tokio` on `src/worker.rs`."

## Dependency changes

`cargo check` and `cargo build` run every dependency's build script and proc-macros, so `rust-essentials` treats a dependency change as code about to run. In August 2026 the popular `arrayref` crate was republished with a dependency on the malicious `proc-macro1` crate, whose build script downloaded a payload; `internment` and `append-only-vec`, by the same author, were affected too ([Rust blog](https://blog.rust-lang.org/2026/08/20/supply-chain-attack-on-arrayref/)). When `Cargo.toml` or `Cargo.lock` changes, the skill has the agent do this before building:

```mermaid
flowchart LR
  change["Cargo.toml or Cargo.lock changes"] --> diff["Read the Cargo.lock diff"]
  diff --> new{"New transitive crate, build.rs or proc-macro?"}
  new -->|"yes"| check["Check the name for typosquats and why it appeared"]
  new -->|"no"| audit["cargo audit or cargo deny, if the project has them"]
  check --> audit
  audit --> build["cargo check, tests, clippy"]
```

It updates one crate at a time with `cargo update -p <crate> --precise <version>`, never a blanket `cargo update`.

## Docs

- [docs/fcis-rust.md](docs/fcis-rust.md): optional notes on functional core, imperative shell in Rust. No skill requires them.
- [docs/skill-authoring.md](docs/skill-authoring.md): rules for writing or changing a skill in this repo.
- [CONTRIBUTING.md](CONTRIBUTING.md): how to add a skill and which checks to run.

## Repository layout

```text
skills/<name>/SKILL.md   one skill
directory.json           registry of skill paths, read by the validator and the profile installer
skills.sh.json           display group used by installers
scripts/                 validator, its self-test, and the local ocr review script
docs/                    FCIS notes and skill-authoring rules
```

## Migration

Skills removed in earlier releases and what replaces them:

| Old skill | Use |
|---|---|
| `ownership-borrowing`, `type-driven-design`, `error-handling` | `rust-essentials` (2.0.0) |
| `load-context`, `tdd`, `rust-skill-router` | `heads-down` from agnostic-planning-skills runs the work loop; `rust-essentials` does the project checks (1.0.0) |

## License

[MIT](LICENSE)
