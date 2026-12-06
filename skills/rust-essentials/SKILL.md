---
name: rust-essentials
type: atomic
tags: [atomic]
license: MIT
description: >-
  Trigger: Rust implementation, crate API, Cargo.lock, dependency version,
  compiler check. Establish project conventions and exact-version evidence
  before changing Rust code.
metadata:
  version: 1.0.0
  user-invocable: "true"
---

# Rust Essentials

## RULES

1. Read the crate instructions, `Cargo.toml` (including `edition` and `rust-version`), `Cargo.lock`, toolchain file, and the nearest relevant source or test. Follow existing architecture and dependencies. Write code for the crate's edition: edition 2024 requires `unsafe extern` blocks and `#[unsafe(no_mangle)]`, makes `std::env::set_var` unsafe, denies references to `static mut`, and changes `impl Trait` lifetime capture.
2. Verify every crate API, feature, or import path against the locked version using local crate source/docs or a minimal compile. Do not infer APIs from newer examples.
3. Parse untrusted input at boundaries. Add types only for meaningful invariants; borrow when ownership need not transfer.
4. Use `Result` and `?` for expected failures. Add a dependency only when needed and after verifying its pinned API.
5. Treat dependency changes as code you are about to run: `cargo check` and `cargo build` execute build scripts and proc-macros. Before building, read the `Cargo.lock` diff; question every new transitive crate, especially one with a `build.rs` or a proc-macro, and check names for typosquats (`proc-macro1` is not `proc-macro2`). Update one crate with `cargo update -p <crate> --precise <version>` rather than a blanket `cargo update`, and run `cargo audit` or `cargo deny check advisories` when the project has them.
6. Keep `unsafe` rare. Put a `// SAFETY:` comment on each block stating the invariant that makes it sound, and run Miri on tests that exercise it when the project supports Miri.

## Example

- ✅ Confirm the locked crate version and compile the API use before relying on it.
- ❌ Copy an API from the latest online example without checking the project's version.

## Validation

In the target crate, run `cargo fmt --check`, `cargo check`, and focused tests. For behavior changes, add and run a regression test; run `cargo clippy --all-targets -- -D warnings` and `cargo test` when supported.

## Integration

This is the baseline for `ownership-borrowing`, `type-driven-design`, `error-handling`, and `async-tokio`.
