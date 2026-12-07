/**
 * A small stateful fake of the public API for the high-level helpers, used as the client's `fetch` (no network). It
 * answers only what the helpers use and records every request, so tests assert behaviour and wire format.
 */

const TS = '2026-12-06T12:00:00.000Z';

export type SseEvent = readonly [event: string, data: string] | readonly [':'];

export interface RecordedRequest {
  readonly method: string;
  readonly url: URL;
  readonly headers: Headers;
  readonly body: string | Uint8Array | undefined;
}

export function machine(sandboxId: string, name: string, status: string, extra: Record<string, unknown> = {}) {
  return {
    sandboxId,
    name,
    status,
    statusReason: null,
    goldenImage: 'hadronbox/terminal',
    imageTag: null,
    imageKind: 'terminal',
    displayGeometry: null,
    vcpuCount: 2,
    memoryMib: 2048,
    lastActiveAt: null,
    organizationId: 'org_1',
    ownerUserId: 'usr_1',
    createdAt: TS,
    updatedAt: TS,
    deletedAt: null,
    size: 'small',
    diskMib: 10240,
    autoPause: true,
    idleTimeoutMinutes: 15,
    templateCode: 'standard',
    sourceSnapshotId: null,
    runningSince: null,
    pausedReason: null,
    source: { type: 'template', ref: 't:standard', label: 'Standard' },
    workspace: 'persistent',
    workspaceSizeMib: 20480,
    workspaceRequestedSizeMib: null,
    ...extra,
  };
}

export function sse(events: readonly SseEvent[], encoding: 'json' | 'escaped' = 'json'): string {
  return events
    .map((event) => {
      if (event[0] === ':') return ': ping\n\n';
      const [kind, data] = event as readonly [string, string];
      const value = encoding === 'json' ? JSON.stringify(data) : data.replace(/\n/g, '\\n');
      return `event: ${kind}\ndata: ${value}\n\n`;
    })
    .join('');
}

/** A minimal PNG header (signature + IHDR size) — enough for the SDK's size parsing. */
export function fakePng(width: number, height: number): Uint8Array {
  const png = new Uint8Array(40);
  png.set([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  const view = new DataView(png.buffer);
  view.setUint32(16, width);
  view.setUint32(20, height);
  return png;
}

function json(status: number, body: unknown, headers: Record<string, string> = {}): Response {
  return new Response(status === 204 ? null : JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json', 'x-request-id': 'req_1', ...headers },
  });
}

/** Body in 7-byte chunks so line and event boundaries fall inside reads. */
function chunked(text: string, headers: Record<string, string>, hang = false, signal?: AbortSignal): Response {
  const bytes = new TextEncoder().encode(text);
  let offset = 0;
  const body = new ReadableStream<Uint8Array>({
    start(controller) {
      // Like fetch: aborting the request errors the body.
      signal?.addEventListener('abort', () => controller.error(signal.reason));
    },
    pull(controller) {
      if (offset >= bytes.length) {
        if (!hang) controller.close();
        return hang ? new Promise<void>(() => undefined) : undefined;
      }
      controller.enqueue(bytes.slice(offset, offset + 7));
      offset += 7;
      return undefined;
    },
  });
  return new Response(body, { status: 200, headers });
}

/** The API key the fake accepts (a test value, not a credential). */
export const FAKE_API_KEY = 'hb_live_fake';

export class FakeApi {
  readonly requests: RecordedRequest[] = [];
  readonly machines = new Map<string, Record<string, unknown>>();
  readonly polls = new Map<string, number>();
  pollsUntilRunning = 1;
  finalStatus = 'running';
  readonly executions = new Map<string, string>();
  readonly cancelled: string[] = [];
  readonly desktopActions: Array<Record<string, unknown>> = [];
  readonly files = new Map<string, Uint8Array>();
  ports: Record<string, unknown>[] = [];
  readonly snapshots: Record<string, unknown>[] = [];
  snapshotPolls = 0;
  readonly services = new Map<string, Record<string, unknown>>();
  readonly commands = new Map<string, readonly SseEvent[]>();
  /** Commands whose output stream never ends (for timeouts). */
  readonly hanging = new Set<string>();
  jsonEncoding = true;

  readonly fetch = async (input: string, init: RequestInit): Promise<Response> => {
    const url = new URL(input);
    const headers = new Headers(init.headers);
    const raw = init.body as string | Uint8Array | undefined;
    this.requests.push({ method: init.method ?? 'GET', url, headers, body: raw });
    if (init.signal?.aborted) throw init.signal.reason;
    return this.handle(init.method ?? 'GET', url, headers, raw, init.signal ?? undefined);
  };

  paths(): string[] {
    return this.requests.map((r) => `${r.method} ${r.url.pathname}`);
  }

  ok(data: unknown, status = 200): Response {
    return json(status, { data, meta: { timestamp: TS } });
  }

  error(status: number, code: string, message = 'failed'): Response {
    return json(status, { statusCode: status, error: 'Err', code, message }, { 'x-request-id': 'req_err' });
  }

  handle(
    method: string,
    url: URL,
    headers: Headers,
    raw: string | Uint8Array | undefined,
    signal?: AbortSignal,
  ): Response {
    if (headers.get('authorization') !== `Bearer ${FAKE_API_KEY}`) return this.error(401, 'INVALID_API_KEY');
    const path = url.pathname;
    const body =
      headers.get('content-type') === 'application/json' && typeof raw === 'string' ? JSON.parse(raw) : undefined;

    if (method === 'POST' && path === '/v1/sandboxes') {
      const sid = (body.sandboxId as string | undefined) ?? `sbx_${this.machines.size + 1}`;
      this.machines.set(sid, machine(sid, body.name, 'creating', { size: body.size ?? 'small' }));
      this.polls.set(sid, 0);
      return this.ok(this.machines.get(sid), 201);
    }
    if (path === '/v1/snapshots' && method === 'POST') {
      const snap = {
        snapshotId: `snp_${this.snapshots.length + 1}`,
        name: body.name,
        ref: `s:${body.name}`,
        status: 'creating',
        statusReason: null,
        sourceMachine: null,
        templateCode: 'standard',
        imageKind: 'terminal',
        sizeBytes: null,
        createdAt: TS,
        readyAt: null,
      };
      this.snapshots.push(snap);
      return this.ok(snap, 202);
    }
    if (path === '/v1/snapshots' && method === 'GET') {
      this.snapshotPolls += 1;
      if (this.snapshotPolls >= 2) for (const snap of this.snapshots) snap['status'] = 'ready';
      return json(200, {
        data: this.snapshots,
        pagination: { page: 1, limit: 100, total: this.snapshots.length, totalPages: 1 },
        meta: { timestamp: TS },
      });
    }
    const match = /^\/v1\/sandboxes\/([^/]+)(\/.*)?$/.exec(path);
    if (!match) return this.error(404, 'NOT_FOUND');
    const sid = match[1] as string;
    const rest = match[2] ?? '';
    const current = this.machines.get(sid);
    if (!current) return this.error(404, 'SANDBOX_NOT_FOUND', 'Sandbox not found');

    if (method === 'GET' && rest === '') {
      const polls = (this.polls.get(sid) ?? 0) + 1;
      this.polls.set(sid, polls);
      if (current['status'] === 'creating' && polls >= this.pollsUntilRunning) {
        current['status'] = this.finalStatus;
        if (this.finalStatus === 'error') current['statusReason'] = 'boot failed';
      }
      return this.ok({ ...current, envKeys: [] });
    }
    const transitions: Record<string, string> = {
      '/pause': 'paused',
      '/resume': 'running',
      '/stop': 'stopped',
      '/destroy': 'stopped',
    };
    if (method === 'POST' && rest in transitions) {
      current['status'] = transitions[rest];
      const result = { ...current };
      if (rest === '/destroy') this.machines.delete(sid);
      return this.ok(result, 201);
    }
    if (method === 'POST' && rest === '/exec') {
      const eid = `exe_${this.executions.size + 1}`;
      this.executions.set(eid, body.command);
      return this.ok({ executionId: eid, pid: 42 }, 201);
    }
    const exe = /^\/executions\/([^/]+)\/(output|cancel)$/.exec(rest);
    if (exe) {
      const eid = exe[1] as string;
      if (exe[2] === 'cancel') {
        this.cancelled.push(eid);
        return this.ok({ executionId: eid, cancelled: true }, 201);
      }
      const command = this.executions.get(eid) as string;
      const jsonMode = this.jsonEncoding && headers.get('x-sse-data-encoding') === 'json';
      const responseHeaders: Record<string, string> = { 'content-type': 'text/event-stream' };
      if (jsonMode) responseHeaders['x-sse-data-encoding'] = 'json';
      const events = this.commands.get(command) ?? this.builtin(command);
      return chunked(sse(events, jsonMode ? 'json' : 'escaped'), responseHeaders, this.hanging.has(command), signal);
    }
    if (rest === '/files') {
      const filePath = url.searchParams.get('path') as string;
      if (method === 'GET') {
        const content = this.files.get(filePath);
        if (!content) return this.error(404, 'NOT_FOUND', 'no such file');
        return this.ok({ path: filePath, content: new TextDecoder().decode(content) });
      }
      this.files.set(filePath, new TextEncoder().encode(body.content));
      return this.ok({ path: filePath, bytesWritten: this.files.get(filePath)?.byteLength });
    }
    if (rest === '/files/raw') {
      const filePath = url.searchParams.get('path') as string;
      if (method === 'GET') {
        return new Response(this.files.get(filePath) as Uint8Array<ArrayBuffer>, {
          headers: { 'content-type': 'application/octet-stream' },
        });
      }
      if (headers.get('content-type') !== 'application/octet-stream') return this.error(400, 'VALIDATION');
      this.files.set(filePath, raw as Uint8Array);
      return this.ok({ path: filePath, bytesWritten: (raw as Uint8Array).byteLength });
    }
    if (rest === '/desktop/screenshot' && method === 'GET') {
      if (current['imageKind'] !== 'desktop') return this.error(409, 'DESKTOP_NOT_AVAILABLE', 'not a desktop');
      return new Response(fakePng(1280, 800) as Uint8Array<ArrayBuffer>, { headers: { 'content-type': 'image/png' } });
    }
    if (rest === '/desktop/actions' && method === 'POST') {
      if (current['imageKind'] !== 'desktop') return this.error(409, 'DESKTOP_NOT_AVAILABLE', 'not a desktop');
      this.desktopActions.push(body);
      return this.ok(
        body.action === 'cursor_position' ? { action: body.action, cursor: { x: 11, y: 22 } } : { action: body.action },
      );
    }
    if (rest === '/ports' && method === 'GET') return this.ok(this.ports);
    if (rest === '/ports' && method === 'POST') {
      const port = {
        id: `prt_${body.port}`,
        sandboxId: sid,
        port: body.port,
        url: `https://${body.port}-abc123.hbox.tr`,
        access: 'private',
        autoWake: body.autoWake ?? true,
        label: body.label ?? null,
        blocked: false,
        createdAt: TS,
      };
      this.ports.push(port);
      return this.ok(port, 201);
    }
    const portMatch = /^\/ports\/([^/]+)$/.exec(rest);
    if (portMatch && method === 'DELETE') {
      this.ports = this.ports.filter((p) => p['id'] !== portMatch[1]);
      return new Response(null, { status: 204 });
    }
    if (rest === '/services' && method === 'POST') {
      const svc = this.service(body.name, body.command, body.enabled ?? true);
      this.services.set(body.name, svc);
      return this.ok(svc, 201);
    }
    if (rest === '/services' && method === 'GET') return this.ok([...this.services.values()]);
    const svcMatch = /^\/services\/([^/]+)(\/start|\/stop|\/restart|\/logs)?$/.exec(rest);
    if (svcMatch) {
      const name = svcMatch[1] as string;
      const svc = this.services.get(name) as Record<string, unknown>;
      if (method === 'DELETE') {
        this.services.delete(name);
        return new Response(null, { status: 204 });
      }
      if (svcMatch[2] === '/logs') return this.ok({ name, output: 'listening on 4096\n', truncated: false, bytes: 18 });
      svc['enabled'] = svcMatch[2] !== '/stop';
      svc['state'] = svc['enabled'] ? 'running' : 'stopped';
      return this.ok(svc, 201);
    }
    return this.error(404, 'NOT_FOUND', `${method} ${path}`);
  }

  service(name: string, command: string, enabled: boolean): Record<string, unknown> {
    return {
      name,
      command,
      cwd: '/workspace',
      enabled,
      restart: 'always',
      state: 'pending',
      pid: null,
      restarts: 0,
      lastExitCode: null,
      lastExitSignal: null,
      lastError: null,
      stateSince: null,
      observedAt: null,
      createdAt: TS,
      updatedAt: TS,
    };
  }

  builtin(command: string): readonly SseEvent[] {
    if (command.startsWith('find '))
      return [
        ['stdout', 'f\t5\ta.txt\0d\t4096\tsrc\0l\t7\tlink\0'],
        ['exit', '0'],
      ];
    if (command.startsWith('rm ')) return [['exit', '0']];
    return [
      ['stdout', `ran: ${command}\n`],
      ['exit', '0'],
    ];
  }
}
