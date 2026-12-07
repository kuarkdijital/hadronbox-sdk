# Changelog

All notable changes to the `hadronbox` Python package. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow [Semantic Versioning](https://semver.org/)
(`0.x` while the API is in beta).

## [Unreleased]

### Added

- `sandbox.desktop`: `screenshot(scale=None)` and `action(...)` with the shortcuts `click`, `double_click`, `move`,
  `drag`, `type`, `key`, `scroll`, `cursor_position`, `wait` (sync and async; desktop automation, computer use);
  generated `client.desktop.screenshot/action`; the error codes `DESKTOP_NOT_AVAILABLE`,
  `DESKTOP_AUTOMATION_UNSUPPORTED`, `DESKTOP_AUTOMATION_DISABLED`.

## [0.1.0] - 2026-12-06

First public release.

### Added

- `Hadronbox` (sync) and `AsyncHadronbox` (async) clients on httpx for the public API v1: API key
  (`HADRONBOX_API_KEY`), `base_url`, per-attempt timeout, retries for 429 / 503 (`Retry-After`) and safe network
  retries, typed errors with `request_id`, `DeprecationWarning` for deprecated operations. No redirects are followed.
- Generated resources and frozen dataclass models for every public endpoint; `py.typed`.
- High-level helpers: `create_sandbox` with wait-until-running, `sandbox(id)`, lifecycle (`pause`, `resume`, `stop`,
  `destroy`), context managers that delete created machines.
- `exec` with streaming `on_stdout` / `on_stderr` callbacks, exit code, timeout with cancellation and `check`.
- Files (`read`, `write`, `upload`, `download`, `list`, `remove`), preview ports (`preview_url`), background services
  and snapshots.
- Server-Sent Events parser (`iter_events`, `aiter_events`) for the command output stream.
- Optional standard-library senders (`urllib_sender`, `urllib_stream_sender`).
