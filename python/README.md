# hadronbox

Official Python SDK for the [hadronbox.tr](https://hadronbox.tr) API: isolated cloud machines (microVMs) for AI agents
and code execution. Sync and async clients on [httpx](https://www.python-httpx.org/), typed (`py.typed`),
Python >= 3.10.

[English](#english) · [Türkçe](#türkçe) · [Docs](https://hadronbox.tr/docs/sdk) · [API reference](https://hadronbox.tr/docs/api)

## English

```sh
pip install hadronbox
export HADRONBOX_API_KEY=...   # panel → API keys
```

```python
import sys
from hadronbox import Hadronbox

with Hadronbox() as hb:  # api_key=... or HADRONBOX_API_KEY
    # Waits until the machine is running; leaving the block deletes it.
    with hb.create_sandbox("demo", size="small", tools=["node"]) as box:
        result = box.exec(
            "npm --version",
            on_stdout=sys.stdout.write,
            on_stderr=sys.stderr.write,
            timeout=60,
        )
        print(result.exit_code)

        box.files.write("app/index.html", "<h1>hello</h1>")
        print(box.files.list("app"))

        box.services.create("web", "npx -y serve -l 3000 app")
        print(box.preview_url(3000))  # private preview link on *.hbox.tr
```

Async:

```python
import asyncio
from hadronbox import AsyncHadronbox

async def main() -> None:
    async with AsyncHadronbox() as hb:
        box = await hb.create_sandbox("demo")
        try:
            result = await box.exec("uname -a", on_stdout=print)
            print(result.exit_code)
        finally:
            await box.destroy()

asyncio.run(main())
```

### Machines

- `hb.create_sandbox(name, *, size, template_code, snapshot_id, tools, env, auto_pause, idle_timeout_minutes,
sandbox_id, wait=True, wait_timeout=300, poll_interval=2)`. A machine that ends in `error`/`stopped` raises
  `SandboxStateError`, a slow one `HadronboxTimeoutError`.
- `hb.sandbox(id)`: handle of an existing machine (not deleted when a `with` block ends).
- `box.refresh()`, `pause()`, `resume()` (only from `paused`), `stop()` (final), `destroy()`.
- List machines with `hb.sandboxes.list(status=..., limit=..., page=...)`.

### Commands

`box.exec(command, *, on_stdout, on_stderr, timeout, check, idle_timeout)` runs a shell command in `/workspace` and
returns `CommandResult(exit_code, stdout, stderr, execution_id)`. Output reaches the callbacks as it arrives (in the
async client they may be coroutines). `timeout` (seconds, ≤ 3600) is enforced by the machine; the SDK waits 10 s
longer, then cancels the execution and raises `HadronboxTimeoutError`. `check=True` raises `CommandExitError` for a
non-zero exit code. stdin is not connected.

Long-running processes belong in **services**: `box.services.create(name, command, cwd=..., restart=..., enabled=...)`,
`start`, `stop`, `restart`, `logs(name, tail=...)`, `list`, `delete`.

### Files, ports, snapshots

- `box.files.read`, `read_bytes`, `write` (text ≤ 1 MiB as JSON, otherwise raw upload), `upload` (bytes, a path or a
  binary file object; ≤ 100 MiB), `download(path, destination=None)`, `list(path)`, `remove(path, recursive=False)`.
  Paths are relative to `/workspace`. The API has no listing/deleting endpoint, so `list` and `remove` run
  `find` / `rm` in the machine.
- `box.ports.expose(port, label=..., auto_wake=...)`, `list`, `get_or_expose`, `remove(port_id)`, `box.preview_url(port)`.
- `box.snapshot(name, wait=True)` snapshots the whole disk and waits for `ready`; start a machine from it with
  `create_sandbox(name, snapshot_id=...)`. Manage snapshots with `hb.snapshots.list/delete`.
- Environment variables are set once at create (`env={...}`); the public API has no separate secrets endpoint.

### Desktop (computer use)

- On a running desktop machine: `box.desktop.screenshot(scale=None)` → `DesktopScreenshot(data, width, height)` with
  `.base64()`, `box.desktop.action("click", x=..., y=...)` and the shortcuts `click`, `double_click`, `move`, `drag`,
  `type`, `key`, `scroll`, `cursor_position`, `wait` (the Anthropic computer use action set). Coordinates are full-size
  screen pixels. The async client has the same methods.

### Client

- `Hadronbox(api_key=None, *, base_url, timeout, max_retries, max_retry_delay, stream_idle_timeout, http_client)`.
  Base URL: option, `HADRONBOX_BASE_URL`, default `https://api.hadronbox.tr/v1`. Pass your own `httpx.Client`
  (`AsyncHadronbox`: `httpx.AsyncClient`) for proxies or custom TLS; redirects are never followed.
- Retries: 429 on every method honouring `Retry-After`; 503 with `Retry-After` and network errors only where repeating
  is safe. Each attempt is bounded by `timeout` (seconds, default 30).
- Errors: `HadronboxApiError` (`status`, `code`, `message`, `details`, `retry_after`, `request_id` — quote it to
  support), `HadronboxRateLimitError`, `HadronboxConnectionError`, `HadronboxConfigError`, `HadronboxTimeoutError`,
  `SandboxStateError`, `CommandExitError`. Error codes are stable; new ones may appear, so fall back to `status`.
- Every endpoint of the public API is also available directly (`hb.sandboxes`, `hb.snapshots`, `hb.ports`,
  `hb.services`, `hb.templates`, `hb.usage`, `hb.me`, …) with frozen dataclass models; `iter_events` parses a raw
  output stream.

## Türkçe

```sh
pip install hadronbox
export HADRONBOX_API_KEY=...   # panel → API anahtarları
```

```python
from hadronbox import Hadronbox

with Hadronbox() as hb, hb.create_sandbox("deneme", tools=["python"]) as box:  # çalışır olana kadar bekler
    sonuc = box.exec("python3 -V", on_stdout=print, timeout=60)
    box.files.write("notlar.txt", "merhaba")
    url = box.preview_url(8000)  # *.hbox.tr üzerinde özel önizleme bağlantısı
```

- **Makineler:** `create_sandbox` (boyut, şablon, snapshot, araçlar, env; varsayılan olarak `running` olana kadar
  bekler), `sandbox(id)`, `pause` / `resume` (yalnız `paused` durumundan), `stop` (kalıcı), `destroy`. `with` bloğu
  bitince oluşturulan makine silinir.
- **Komut:** `exec` çıktıyı geldikçe `on_stdout` / `on_stderr` ile verir, çıkış kodunu döner; `timeout` aşılınca komut
  iptal edilir ve `HadronboxTimeoutError` yükseltilir. Sürekli çalışacak süreçler için `services` kullanın.
- **Dosyalar:** `read`, `write`, `upload`, `download`, `list`, `remove` (yollar `/workspace`'e göre). API'de listeleme
  ve silme uç noktası olmadığından `list` / `remove` makinede `find` / `rm` çalıştırır.
- **Eşzamansız:** `AsyncHadronbox` aynı yardımcıları `await` ile sunar.
- **İstemci:** API anahtarı (`HADRONBOX_API_KEY`), `base_url`, `timeout`, 429/5xx ve `Retry-After` ile güvenli yeniden
  deneme, tipli hatalar ve destek için `request_id`.

## Versioning

Semantic versioning, independent of the API version; `0.x` while the API is in beta. See [CHANGELOG.md](CHANGELOG.md).
Licensed under Apache-2.0.
