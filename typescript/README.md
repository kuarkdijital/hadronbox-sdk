# @hadronbox/sdk

Official TypeScript SDK for the [hadronbox.tr](https://hadronbox.tr) API: isolated cloud machines (microVMs) for AI
agents and code execution. ESM, zero runtime dependencies, Node.js >= 20.3 (global `fetch`), full types.

[English](#english) · [Türkçe](#türkçe) · [Docs](https://hadronbox.tr/docs/sdk) · [API reference](https://hadronbox.tr/docs/api)

## English

```sh
npm install @hadronbox/sdk
export HADRONBOX_API_KEY=...   # panel → API keys
```

```ts
import { HadronboxClient } from '@hadronbox/sdk';

const hb = new HadronboxClient(); // apiKey option or HADRONBOX_API_KEY

// Create a machine and wait until it is running; `await using` deletes it at the end of the scope.
await using box = await hb.createSandbox({ name: 'demo', size: 'small', tools: ['node'] });

const result = await box.exec('npm --version', {
  onStdout: (chunk) => process.stdout.write(chunk),
  onStderr: (chunk) => process.stderr.write(chunk),
  timeoutMs: 60_000,
});
console.log(result.exitCode);

await box.files.write('app/index.html', '<h1>hello</h1>');
console.log(await box.files.list('app'));

await box.services.create('web', 'npx -y serve -l 3000 app');
console.log(await box.previewUrl(3000)); // private preview link on *.hbox.tr
```

### Machines

- `hb.createSandbox(params, { wait, timeoutMs, pollIntervalMs })` / `Sandbox.create(params, { client | clientOptions })`:
  `name`, `size` (`small` | `medium` | `large`), `templateCode`, `snapshotId`, `tools`, `env`, `autoPause`,
  `idleTimeoutMinutes`, `sandboxId` (idempotency key). Waits for `running` by default; a machine that ends in
  `error`/`stopped` throws `SandboxStateError`, a slow one `HadronboxTimeoutError`.
- `hb.sandbox(id)` / `Sandbox.connect(id)`: handle of an existing machine (not deleted on dispose).
- `box.refresh()`, `pause()`, `resume()` (only from `paused`), `stop()` (final), `destroy()`.
- List machines with `hb.sandboxes.list({ status, limit, page })`.

### Commands

`box.exec(command, options)` runs a shell command in `/workspace` and resolves with
`{ exitCode, stdout, stderr, executionId }`. Output reaches `onStdout` / `onStderr` as it arrives. `timeoutMs`
(1 … 3 600 000) is enforced by the machine; the SDK waits 10 s longer, then cancels the execution and throws
`HadronboxTimeoutError`. `check: true` throws `CommandExitError` for a non-zero exit code; `signal` aborts (and cancels
the execution). stdin is not connected.

Long-running processes belong in **services**: `box.services.create(name, command, { cwd, restart, enabled })`,
`start`, `stop`, `restart`, `logs(name, { tail })`, `list`, `delete`. They are supervised and restarted on exit.

### Files, ports, snapshots

- `box.files.read`, `readBytes`, `write` (text ≤ 1 MiB as JSON, otherwise raw upload), `upload` (bytes, `ArrayBuffer`,
  `Blob`, text; ≤ 100 MiB), `download`, `list(path)`, `remove(path, { recursive })`. Paths are relative to
  `/workspace`. The API has no listing/deleting endpoint, so `list` and `remove` run `find` / `rm` in the machine.
- `box.ports.expose(port, { label, autoWake })`, `list`, `getOrExpose`, `remove(portId)`, `box.previewUrl(port)`.
- `box.snapshot(name, { wait })` takes a snapshot of the whole disk and waits for `ready`; start a machine from it
  with `createSandbox({ name, snapshotId })`. Manage snapshots with `hb.snapshots.list/delete`.
- Environment variables are set once at create (`env`); the public API has no separate secrets endpoint.

### Desktop (computer use)

- On a running desktop machine: `box.desktop.screenshot({ scale })` → `{ data, width, height, base64() }` (PNG),
  `box.desktop.action({ action: 'click', x, y })` and the shortcuts `click`, `doubleClick`, `move`, `drag`, `type`,
  `key`, `scroll`, `cursorPosition`, `wait` (the Anthropic computer use action set). Coordinates are full-size screen
  pixels.

### Client

- `new HadronboxClient({ apiKey, baseUrl, timeoutMs, maxRetries, maxRetryDelayMs, streamIdleTimeoutMs, fetch })`.
  Base URL: option, `HADRONBOX_BASE_URL`, default `https://api.hadronbox.tr/v1` (https only; http for localhost).
- Retries: 429 on every method honouring `Retry-After`; 503 with `Retry-After` and network errors only where repeating
  is safe (GET/PUT, and DELETE for status answers). Each attempt is bounded by `timeoutMs` (default 30 s).
- Errors: `HadronboxApiError` (`status`, `code`, `message`, `details`, `retryAfterSeconds`, `requestId` — quote it to
  support), `HadronboxRateLimitError`, `HadronboxConnectionError`, `HadronboxConfigError`, `HadronboxTimeoutError`,
  `SandboxStateError`, `CommandExitError`. Error codes are stable; new ones may appear, so fall back to `status`.
- Every endpoint of the public API is also available directly: `hb.sandboxes`, `hb.snapshots`, `hb.ports`,
  `hb.services`, `hb.templates`, `hb.usage`, `hb.me`, …; `readEvents(response.body)` parses a raw output stream.

## Türkçe

```sh
npm install @hadronbox/sdk
export HADRONBOX_API_KEY=...   # panel → API anahtarları
```

```ts
import { HadronboxClient } from '@hadronbox/sdk';

const hb = new HadronboxClient();
await using box = await hb.createSandbox({ name: 'deneme', tools: ['node'] }); // çalışır olana kadar bekler
const sonuc = await box.exec('node -v', { onStdout: (parca) => process.stdout.write(parca), timeoutMs: 60_000 });
await box.files.write('notlar.txt', 'merhaba');
const url = await box.previewUrl(3000); // *.hbox.tr üzerinde özel önizleme bağlantısı
```

- **Makineler:** `createSandbox` (boyut, şablon, snapshot, araçlar, env; varsayılan olarak `running` olana kadar
  bekler), `sandbox(id)`, `pause` / `resume` (yalnız `paused` durumundan), `stop` (kalıcı), `destroy`. `await using`
  ile oluşturulan makine kapsam sonunda silinir.
- **Komut:** `exec` çıktıyı geldikçe `onStdout` / `onStderr` ile verir, çıkış kodunu döner; `timeoutMs` aşılınca
  komut iptal edilir ve `HadronboxTimeoutError` atılır. Sürekli çalışacak süreçler için `services` kullanın.
- **Dosyalar:** `read`, `write`, `upload`, `download`, `list`, `remove` (yollar `/workspace`'e göre). API'de listeleme
  ve silme uç noktası olmadığından `list` / `remove` makinede `find` / `rm` çalıştırır.
- **Diğer:** önizleme portları (`ports`, `previewUrl`), snapshot (`snapshot`), ortam değişkenleri (oluştururken `env`).
- **İstemci:** API anahtarı (`HADRONBOX_API_KEY`), `baseUrl`, `timeoutMs`, 429/5xx ve `Retry-After` ile güvenli
  yeniden deneme, tipli hatalar ve destek için `requestId`.

## Versioning

Semantic versioning, independent of the API version; `0.x` while the API is in beta. See [CHANGELOG.md](CHANGELOG.md).
Licensed under Apache-2.0.
