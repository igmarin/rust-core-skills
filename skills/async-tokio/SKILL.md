---
name: async-tokio
type: atomic
tags: [atomic]
license: MIT
description: >-
  Trigger: Rust async, tokio, .await, spawn, JoinSet, select!, channels,
  timeouts, graceful shutdown, blocking in async. Use when writing or reviewing
  async Rust on the tokio runtime.
metadata:
  version: 1.0.0
  user-invocable: "true"
---

# Async Rust on Tokio

## RULES

1. Use the runtime the crate already has. Check the `tokio` features in `Cargo.toml` before using an API (`time`, `sync`, `fs`, `rt-multi-thread`, `macros`), and enable only the feature you need. A library does not start its own runtime, and code already inside a runtime never calls `Runtime::new()` plus `block_on`: blocking on a runtime from async code panics.
2. Never block a worker thread. No `std::thread::sleep`, blocking file or network I/O, or long CPU loops inside `async fn`: use `tokio::time::sleep`, `tokio::fs` or the async client, and move blocking or CPU-heavy work to `tokio::task::spawn_blocking`. Do not hold a `std::sync::Mutex` guard across `.await` (clippy's `await_holding_lock` warns); use `tokio::sync::Mutex` only when the lock must be held across an `.await`.
3. Own every spawned task. Dropping a `JoinHandle` detaches the task, which keeps running, and a panic in it is only visible as a `JoinError` when someone awaits the handle. Await handles and handle the `JoinError`, or spawn related tasks into a `JoinSet`, which aborts its tasks when dropped.
4. Treat every `.await` as a cancellation point. In `tokio::select!`, the branches that lose are dropped, so use cancel-safe operations there (`mpsc::Receiver::recv`, `sleep`) and not partial reads like `read_exact`. In a loop, create a deadline once and `tokio::pin!` it rather than recreating it on every iteration.
5. Bound everything that can grow or hang. Use bounded `mpsc::channel(n)` for backpressure instead of unbounded channels, and wrap network calls and waits on other services in `tokio::time::timeout`.
6. Shut down on purpose. Signal tasks with the crate's existing mechanism (`tokio_util::sync::CancellationToken` if `tokio-util` is a dependency, otherwise a `watch` channel), then await them so in-flight work finishes or is rolled back.

## Example

- ✅ Read a large file with `spawn_blocking`, send results through a bounded channel, and stop the worker with a cancellation token in a `select!` loop.
- ❌ Call `std::thread::sleep` in a retry loop inside `async fn`, or `tokio::spawn` a task and drop its handle.

## Validation

Test async code with `#[tokio::test]`. For timeouts, retries and intervals use `#[tokio::test(start_paused = true)]`, which needs tokio's `test-util` feature (a dev-dependency is enough) and lets a one-hour sleep finish instantly, so tests never sleep for real. Run `cargo clippy --all-targets -- -D warnings` to catch `await_holding_lock`.

## Integration

Start with `rust-essentials` to confirm the locked tokio version and features; pair with `ownership-borrowing` for `Send + 'static` errors from `tokio::spawn`, and `error-handling` for `JoinError` and timeout failures.
