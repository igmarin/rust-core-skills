# Contributing to rust-core-skills

How to add or change a skill in this repo and which checks must pass before a pull request.

## What this repo owns

This repo holds Rust language skills only. [agnostic-planning-skills](https://github.com/igmarin/agnostic-planning-skills) owns the workflow (`intake`, `heads-down`, `ship-gate`) and `profiles.json`, which decides what the `rust` and `ruby-rails-rust` profiles install. `rust-essentials` owns the shared baseline: crate-version checks, dependency safety, ownership, types, errors and verification commands. `async-tokio` owns the async rules. A new skill holds only rules that neither covers.

The profile installer copies the whole `skills/<name>/` folder for every skill that `profiles.json` lists and `directory.json` registers. Keep required behavior in `SKILL.md`; a reference file next to it is optional reading and no required step may depend on it.

## Adding a skill

1. Create `skills/<name>/SKILL.md` following [docs/skill-authoring.md](docs/skill-authoring.md). The frontmatter `name` must equal the folder name. Do not add a root `SKILL.md`: `npx skills add` would install only that one file.
2. Register the path in `directory.json` and update its `inventory` counts.
3. Add the skill to a `skills.sh.json` group. `validate-profiles.py` fails when the grouped names differ from the `directory.json` keys.
4. If a profile should install it, add it to the `rust` and `ruby-rails-rust` profiles in `agnostic-planning-skills/profiles.json` (a separate pull request in that repo).
5. Add a line under `[Unreleased]` in `CHANGELOG.md` for any change users will notice.

## Checks

CI (`.github/workflows/ci.yml`) runs the first two commands on every pull request and on pushes to `main`:

```sh
python3 scripts/validate-skills.py      # registry paths, name == folder, description <= 300 chars, groups
bash scripts/test-validate-skills.sh    # breaks a copy of the repo 7 ways and checks the validator fails each time
```

Run these locally as well. CI does not run them:

```sh
npx -y markdownlint-cli2@0.24.2 "**/*.md"                # uses .markdownlint.yaml
python3 ../agnostic-planning-skills/scripts/validate-profiles.py   # needs the five repos checked out side by side
```

A second workflow, `.github/workflows/ocr-review.yml`, reviews non-draft pull requests from branches in this repo with ocr (open-code-review) and Claude Sonnet. `scripts/ocr-review.sh` runs an ocr review locally with Claude Opus; it needs `OCR_CLAUDE_SVC_TOKEN`. `.github/review-prompt.md` lists review rules for this repo and points to `docs/skill-authoring.md` and `docs/fcis-rust.md` as their canonical sources; no workflow or script reads it today.
