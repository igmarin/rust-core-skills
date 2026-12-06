# Rust Core Skills

Instructions that teach a coding agent (Claude Code, Codex, Cursor, Cline and others) how to change Rust code without guessing: check the crate's edition and locked dependency versions first, verify every API against that exact version, and keep ownership, types and errors simple until a real invariant needs more.

Each skill is a Markdown file. The agent reads a skill's short description and loads the full instructions only when your request matches, so you stop pasting the same guidance into every session.

## How it fits with the other packs

This pack holds the Rust language skills. Planning skills and `work-router`, which picks a skill when a request is vague, live in [agnostic-planning-skills](https://github.com/igmarin/agnostic-planning-skills). Two profiles install this pack:

| Profile | Installs |
|---|---|
| `rust` | Planning foundation + these Rust skills |
| `ruby-rails-rust` | Planning foundation + Ruby/Rails skills + these Rust skills |

## Install

### Option 1: the setup script (recommended)

Clone the planning pack into the folder where you keep projects and run its setup script. It clones or updates the sibling repos next to it, then installs the profile into `~/.agents/skills`:

```sh
git clone https://github.com/igmarin/agnostic-planning-skills.git
cd agnostic-planning-skills
bash scripts/setup-profile.sh rust
```

Run the same command to update. The script stops before changing anything if a sibling checkout has uncommitted work.

> **Claude Code users:** the script writes to `~/.agents/skills`, but Claude Code reads `~/.claude/skills`. Link the skills from the same checkout:
>
> ```sh
> bash scripts/link-claude-skills.sh
> ```
>
> It replaces dangling links, but never overwrites your own copy of a skill or a working link to somewhere else; for those it tells you how to switch. Or use Option 2 with `-a claude-code`.

### Option 2: `npx skills`, without cloning

```sh
npx skills add igmarin/agnostic-planning-skills -g --skill '*' -a claude-code codex -y
npx skills add igmarin/rust-core-skills -g --skill '*' -a claude-code codex -y
```

- `-a` takes the agents you use, separated by spaces. For the full list of IDs, run `npx skills list --agent x`: the error message lists every valid agent.
- Replace `'*'` with a name, for example `--skill error-handling`, to install a single skill.
- `npx skills update -g` refreshes installed skills but never adds new ones. Run `add` again when a new skill ships.

More detail: [profile setup guide](https://github.com/igmarin/agnostic-planning-skills/blob/main/docs/profile-migration.md).

## Using the skills

Describe the task and the agent loads the skill that matches:

| You ask | Skill that picks it up |
|---|---|
| "Add retry support using the `reqwest` version we already have." | `rust-essentials` |
| "Why does the borrow checker reject this loop? Fix it without cloning everything." | `ownership-borrowing` |
| "Port numbers keep arriving as zero. Make that impossible." | `type-driven-design` |
| "Replace these `unwrap()` calls in the config loader with proper errors." | `error-handling` |
| "The worker hangs on shutdown and sometimes stalls under load. Fix it." | `async-tokio` |

To force a specific skill, name it: "Use `type-driven-design` on `src/order.rs`."

`rust-essentials` is the baseline the other four build on. They each add rules for one concern, and pair up when a change crosses two concerns (for example, an error type that encodes a domain invariant):

```mermaid
flowchart TD
  base["<b>rust-essentials</b><br/>edition, Cargo.lock, exact-version APIs,<br/>dependency safety, verification"]
  own["<b>ownership-borrowing</b><br/>who owns or mutates a value"]
  types["<b>type-driven-design</b><br/>types for real invariants"]
  err["<b>error-handling</b><br/>failure contracts"]
  async["<b>async-tokio</b><br/>tasks, blocking, cancellation"]
  base --> own
  base --> types
  base --> err
  base --> async
```

### Dependency changes are treated as code that runs

`cargo check` and `cargo build` run every dependency's build script and proc-macros. In August 2026, three popular crates were [published with a typosquatted `proc-macro1` dependency](https://blog.rust-lang.org/2026/08/20/supply-chain-attack-on-arrayref/) whose build script fetched malware. So when a change touches dependencies, `rust-essentials` has the agent do this before building:

```mermaid
flowchart LR
  change["Cargo.toml or<br/>Cargo.lock changes"] --> diff["Read the<br/>Cargo.lock diff"]
  diff --> new{"New transitive crate,<br/>build.rs or proc-macro?"}
  new -- yes --> check["Check the name for typosquats<br/>and why it appeared"]
  new -- no --> audit
  check --> audit["cargo audit /<br/>cargo deny, if set up"]
  audit --> build["cargo check,<br/>tests, clippy"]
```

It also updates one crate at a time with `cargo update -p <crate> --precise <version>` instead of a blanket `cargo update`.

## Skills

| Skill | What it does |
|---|---|
| `rust-essentials` | Reads `Cargo.toml` (edition, `rust-version`), `Cargo.lock` and the toolchain file, checks every API against the locked version, vets dependency changes, and runs `cargo fmt --check`, `cargo check`, tests and clippy. Requires a `// SAFETY:` comment on every `unsafe` block. |
| `ownership-borrowing` | Borrow when the callee only reads, take ownership when it keeps the value, `Arc` across threads and `Rc` within one, and no clones just to silence the borrow checker. |
| `type-driven-design` | Newtypes, enums, `TryFrom`/`FromStr` parsing at the boundary, and typestate only where it prevents real mistakes. Leaves plain values plain. |
| `error-handling` | `Result` and `?` for expected failures, panics only for broken internal invariants, and the crate's existing error type instead of a new dependency. |
| `async-tokio` | Async Rust on tokio: no blocking calls on worker threads, every spawned task awaited or in a `JoinSet`, cancel-safe `select!` branches, bounded channels and timeouts, and deliberate shutdown. Tests use paused time instead of real sleeps. |

The optional [FCIS notes](docs/fcis-rust.md) cover functional-core / imperative-shell design for people who want the background. No skill requires them.

## Repository layout

```text
skills/<name>/SKILL.md   one skill
directory.json           registry of every skill path (checked by the validator)
skills.sh.json           display group used by installers
scripts/                 validator and its self-check
docs/                    pack boundaries, skill authoring, FCIS notes
```

## Contributing

Run the checks before opening a pull request. CI runs the same two commands:

```sh
python3 scripts/validate-skills.py      # registry paths, name == folder, descriptions, groups
bash scripts/test-validate-skills.sh    # proves the validator catches each problem
```

- Add a skill as `skills/<name>/SKILL.md`, register it in `directory.json`, and add it to the `rust` profile in agnostic-planning-skills' `profiles.json` if it should be installed.
- Don't write rules that force clones, boxes, newtypes or new dependencies everywhere. Each rule should say when it applies.
- See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/skill-authoring.md](docs/skill-authoring.md).

## Migration

| Old skill | Use |
|---|---|
| `load-context`, `tdd`, `rust-skill-router` | `agnostic-planning-skills:work-router` selects one Rust skill; `rust-essentials` does the project preflight |

## License

[MIT](LICENSE)
