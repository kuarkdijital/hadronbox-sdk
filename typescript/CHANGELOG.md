# Changelog

All notable changes to `@hadronbox/sdk`. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versions follow [Semantic Versioning](https://semver.org/) (`0.x` while the API is in beta).

## [Unreleased]

### Added

- `sandbox.desktop`: `screenshot({ scale })` and `action(...)` with the shortcuts `click`, `doubleClick`, `move`,
  `drag`, `type`, `key`, `scroll`, `cursorPosition`, `wait` (desktop automation, computer use); generated
  `client.desktop.screenshot/action`; the error codes `DESKTOP_NOT_AVAILABLE`, `DESKTOP_AUTOMATION_UNSUPPORTED`,
  `DESKTOP_AUTOMATION_DISABLED`.

## [0.1.0] - 2026-12-06

First public release.

### Added

- `HadronboxClient` for the public API v1: API key (`HADRONBOX_API_KEY`), `baseUrl`, per-attempt timeout, retries
  for 429 / 503 (`Retry-After`) and safe network retries, typed errors with `requestId`, `Deprecation` warnings.
- Generated, fully typed resources for every public endpoint (machines, snapshots, ports, services, templates, usage,
  schedules, …).
- High-level helpers: `createSandbox` / `Sandbox.create` with wait-until-running, `Sandbox.connect`, lifecycle
  (`pause`, `resume`, `stop`, `destroy`), `await using` disposal.
- `exec` with streaming `onStdout` / `onStderr` callbacks, exit code, timeout with cancellation, `check`, `signal`.
- Files (`read`, `write`, `upload`, `download`, `list`, `remove`), preview ports (`previewUrl`), background services
  and snapshots.
- Server-Sent Events parser (`readEvents`, `SseParser`) for the command output stream.
