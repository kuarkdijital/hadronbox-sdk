/// <reference lib="esnext.disposable" preserve="true" />
/**
 * High-level helpers over the generated resources: a machine handle with exec, files, ports, services and snapshots.
 * Nothing here knows an endpoint path; every call goes through the generated resources.
 */
import type { HadronboxClient, HadronboxClientOptions } from './client.js';
import {
  CommandExitError,
  HadronboxApiError,
  HadronboxConnectionError,
  HadronboxTimeoutError,
  SandboxStateError,
  type CommandResult,
} from './errors.js';
import type {
  CreateSandboxDto,
  DesktopActionRequest,
  DesktopActionResult,
  ExposedPort,
  Machine,
  MachineDetail,
  MachineService,
  MachineServiceLogs,
  Snapshot,
  WriteFile,
} from './generated/schema.js';
import { readLines, SseParser, SSE_DATA_ENCODING_HEADER, streamEncoding } from './sse.js';

/** Longest `timeoutMs` of one command (the API caps a command at one hour). */
export const MAX_COMMAND_TIMEOUT_MS = 3_600_000;
/** Extra time the SDK waits beyond a command's `timeoutMs` so the machine can report the kill first. */
export const COMMAND_TIMEOUT_GRACE_MS = 10_000;
/** `files.write` sends text up to this many UTF-8 bytes as JSON; anything larger goes through the raw upload. */
export const MAX_JSON_WRITE_BYTES = 1024 * 1024;

export interface CreateSandboxParams {
  /** `^[a-z0-9][a-z0-9-]{1,39}$`, unique in the organization. */
  readonly name: string;
  /** `small` (default), `medium`, `large` — what your package allows. */
  readonly size?: 'small' | 'medium' | 'large';
  /** Catalogue template (`hb.templates.list()`); default: the default template. Not with `snapshotId`. */
  readonly templateCode?: string;
  /** Open the machine from a snapshot (the whole disk). Not with `templateCode` or `tools`. */
  readonly snapshotId?: string;
  /** Catalogue tools installed in the background after boot, e.g. `['node', 'claude-code']`. */
  readonly tools?: readonly string[];
  /** Environment variables (write-once, encrypted at rest; values are never returned). */
  readonly env?: Readonly<Record<string, string>>;
  readonly autoPause?: boolean;
  readonly idleTimeoutMinutes?: number;
  /** Idempotency key: repeating a create with the same id returns the same machine. */
  readonly sandboxId?: string;
}

export interface WaitOptions {
  /** Default 300 000 ms. */
  readonly timeoutMs?: number;
  /** Default 2 000 ms. */
  readonly pollIntervalMs?: number;
}

export interface CreateSandboxOptions extends WaitOptions {
  /** Wait until the machine is `running` (default true). */
  readonly wait?: boolean;
}

export interface ExecOptions {
  /** Called with each stdout chunk as it arrives (decoded text). */
  readonly onStdout?: (data: string) => void | Promise<void>;
  /** Called with each stderr chunk as it arrives. */
  readonly onStderr?: (data: string) => void | Promise<void>;
  /**
   * Sent to the machine, which kills the command when it passes (1 … 3 600 000 ms). The SDK waits 10 s longer, then
   * cancels the execution and throws HadronboxTimeoutError. Without it the command may run until the API's own limit.
   */
  readonly timeoutMs?: number;
  /** Throw CommandExitError for a non-zero exit code. */
  readonly check?: boolean;
  /** Ends the wait (and cancels the execution in the machine). */
  readonly signal?: AbortSignal;
  /** Longest wait for the next chunk of output (default: the client's `streamIdleTimeoutMs`, 60 s). */
  readonly idleTimeoutMs?: number | null;
}

/** One entry of `files.list`. */
export interface FileEntry {
  readonly name: string;
  readonly path: string;
  readonly type: 'file' | 'dir' | 'symlink' | 'other';
  readonly size: number;
}

export type FileData = Uint8Array | ArrayBuffer | Blob | string;

/** Which client `Sandbox.create` / `Sandbox.connect` use: an existing one, or a new one built from `clientOptions`. */
export interface ClientChoice {
  readonly client?: HadronboxClient;
  readonly clientOptions?: HadronboxClientOptions;
}

const TERMINAL_STATES: ReadonlySet<string> = new Set(['error', 'stopped']);
const FIND_TYPES: Readonly<Record<string, FileEntry['type']>> = { f: 'file', d: 'dir', l: 'symlink' };

/** POSIX shell single-quoting. */
export function shellQuote(value: string): string {
  if (value !== '' && /^[\w@%+=:,./-]+$/.test(value)) return value;
  return `'${value.replace(/'/g, `'"'"'`)}'`;
}

function createBody(params: CreateSandboxParams): CreateSandboxDto {
  const body: Record<string, unknown> = { name: params.name };
  for (const key of ['size', 'templateCode', 'snapshotId', 'autoPause', 'idleTimeoutMinutes', 'sandboxId'] as const) {
    if (params[key] !== undefined) body[key] = params[key];
  }
  if (params.tools !== undefined) body['tools'] = [...params.tools];
  if (params.env !== undefined) body['env'] = Object.entries(params.env).map(([key, value]) => ({ key, value }));
  return body as unknown as CreateSandboxDto;
}

function parseExitCode(data: string): number | null {
  const text = data.trim();
  return /^-?\d+$/.test(text) ? Number(text) : null;
}

function stateError(machine: Machine | MachineDetail): SandboxStateError {
  const reason = machine.statusReason ?? machine.pausedReason ?? null;
  return new SandboxStateError(`machine ${machine.sandboxId} is ${machine.status}${reason ? ` (${reason})` : ''}`, {
    sandboxId: machine.sandboxId,
    status: machine.status,
    reason,
  });
}

async function toBytes(data: FileData): Promise<Uint8Array> {
  if (typeof data === 'string') return new TextEncoder().encode(data);
  if (data instanceof Uint8Array) return data;
  if (data instanceof ArrayBuffer) return new Uint8Array(data);
  return new Uint8Array(await data.arrayBuffer());
}

function listCommand(path: string): string {
  const target = path.startsWith('-') ? `./${path}` : path;
  return `find ${shellQuote(target)} -mindepth 1 -maxdepth 1 -printf '%y\\t%s\\t%f\\0'`;
}

function parseListing(path: string, stdout: string): FileEntry[] {
  const base = path.replace(/\/+$/, '') || '/';
  const entries: FileEntry[] = [];
  for (const record of stdout.split('\0')) {
    if (record === '') continue;
    const [kind = '', size = '0', ...rest] = record.split('\t');
    const name = rest.join('\t');
    const joined = base === '.' ? name : base === '/' ? `/${name}` : `${base}/${name}`;
    entries.push({ name, path: joined, type: FIND_TYPES[kind] ?? 'other', size: Number(size) || 0 });
  }
  return entries.sort((a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0));
}

/**
 * A hadronbox machine. Get one with `client.createSandbox()`, `client.sandbox(id)`, `Sandbox.create()` or
 * `Sandbox.connect()`. With `await using` the machine is deleted when the scope ends (machines from `connect` are kept
 * unless `destroyOnDispose` is set).
 */
export class Sandbox {
  readonly client: HadronboxClient;
  /** Last known state; `refresh()` updates it. */
  info: Machine | MachineDetail;
  /** Whether `[Symbol.asyncDispose]` deletes the machine. */
  destroyOnDispose: boolean;
  readonly files: SandboxFiles;
  readonly ports: SandboxPorts;
  readonly services: SandboxServices;
  /** Desktop automation (computer use) of a desktop machine: screenshots and mouse / keyboard actions. */
  readonly desktop: SandboxDesktop;

  constructor(client: HadronboxClient, info: Machine | MachineDetail, options: { destroyOnDispose?: boolean } = {}) {
    this.client = client;
    this.info = info;
    this.destroyOnDispose = options.destroyOnDispose ?? true;
    this.files = new SandboxFiles(this);
    this.ports = new SandboxPorts(this);
    this.services = new SandboxServices(this);
    this.desktop = new SandboxDesktop(this);
  }

  get id(): string {
    return this.info.sandboxId;
  }

  get status(): string {
    return this.info.status;
  }

  /** Create a machine with a new client (`HADRONBOX_API_KEY` unless `apiKey` is given), or with `options.client`. */
  static async create(params: CreateSandboxParams, options: CreateSandboxOptions & ClientChoice = {}): Promise<Sandbox> {
    const client = options.client ?? (await newClient(options.clientOptions));
    return Sandbox.createWith(client, params, options);
  }

  /** Handle of an existing machine (kept on dispose by default). */
  static async connect(id: string, options: ClientChoice = {}): Promise<Sandbox> {
    const client = options.client ?? (await newClient(options.clientOptions));
    return Sandbox.connectWith(client, id);
  }

  /** @internal */
  static async createWith(
    client: HadronboxClient,
    params: CreateSandboxParams,
    options: CreateSandboxOptions = {},
  ): Promise<Sandbox> {
    const { data } = await client.sandboxes.create(createBody(params));
    const sandbox = new Sandbox(client, data);
    if (options.wait ?? true) await sandbox.waitUntilRunning(options);
    return sandbox;
  }

  /** @internal */
  static async connectWith(client: HadronboxClient, id: string): Promise<Sandbox> {
    const { data } = await client.sandboxes.get(id);
    return new Sandbox(client, data, { destroyOnDispose: false });
  }

  async refresh(): Promise<this> {
    this.info = (await this.client.sandboxes.get(this.id)).data;
    return this;
  }

  /** Poll until `running`. Throws SandboxStateError (error/stopped) or HadronboxTimeoutError. */
  async waitUntilRunning(options: WaitOptions = {}): Promise<this> {
    const timeoutMs = options.timeoutMs ?? 300_000;
    const interval = options.pollIntervalMs ?? 2_000;
    const deadline = Date.now() + timeoutMs;
    for (;;) {
      if (this.status === 'running') return this;
      if (TERMINAL_STATES.has(this.status)) throw stateError(this.info);
      if (Date.now() >= deadline)
        throw new HadronboxTimeoutError(`machine ${this.id} is still ${this.status} after ${timeoutMs} ms`);
      await this.client.sleep(Math.min(interval, Math.max(0, deadline - Date.now())));
      await this.refresh();
    }
  }

  /** Pause (compute stops; the disk stays). `resume()` continues it. */
  async pause(): Promise<this> {
    this.info = (await this.client.sandboxes.pause(this.id)).data;
    return this;
  }

  async resume(): Promise<this> {
    this.info = (await this.client.sandboxes.resume(this.id)).data;
    return this;
  }

  /** Stop for good: a stopped machine cannot be resumed (use `pause()` to continue later). */
  async stop(): Promise<this> {
    this.info = (await this.client.sandboxes.stop(this.id)).data;
    return this;
  }

  /** Delete the machine; an already deleted one (404 SANDBOX_NOT_FOUND) is not an error. */
  async destroy(): Promise<void> {
    try {
      this.info = (await this.client.sandboxes.destroy(this.id)).data;
    } catch (error) {
      if (!(error instanceof HadronboxApiError && error.code === 'SANDBOX_NOT_FOUND')) throw error;
    }
  }

  async [Symbol.asyncDispose](): Promise<void> {
    if (this.destroyOnDispose) await this.destroy();
  }

  /**
   * Run a shell command in `/workspace` and wait for it; output reaches the callbacks as it arrives. stdin is not
   * connected. The output stream uses the exact (JSON) data encoding when the API confirms it.
   */
  async exec(command: string, options: ExecOptions = {}): Promise<CommandResult> {
    const { timeoutMs } = options;
    if (
      timeoutMs !== undefined &&
      (!Number.isInteger(timeoutMs) || timeoutMs < 1 || timeoutMs > MAX_COMMAND_TIMEOUT_MS)
    ) {
      throw new RangeError(`timeoutMs must be an integer between 1 and ${MAX_COMMAND_TIMEOUT_MS}`);
    }
    const started = (
      await this.client.sandboxes.exec(
        this.id,
        { command, ...(timeoutMs === undefined ? {} : { timeoutMs }) },
        { signal: options.signal },
      )
    ).data;
    const deadline = new AbortController();
    const timer =
      timeoutMs === undefined
        ? undefined
        : setTimeout(() => deadline.abort(new Error('deadline')), timeoutMs + COMMAND_TIMEOUT_GRACE_MS);
    const signal = options.signal ? AbortSignal.any([options.signal, deadline.signal]) : deadline.signal;
    const stdout: string[] = [];
    const stderr: string[] = [];
    let exitCode: number | null | undefined;
    try {
      const response = await this.client.sandboxes.streamOutput(this.id, started.executionId, {
        signal,
        headers: { [SSE_DATA_ENCODING_HEADER]: 'json' },
        ...(options.idleTimeoutMs === undefined ? {} : { idleTimeoutMs: options.idleTimeoutMs }),
      });
      const parser = new SseParser(streamEncoding(response.headers));
      lines: for await (const line of readLines(response.body)) {
        const event = parser.feed(line);
        if (!event) continue;
        if (event.event === 'stdout') {
          stdout.push(event.data);
          await options.onStdout?.(event.data);
        } else if (event.event === 'stderr') {
          stderr.push(event.data);
          await options.onStderr?.(event.data);
        } else if (event.event === 'exit') {
          exitCode = parseExitCode(event.data);
          break lines;
        } else if (event.event === 'error') {
          throw new HadronboxConnectionError(
            'sandboxes.streamOutput: the output stream reported an error',
            'sandboxes.streamOutput',
            undefined,
          );
        }
      }
      if (exitCode === undefined) {
        const last = parser.flush();
        if (last?.event === 'exit') exitCode = parseExitCode(last.data);
      }
    } catch (error) {
      if (deadline.signal.aborted || options.signal?.aborted) {
        await this.#cancel(started.executionId);
        if (deadline.signal.aborted && !options.signal?.aborted) {
          throw new HadronboxTimeoutError(`command did not finish within ${timeoutMs} ms (execution cancelled)`);
        }
      }
      throw error;
    } finally {
      if (timer !== undefined) clearTimeout(timer);
    }
    if (exitCode === undefined) {
      throw new HadronboxConnectionError(
        'sandboxes.streamOutput: the output stream ended without an exit status',
        'sandboxes.streamOutput',
        undefined,
      );
    }
    const result: CommandResult = {
      exitCode,
      stdout: stdout.join(''),
      stderr: stderr.join(''),
      executionId: started.executionId,
    };
    if (options.check && result.exitCode !== 0) throw new CommandExitError(result);
    return result;
  }

  async #cancel(executionId: string): Promise<void> {
    try {
      await this.client.sandboxes.cancelExecution(this.id, executionId, { timeoutMs: 10_000 });
    } catch {
      // Best effort: the machine-side timeout still ends the command.
    }
  }

  /** Take a snapshot (the whole disk); by default wait until it is `ready` (`failed` throws). */
  async snapshot(name: string, options: WaitOptions & { wait?: boolean } = {}): Promise<Snapshot> {
    let snapshot = (await this.client.snapshots.create({ sandboxId: this.id, name })).data;
    if (options.wait === false) return snapshot;
    const timeoutMs = options.timeoutMs ?? 900_000;
    const interval = options.pollIntervalMs ?? 5_000;
    const deadline = Date.now() + timeoutMs;
    while (snapshot.status !== 'ready') {
      if (snapshot.status === 'failed') {
        throw new SandboxStateError(
          `snapshot ${snapshot.snapshotId} failed${snapshot.statusReason ? ` (${snapshot.statusReason})` : ''}`,
          {
            sandboxId: this.id,
            status: 'failed',
            reason: snapshot.statusReason,
          },
        );
      }
      if (Date.now() >= deadline) {
        throw new HadronboxTimeoutError(
          `snapshot ${snapshot.snapshotId} is still ${snapshot.status} after ${timeoutMs} ms`,
        );
      }
      await this.client.sleep(Math.min(interval, Math.max(0, deadline - Date.now())));
      const page = await this.client.snapshots.list({ search: name, limit: 100 });
      const current = page.data.find((item) => item.snapshotId === snapshot.snapshotId);
      if (!current)
        throw new SandboxStateError(`snapshot ${snapshot.snapshotId} is gone`, {
          sandboxId: this.id,
          status: 'deleted',
        });
      snapshot = current;
    }
    return snapshot;
  }

  /** URL of the machine's preview port (exposed first if it is not yet). Preview links are private. */
  async previewUrl(port: number, options: { label?: string } = {}): Promise<string> {
    return (await this.ports.getOrExpose(port, options)).url;
  }
}

async function newClient(options: HadronboxClientOptions = {}): Promise<HadronboxClient> {
  // Imported lazily: client.ts imports this module for createSandbox().
  const { HadronboxClient } = await import('./client.js');
  return new HadronboxClient(options);
}

/** File helpers. Paths are relative to `/workspace` (the API does not allow leaving it). */
export class SandboxFiles {
  readonly #sandbox: Sandbox;

  constructor(sandbox: Sandbox) {
    this.#sandbox = sandbox;
  }

  /** A UTF-8 text file. */
  async read(path: string): Promise<string> {
    return (await this.#sandbox.client.sandboxes.readFile(this.#sandbox.id, { path })).data.content;
  }

  /** Any file as bytes (up to 100 MiB). */
  readBytes(path: string): Promise<Uint8Array> {
    return this.#sandbox.client.sandboxes.downloadFile(this.#sandbox.id, { path });
  }

  /** Create or replace a file (parent directories are created). Text up to 1 MiB goes as JSON, else raw upload. */
  async write(path: string, content: string | Uint8Array): Promise<WriteFile> {
    if (typeof content === 'string' && new TextEncoder().encode(content).byteLength <= MAX_JSON_WRITE_BYTES) {
      return (await this.#sandbox.client.sandboxes.writeFile(this.#sandbox.id, { content }, { path })).data;
    }
    return this.upload(path, content);
  }

  /** Upload bytes, an ArrayBuffer, a Blob or text (up to 100 MiB; replaces the file atomically). */
  async upload(path: string, data: FileData): Promise<WriteFile> {
    const bytes = await toBytes(data);
    return (await this.#sandbox.client.sandboxes.uploadFile(this.#sandbox.id, bytes, { path })).data;
  }

  /** The file's bytes (alias of `readBytes`). */
  download(path: string): Promise<Uint8Array> {
    return this.readBytes(path);
  }

  /** Entries of a directory (runs `find` in the machine; the API has no listing endpoint). */
  async list(path = '.'): Promise<FileEntry[]> {
    const result = await this.#sandbox.exec(listCommand(path), { timeoutMs: 60_000, check: true });
    return parseListing(path, result.stdout);
  }

  /** Delete a file (`recursive`: a directory tree). Runs `rm` in the machine; a missing path is fine. */
  async remove(path: string, options: { recursive?: boolean } = {}): Promise<void> {
    await this.#sandbox.exec(`rm ${options.recursive ? '-rf' : '-f'} -- ${shellQuote(path)}`, {
      timeoutMs: 120_000,
      check: true,
    });
  }
}

/** Preview ports (`https://<port>-<random>.hbox.tr`, private access). */
export class SandboxPorts {
  readonly #sandbox: Sandbox;

  constructor(sandbox: Sandbox) {
    this.#sandbox = sandbox;
  }

  async list(): Promise<ExposedPort[]> {
    return (await this.#sandbox.client.ports.list(this.#sandbox.id)).data;
  }

  async expose(port: number, options: { label?: string; autoWake?: boolean } = {}): Promise<ExposedPort> {
    return (await this.#sandbox.client.ports.expose(this.#sandbox.id, { port, ...options })).data;
  }

  async getOrExpose(port: number, options: { label?: string } = {}): Promise<ExposedPort> {
    const existing = (await this.list()).find((item) => item.port === port);
    return existing ?? this.expose(port, options);
  }

  async remove(portId: string): Promise<void> {
    await this.#sandbox.client.ports.remove(this.#sandbox.id, portId);
  }
}

/** Background services: supervised commands that keep running and restart on exit. */
export class SandboxServices {
  readonly #sandbox: Sandbox;

  constructor(sandbox: Sandbox) {
    this.#sandbox = sandbox;
  }

  async list(): Promise<MachineService[]> {
    return (await this.#sandbox.client.services.list(this.#sandbox.id)).data;
  }

  async create(
    name: string,
    command: string,
    options: { cwd?: string; restart?: 'always' | 'on-failure'; enabled?: boolean } = {},
  ): Promise<MachineService> {
    return (await this.#sandbox.client.services.create(this.#sandbox.id, { name, command, ...options })).data;
  }

  async start(name: string): Promise<MachineService> {
    return (await this.#sandbox.client.services.start(this.#sandbox.id, name)).data;
  }

  async stop(name: string): Promise<MachineService> {
    return (await this.#sandbox.client.services.stop(this.#sandbox.id, name)).data;
  }

  async restart(name: string): Promise<MachineService> {
    return (await this.#sandbox.client.services.restart(this.#sandbox.id, name)).data;
  }

  async logs(name: string, options: { tail?: number } = {}): Promise<MachineServiceLogs> {
    return (await this.#sandbox.client.services.logs(this.#sandbox.id, name, options)).data;
  }

  async delete(name: string): Promise<void> {
    await this.#sandbox.client.services.delete(this.#sandbox.id, name);
  }
}

/** A desktop screenshot: the PNG bytes and the image size (read from the PNG header). */
export interface DesktopScreenshot {
  readonly data: Uint8Array;
  readonly width: number;
  readonly height: number;
  /** The PNG as base64 (e.g. for an `image` content block of a model request). */
  base64(): string;
}

export type DesktopAction = DesktopActionRequest['action'];
export type ScrollDirection = NonNullable<DesktopActionRequest['direction']>;

/** Width and height from the PNG IHDR chunk; throws when the bytes are not a PNG. */
export function pngSize(data: Uint8Array): { width: number; height: number } {
  const signature = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (data.byteLength < 24 || signature.some((byte, index) => data[index] !== byte)) {
    throw new TypeError('screenshot is not a PNG image');
  }
  const view = new DataView(data.buffer, data.byteOffset, data.byteLength);
  return { width: view.getUint32(16), height: view.getUint32(20) };
}

/** Base64 of bytes without Node's Buffer (works in browsers, Deno, Bun and Node). */
export function toBase64(data: Uint8Array): string {
  let binary = '';
  for (let offset = 0; offset < data.byteLength; offset += 0x8000) {
    binary += String.fromCharCode(...data.subarray(offset, offset + 0x8000));
  }
  return btoa(binary);
}

/**
 * Desktop automation of a desktop machine (computer use): screenshots and one mouse / keyboard action per call. The
 * action set follows Anthropic's computer-use tool. Coordinates are always full-size screen pixels (1280×800 on the
 * default desktop); a screenshot taken with `scale` < 100 is smaller, so multiply its coordinates by 100 / scale.
 * Needs a running machine created from a desktop template; errors: DESKTOP_NOT_AVAILABLE,
 * DESKTOP_AUTOMATION_UNSUPPORTED (recreate the machine), DESKTOP_AUTOMATION_DISABLED.
 */
export class SandboxDesktop {
  readonly #sandbox: Sandbox;

  constructor(sandbox: Sandbox) {
    this.#sandbox = sandbox;
  }

  /** PNG of the screen; `scale` 10–100 (percent) downsizes it. Never stored or logged by the API. */
  async screenshot(options: { scale?: number } = {}): Promise<DesktopScreenshot> {
    const data = await this.#sandbox.client.desktop.screenshot(
      this.#sandbox.id,
      options.scale === undefined ? undefined : { scale: options.scale },
    );
    const { width, height } = pngSize(data);
    return { data, width, height, base64: () => toBase64(data) };
  }

  /** One raw action (`{ action: 'click', x, y }`, `{ action: 'type', text }`, ...). */
  async action(request: DesktopActionRequest): Promise<DesktopActionResult> {
    return (await this.#sandbox.client.desktop.action(this.#sandbox.id, request)).data;
  }

  /** Left click (at x, y, or where the pointer is). `button` / `clicks` pick right / middle and double / triple. */
  async click(
    x?: number,
    y?: number,
    options: { button?: 'left' | 'right' | 'middle'; clicks?: 1 | 2 | 3 } = {},
  ): Promise<DesktopActionResult> {
    const button = options.button ?? 'left';
    const clicks = options.clicks ?? 1;
    let action: DesktopAction = 'click';
    if (button === 'right') action = 'right_click';
    else if (button === 'middle') action = 'middle_click';
    else if (clicks === 2) action = 'double_click';
    else if (clicks === 3) action = 'triple_click';
    return this.action({ action, ...position(x, y) });
  }

  async doubleClick(x?: number, y?: number): Promise<DesktopActionResult> {
    return this.click(x, y, { clicks: 2 });
  }

  async move(x: number, y: number): Promise<DesktopActionResult> {
    return this.action({ action: 'move', x, y });
  }

  async drag(from: { x: number; y: number }, to: { x: number; y: number }): Promise<DesktopActionResult> {
    return this.action({ action: 'drag', startX: from.x, startY: from.y, x: to.x, y: to.y });
  }

  /** Types text (up to 1000 characters; printable characters, newline and tab). */
  async type(text: string): Promise<DesktopActionResult> {
    return this.action({ action: 'type', text });
  }

  /** X keysym combo(s): `Return`, `ctrl+l`, `ctrl+a BackSpace`. */
  async key(keys: string): Promise<DesktopActionResult> {
    return this.action({ action: 'key', keys });
  }

  async scroll(
    direction: ScrollDirection,
    options: { amount?: number; x?: number; y?: number } = {},
  ): Promise<DesktopActionResult> {
    return this.action({
      action: 'scroll',
      direction,
      ...(options.amount === undefined ? {} : { amount: options.amount }),
      ...position(options.x, options.y),
    });
  }

  async cursorPosition(): Promise<{ x: number; y: number }> {
    const result = await this.action({ action: 'cursor_position' });
    if (!result.cursor) throw new TypeError('the API returned no cursor position');
    return { x: result.cursor.x, y: result.cursor.y };
  }

  /** Waits on the API side (≤ 10 000 ms), e.g. for a page to load before the next screenshot. */
  async wait(durationMs: number): Promise<DesktopActionResult> {
    return this.action({ action: 'wait', durationMs });
  }
}

function position(x: number | undefined, y: number | undefined): { x?: number; y?: number } {
  if (x === undefined && y === undefined) return {};
  if (x === undefined || y === undefined) throw new TypeError('give both x and y, or neither');
  return { x, y };
}
