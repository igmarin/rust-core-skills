---
name: rust-essentials
type: atomic
tags: [atomic]
license: MIT
description: >-
  Use when writing, changing or reviewing Rust code: crate APIs, Cargo.lock and
  dependency versions, ownership and borrowing, type design for invariants,
  error handling with Result, and tests.
metadata:
  version: 2.1.0
  user-invocable: "true"
---

# Rust Essentials

The crate's own config and conventions beat this card.

## Project and versions

1. Read the crate instructions, `Cargo.toml` (`edition`, `rust-version`), `Cargo.lock`, the toolchain file, and the nearest source and test. Follow the existing architecture and dependencies. Write code for the crate's edition: edition 2024 requires `unsafe extern` blocks and `#[unsafe(no_mangle)]`, makes `std::env::set_var` unsafe, denies references to `static mut`, and changes `impl Trait` lifetime capture.
2. Check every crate API, feature, or import path against the locked version, using local crate source or docs or a minimal compile. Do not copy APIs from newer examples.
3. Treat dependency changes as code you are about to run: `cargo check` and `cargo build` execute build scripts and proc-macros. Before building, read the `Cargo.lock` diff. Question every new transitive crate, mainly one with a `build.rs` or a proc-macro, and check names for typosquats (`proc-macro1` is not `proc-macro2`). Update one crate with `cargo update -p <crate> --precise <version>`, not a blanket `cargo update`. Run `cargo audit` or `cargo deny check advisories` when the project has them. Add a dependency only when needed.
4. Keep `unsafe` rare. Put a `// SAFETY:` comment on each block that states the invariant that makes it sound. Run Miri on tests that exercise it when the project supports Miri.

## Ownership and borrowing

1. Borrow (`&T`, `&str`, slices) when the callee only reads. Take ownership when it stores, transforms, or transfers the value.
2. Clone when it simplifies ownership or is required. Do not clone only to read once. Check callers before removing an existing clone or changing a public ownership signature.
3. Use `Arc` across threads and `Rc` within one thread. Add a lock or interior mutability only for shared mutation. Use `Box` for recursive types or a real layout or API need. Let the compiler infer lifetimes unless the public contract needs them.

## Types for invariants

1. Add a type only when it makes an important invalid state hard to represent or removes repeated checks. Leave plain values plain.
2. When downstream code relies on an invariant, parse untrusted input into a validated type at the boundary with `TryFrom` or `FromStr`. Use a newtype when values must not mix or the wrapper enforces a rule, an enum for exclusive states, and std types like `NonZeroU16` when they fit. Use typestate only when compile-time checks clearly help a multi-step API.

## Errors

1. Keep the crate's error contract. Use `Result` and `?` for expected failures and panic only for broken internal invariants. Add context at a boundary when it helps diagnosis.
2. Do not `unwrap` user input, I/O, network, or parse results. Do not add an error crate to wrap one failure. Keep error messages useful without leaking secrets or sensitive input.

## Tests

1. Put unit tests in a `#[cfg(test)]` module next to the code and public-API tests in `tests/`. Share integration helpers through `tests/common/mod.rs`; a `tests/common.rs` file would build as its own test binary.
2. Assert the exact value or error variant (`assert!(matches!(result, Err(ParseError::Empty)))`), not only `is_err()`. Use `#[should_panic(expected = "...")]` only when the panic is the contract.
3. Use the test crates the project already has. When it has none for the need, plain `#[test]` functions are the default; adding a dev-dependency follows the dependency rule above.
   - `rstest`: the same assertion over several inputs, one named `#[case]` each.
   - `proptest`: a rule that holds for every input, such as a parse and format round trip or "never panics on any `&str`". Commit the `proptest-regressions` files it writes.
   - `mockall`: a trait whose real implementation is slow, external or nondeterministic. Prefer the real type or a small hand-written fake otherwise.
   - `criterion`: a claim about speed. Compare against a baseline run on the same machine.
4. When `cargo llvm-cov` is installed, use it to find untested branches in the code you changed. Do not add tests only to reach a percentage.

## Validation

In the target crate run `cargo fmt --check`, `cargo check`, and focused tests. For a behavior change, add a regression test, including expected error variants and rejected inputs. Run `cargo clippy --all-targets -- -D warnings` and `cargo test` when supported. `cargo test --all-targets` skips doc tests, so run `cargo test --doc` when a doc example changed in a crate with a library target. In a binary-only crate that command fails and `cargo test` never runs doc examples, so cover the example's behavior with a `#[test]`.

For async code on tokio, also load `async-tokio`.
