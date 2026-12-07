import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  DEFAULT_BASE_URL,
  DEFAULT_STREAM_IDLE_TIMEOUT_MS,
  HadronboxApiError,
  HadronboxClient,
  HadronboxConfigError,
  HadronboxConnectionError,
  HadronboxError,
  HadronboxRateLimitError,
  SDK_VERSION,
  USER_AGENT,
  type HadronboxClientOptions,
} from '../src/index.js';
import { buildQuery, normalizeBaseUrl, parseRetryAfter } from '../src/transport.js';

/** Hand-written transport of @hadronbox/sdk against a mock fetch (no network). */

interface Seen {
  url: string;
  init: RequestInit;
}

type Reply = Response | Error | (() => Response);

function mockFetch(...replies: Reply[]) {
  const seen: Seen[] = [];
  const fetch = vi.fn(async (url: string, init: RequestInit): Promise<Response> => {
    seen.push({ url, init });
    const reply = replies.shift();
    if (reply === undefined) throw new Error(`unexpected request ${url}`);
    if (reply instanceof Error) throw reply;
    return typeof reply === 'function' ? reply() : reply;
  });
  return { fetch, seen };
}

function json(status: number, body: unknown, headers: Record<string, string> = {}): Response {
  return new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json', ...headers } });
}

function apiError(
  status: number,
  code: string | undefined,
  headers: Record<string, string> = {},
  extra: object = {},
): Response {
  return json(
    status,
    { statusCode: status, error: 'Err', message: `failed ${status}`, ...(code ? { code } : {}), ...extra },
    headers,
  );
}

const MACHINE = { data: { sandboxId: 'sbx_1', name: 'web' }, meta: { timestamp: 't' } };

function client(fetch: HadronboxClientOptions['fetch'], options: HadronboxClientOptions = {}) {
  const sleeps: number[] = [];
  const warnings: string[] = [];
  const hb = new HadronboxClient({
    apiKey: 'hb_live_test',
    fetch,
    sleep: async (ms) => {
      sleeps.push(ms);
    },
    onWarning: (message) => warnings.push(message),
    ...options,
  });
  return { hb, sleeps, warnings };
}

afterEach(() => {
  vi.unstubAllEnvs();
  vi.restoreAllMocks();
});

describe('configuration', () => {
  it('requires an API key (option or HADRONBOX_API_KEY)', () => {
    vi.stubEnv('HADRONBOX_API_KEY', '');
    expect(() => new HadronboxClient({ fetch: mockFetch().fetch })).toThrow(HadronboxConfigError);
    vi.stubEnv('HADRONBOX_API_KEY', 'hb_live_env');
    vi.stubEnv('HADRONBOX_BASE_URL', 'http://localhost:3000/v1/');
    const hb = new HadronboxClient({ fetch: mockFetch().fetch });
    expect(hb.baseUrl).toBe('http://localhost:3000/v1');
  });

  it('defaults to the versioned production base URL and the sdk-ts User-Agent', async () => {
    expect(DEFAULT_BASE_URL).toBe('https://api.hadronbox.tr/v1');
    expect(USER_AGENT).toBe(`hadronbox-sdk-ts/${SDK_VERSION}`);
    const { fetch, seen } = mockFetch(json(200, MACHINE));
    const { hb } = client(fetch, { userAgentSuffix: 'my-app/1.0' });
    await hb.sandboxes.get('sbx_1');
    expect(seen[0]?.url).toBe('https://api.hadronbox.tr/v1/sandboxes/sbx_1');
    expect(seen[0]?.init.headers).toMatchObject({
      Authorization: 'Bearer hb_live_test',
      Accept: 'application/json',
      'User-Agent': `${USER_AGENT} my-app/1.0`,
    });
    expect(seen[0]?.init.redirect).toBe('manual');
    expect(seen[0]?.init.body).toBeUndefined();
  });

  it('rejects control characters in userAgentSuffix and non-positive timeouts', () => {
    const fetch = mockFetch().fetch;
    for (const suffix of ['my-app/1.0\r\nX-Evil: 1', 'a\nb', 'a\u0000b', 'a\u007f']) {
      expect(() => new HadronboxClient({ apiKey: 'k', fetch, userAgentSuffix: suffix }), JSON.stringify(suffix)).toThrow(
        /userAgentSuffix/,
      );
    }
    expect(() => new HadronboxClient({ apiKey: 'k', fetch, timeoutMs: 0 })).toThrow(/timeoutMs must be a positive/);
    expect(() => new HadronboxClient({ apiKey: 'k', fetch, timeoutMs: -1 })).toThrow(/timeoutMs/);
    expect(() => new HadronboxClient({ apiKey: 'k', fetch, streamIdleTimeoutMs: 0 })).toThrow(/streamIdleTimeoutMs/);
    expect(() => new HadronboxClient({ apiKey: 'k', fetch, streamIdleTimeoutMs: null, userAgentSuffix: 'ci (x)' })).not.toThrow();
  });

  it('rejects a non-positive per-call timeout without sending', async () => {
    const { fetch } = mockFetch();
    const { hb } = client(fetch);
    await expect(hb.sandboxes.get('a', { timeoutMs: 0 })).rejects.toThrow(HadronboxConfigError);
    await expect(hb.sandboxes.streamOutput('a', 'b', { idleTimeoutMs: -1 })).rejects.toThrow(HadronboxConfigError);
    expect(fetch).not.toHaveBeenCalled();
  });

  it('rejects unsafe or invalid options', () => {
    const fetch = mockFetch().fetch;
    expect(() => new HadronboxClient({ apiKey: 'k\r\nX: 1', fetch })).toThrow(/line breaks/);
    expect(() => new HadronboxClient({ apiKey: 'k', fetch, maxRetries: -1 })).toThrow(/maxRetries/);
    expect(() => new HadronboxClient({ apiKey: 'k', fetch, timeoutMs: 1.5 })).toThrow(/timeoutMs/);
    expect(() => new HadronboxClient({ apiKey: 'k', fetch, baseUrl: 'http://api.hadronbox.tr/v1' })).toThrow(/https/);
  });

  it('throws when no fetch implementation exists', () => {
    vi.stubGlobal('fetch', undefined);
    try {
      expect(() => new HadronboxClient({ apiKey: 'k' })).toThrow(/fetch/);
    } finally {
      vi.unstubAllGlobals();
    }
  });

  it.each([
    'not a url',
    'ftp://h/v1',
    'http://example.com/v1',
    'https://u:p@h/v1',
    'https://h/v1?x=1',
    'https://h/v1#f',
  ])('normalizeBaseUrl rejects %s', (raw) => {
    expect(() => normalizeBaseUrl(raw)).toThrow(HadronboxConfigError);
  });

  it('normalizeBaseUrl keeps https and loopback http', () => {
    expect(normalizeBaseUrl('https://api.example.com/v1//')).toBe('https://api.example.com/v1');
    expect(normalizeBaseUrl('http://127.0.0.1:8080/v1')).toBe('http://127.0.0.1:8080/v1');
  });

  it('uses the global fetch and a real timer by default', async () => {
    vi.useFakeTimers();
    try {
      const { fetch } = mockFetch(apiError(429, 'RATE_LIMITED', { 'retry-after': '1' }), json(200, MACHINE));
      vi.stubGlobal('fetch', fetch);
      const warn = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
      const hb = new HadronboxClient({ apiKey: 'k' });
      const pending = hb.sandboxes.get('a');
      await vi.advanceTimersByTimeAsync(1000);
      await expect(pending).resolves.toEqual(MACHINE);
      expect(warn).not.toHaveBeenCalled();
    } finally {
      vi.useRealTimers();
      vi.unstubAllGlobals();
    }
  });
});

describe('requests', () => {
  it('serialises query parameters and skips undefined/null', async () => {
    const page = {
      data: [],
      pagination: { page: 2, limit: 5, total: 0, totalPages: 0 },
      quota: { used: 0, limit: 1 },
      meta: { timestamp: 't' },
    };
    const { fetch, seen } = mockFetch(json(200, page));
    const { hb } = client(fetch);
    await expect(hb.sandboxes.list({ page: 2, limit: 5, sortOrder: 'asc', search: undefined })).resolves.toEqual(page);
    expect(seen[0]?.url).toBe('https://api.hadronbox.tr/v1/sandboxes?page=2&limit=5&sortOrder=asc');
    expect(buildQuery({ a: true, b: null })).toBe('?a=true');
    expect(buildQuery(undefined)).toBe('');
  });

  it('sends JSON bodies for create and exec', async () => {
    const { fetch, seen } = mockFetch(
      json(201, MACHINE),
      json(201, { data: { executionId: 'exe_1', pid: 4 }, meta: {} }),
    );
    const { hb } = client(fetch);
    const created = await hb.sandboxes.create({ name: 'web-1', env: [{ key: 'A', value: '1' }] });
    const started = await hb.sandboxes.exec(created.data.sandboxId, { command: 'ls -la', timeoutMs: 1000 });
    expect(started.data.executionId).toBe('exe_1');
    expect(seen.map((s) => [s.init.method, s.url, s.init.body])).toEqual([
      [
        'POST',
        'https://api.hadronbox.tr/v1/sandboxes',
        JSON.stringify({ name: 'web-1', env: [{ key: 'A', value: '1' }] }),
      ],
      [
        'POST',
        'https://api.hadronbox.tr/v1/sandboxes/sbx_1/exec',
        JSON.stringify({ command: 'ls -la', timeoutMs: 1000 }),
      ],
    ]);
    expect(seen[0]?.init.headers).toMatchObject({ 'Content-Type': 'application/json' });
  });

  it('encodes path parameters and rejects empty or dot segments', async () => {
    const { fetch, seen } = mockFetch(json(200, MACHINE));
    const { hb } = client(fetch);
    await hb.sandboxes.get('a/b c');
    expect(seen[0]?.url).toBe('https://api.hadronbox.tr/v1/sandboxes/a%2Fb%20c');
    for (const bad of ['', '.', '..']) await expect(hb.sandboxes.get(bad)).rejects.toThrow(HadronboxConfigError);
    expect(fetch).toHaveBeenCalledTimes(1);
  });

  it('returns undefined for 204 and the raw Response for event streams', async () => {
    const stream = new Response('event: exit\n\n', { status: 200, headers: { 'content-type': 'text/event-stream' } });
    const { fetch, seen } = mockFetch(new Response(null, { status: 204 }), stream);
    const { hb } = client(fetch);
    await expect(hb.snapshots.delete('snp_1')).resolves.toBeUndefined();
    const response = await hb.sandboxes.streamOutput('sbx_1', 'exe_1');
    await expect(response.text()).resolves.toBe('event: exit\n\n');
    expect(seen[1]?.init.headers).toMatchObject({ Accept: 'text/event-stream' });
  });

  it('reads me and usage summary', async () => {
    const me = { data: { auth: { type: 'api_key', apiKey: { id: 'k1', name: 'ci' } } }, meta: {} };
    const usage = { data: { machineHours: 3, range: { from: 'a', to: 'b', key: '7d' } }, meta: {} };
    const { fetch, seen } = mockFetch(json(200, me), json(200, usage), json(200, { data: [], meta: {} }));
    const { hb } = client(fetch);
    expect((await hb.me.get()).data.auth.apiKey?.name).toBe('ci');
    expect((await hb.usage.summary({ range: '7d' })).data.machineHours).toBe(3);
    await hb.templates.list();
    expect(seen.map((s) => s.url)).toEqual([
      'https://api.hadronbox.tr/v1/me',
      'https://api.hadronbox.tr/v1/usage/summary?range=7d',
      'https://api.hadronbox.tr/v1/templates',
    ]);
  });

  it('passes the caller signal and per-call timeout through', async () => {
    const { fetch, seen } = mockFetch(json(200, MACHINE));
    const { hb } = client(fetch);
    const controller = new AbortController();
    await hb.sandboxes.get('a', { signal: controller.signal, timeoutMs: 50 });
    expect(seen[0]?.init.signal).toBeInstanceOf(AbortSignal);
    controller.abort();
    expect(seen[0]?.init.signal?.aborted).toBe(true);
  });
});

describe('errors', () => {
  it('maps the error envelope to HadronboxApiError', async () => {
    const { fetch } = mockFetch(
      apiError(404, 'SANDBOX_NOT_FOUND', { 'x-request-id': 'req-1' }, { details: { id: 'x' } }),
    );
    const { hb } = client(fetch);
    const error = await hb.sandboxes.get('x').catch((e: unknown) => e);
    expect(error).toBeInstanceOf(HadronboxApiError);
    expect(error).toBeInstanceOf(HadronboxError);
    expect(error).not.toBeInstanceOf(HadronboxRateLimitError);
    expect(error).toMatchObject({
      name: 'HadronboxApiError',
      status: 404,
      code: 'SANDBOX_NOT_FOUND',
      error: 'Err',
      message: 'failed 404',
      details: { id: 'x' },
      requestId: 'req-1',
      operationId: 'sandboxes.get',
    });
  });

  it('handles a non-JSON error body, an empty body and an unknown code', async () => {
    const { fetch } = mockFetch(
      new Response('<html>bad gateway</html>', { status: 502, statusText: 'Bad Gateway' }),
      new Response('', { status: 500 }),
      apiError(418, 'SOMETHING_NEW'),
    );
    const { hb } = client(fetch, { maxRetries: 0 });
    await expect(hb.me.get()).rejects.toMatchObject({
      status: 502,
      code: undefined,
      message: 'HTTP 502 Bad Gateway',
      body: '<html>bad gateway</html>',
    });
    await expect(hb.me.get()).rejects.toMatchObject({ status: 500, message: 'HTTP 500', body: undefined });
    await expect(hb.me.get()).rejects.toMatchObject({ code: 'SOMETHING_NEW' });
  });

  it('retries a 429 after Retry-After seconds, also for POST', async () => {
    const { fetch } = mockFetch(apiError(429, 'RATE_LIMITED', { 'retry-after': '2' }), json(201, MACHINE));
    const { hb, sleeps } = client(fetch);
    await expect(hb.sandboxes.create({ name: 'w' })).resolves.toEqual(MACHINE);
    expect(sleeps).toEqual([2000]);
    expect(fetch).toHaveBeenCalledTimes(2);
  });

  it('backs off exponentially without Retry-After and throws HadronboxRateLimitError when retries run out', async () => {
    const { fetch } = mockFetch(
      apiError(429, 'SANDBOX_HOST_BUSY'),
      apiError(429, 'SANDBOX_HOST_BUSY'),
      apiError(429, 'SANDBOX_HOST_BUSY'),
    );
    const { hb, sleeps } = client(fetch);
    await expect(hb.sandboxes.exec('s', { command: 'x' })).rejects.toMatchObject({
      name: 'HadronboxRateLimitError',
      code: 'SANDBOX_HOST_BUSY',
      status: 429,
    });
    expect(sleeps).toEqual([500, 1000]);
  });

  it('does not wait longer than maxRetryDelayMs; per-call maxRetries overrides the default', async () => {
    const { fetch } = mockFetch(
      apiError(429, 'RATE_LIMITED', { 'retry-after': '120' }),
      apiError(429, 'RATE_LIMITED', { 'retry-after': '1' }),
    );
    const { hb, sleeps } = client(fetch);
    await expect(hb.me.get()).rejects.toMatchObject({ retryAfterSeconds: 120 });
    await expect(hb.me.get({ maxRetries: 0 })).rejects.toBeInstanceOf(HadronboxRateLimitError);
    expect(sleeps).toEqual([]);
  });

  it('retries 503 + Retry-After only for idempotent methods', async () => {
    const { fetch } = mockFetch(
      apiError(503, undefined, { 'retry-after': '1' }),
      json(200, MACHINE),
      apiError(503, undefined, { 'retry-after': '1' }, { details: { retryAfterSeconds: 4 } }),
      apiError(503, undefined, {}, { details: { retryAfterSeconds: 4 } }),
    );
    const { hb, sleeps } = client(fetch);
    await expect(hb.sandboxes.get('s')).resolves.toEqual(MACHINE);
    await expect(hb.sandboxes.pause('s')).rejects.toMatchObject({ status: 503, retryAfterSeconds: 1 });
    await expect(hb.sandboxes.get('s')).rejects.toMatchObject({ status: 503, retryAfterSeconds: 4 });
    expect(sleeps).toEqual([1000]);
  });

  it('retries network errors only for idempotent methods and wraps them in HadronboxConnectionError', async () => {
    const { fetch } = mockFetch(
      new TypeError('fetch failed'),
      json(200, MACHINE),
      new TypeError('socket hang up'),
    );
    const { hb, sleeps } = client(fetch);
    await expect(hb.sandboxes.get('s')).resolves.toEqual(MACHINE);
    const error = await hb.sandboxes.stop('s').catch((e: unknown) => e);
    expect(error).toBeInstanceOf(HadronboxConnectionError);
    expect(error).toMatchObject({ operationId: 'sandboxes.stop', message: 'sandboxes.stop: socket hang up' });
    expect(sleeps).toEqual([500]);
  });

  it('does not retry DELETE after a network error (it may have gone through)', async () => {
    const { fetch } = mockFetch(new TypeError('socket hang up'));
    const { hb, sleeps } = client(fetch);
    await expect(hb.sandboxes.destroy('s')).rejects.toBeInstanceOf(HadronboxConnectionError);
    expect(fetch).toHaveBeenCalledTimes(1);
    expect(sleeps).toEqual([]);
  });

  it('joins a VALIDATION message list into the error message', async () => {
    const body = { statusCode: 400, error: 'Bad Request', code: 'VALIDATION', message: ['name must be a string', 'x'] };
    const { fetch } = mockFetch(json(400, body));
    const { hb } = client(fetch);
    await expect(hb.sandboxes.create({ name: 'w' })).rejects.toMatchObject({
      status: 400,
      code: 'VALIDATION',
      message: 'name must be a string; x',
      body,
    });
  });

  it('does not retry after the caller aborted', async () => {
    const controller = new AbortController();
    const { fetch } = mockFetch(() => {
      controller.abort();
      throw new DOMException('aborted', 'AbortError');
    });
    const { hb, sleeps } = client(fetch);
    await expect(hb.sandboxes.get('s', { signal: controller.signal })).rejects.toThrow(/request aborted/);
    expect(sleeps).toEqual([]);
  });

  it('wraps non-Error rejections', async () => {
    const fetch = vi.fn(() => Promise.reject('boom' as unknown));
    const { hb } = client(fetch as unknown as HadronboxClientOptions['fetch'], { maxRetries: 0 });
    await expect(hb.me.get()).rejects.toMatchObject({ message: 'me.get: boom' });
  });
});

describe('parseRetryAfter', () => {
  it('reads delta seconds and HTTP dates', () => {
    expect(parseRetryAfter('3')).toBe(3000);
    expect(parseRetryAfter(null)).toBeUndefined();
    expect(parseRetryAfter('  ')).toBeUndefined();
    expect(parseRetryAfter('soon')).toBeUndefined();
    expect(parseRetryAfter(new Date(10_000).toUTCString(), 0)).toBe(10_000);
    expect(parseRetryAfter(new Date(0).toUTCString(), 5_000)).toBe(0);
  });
});

describe('deprecation (§9.6)', () => {
  it('warns once per operation with Sunset and Link', async () => {
    const headers = {
      deprecation: '@1767225600',
      sunset: 'Thu, 01 Jul 2027 00:00:00 GMT',
      link: '<https://hadronbox.tr/docs/api/degisiklikler>',
    };
    const { fetch } = mockFetch(
      json(200, MACHINE, headers),
      json(200, MACHINE, headers),
      json(200, MACHINE, { deprecation: '@1' }),
    );
    const { hb, warnings } = client(fetch);
    await hb.sandboxes.get('a');
    await hb.sandboxes.get('b');
    await hb.me.get();
    expect(warnings).toHaveLength(2);
    expect(warnings[0]).toContain('sandboxes.get');
    expect(warnings[0]).toContain('sunset Thu, 01 Jul 2027');
    expect(warnings[0]).toContain('see <https://hadronbox.tr/docs/api/degisiklikler>');
    expect(warnings[1]).toBe('[hadronbox] GET /me (me.get) is deprecated (Deprecation: @1)');
  });
});

/**
 * The output stream may stay open as long as the command runs. `timeoutMs` covers connect +
 * headers only; `idleTimeoutMs` / `streamIdleTimeoutMs` bound the wait for each chunk; nothing is retried once the
 * headers have arrived.
 */
describe('stream output (sandboxes.streamOutput)', () => {
  const encoder = new TextEncoder();
  const decoder = new TextDecoder();

  /** fetch whose body stays open until the test pushes/ends it; aborting the request errors the body like undici. */
  function streamingFetch() {
    let body!: ReadableStreamDefaultController<Uint8Array>;
    const signals: AbortSignal[] = [];
    const fetch = vi.fn(async (_url: string, init: RequestInit): Promise<Response> => {
      const signal = init.signal as AbortSignal;
      signals.push(signal);
      const stream = new ReadableStream<Uint8Array>({
        start(controller) {
          body = controller;
        },
      });
      signal.addEventListener('abort', () => {
        try {
          body.error(signal.reason);
        } catch {
          // already closed
        }
      });
      return new Response(stream, { status: 200, headers: { 'content-type': 'text/event-stream' } });
    });
    return {
      fetch,
      signals,
      push: (text: string) => body.enqueue(encoder.encode(text)),
      end: () => body.close(),
    };
  }

  afterEach(() => {
    vi.useRealTimers();
  });

  it('stays open longer than timeoutMs and delivers chunks as they arrive', async () => {
    vi.useFakeTimers();
    const server = streamingFetch();
    const { hb } = client(server.fetch, { timeoutMs: 1_000 });
    const response = await hb.sandboxes.streamOutput('sbx_1', 'exe_1');
    expect(response.headers.get('content-type')).toBe('text/event-stream');
    const reader = (response.body as ReadableStream<Uint8Array>).getReader();

    server.push('event: stdout\ndata: a\n\n');
    expect(decoder.decode((await reader.read()).value)).toBe('event: stdout\ndata: a\n\n');

    const next = reader.read();
    await vi.advanceTimersByTimeAsync(45_000); // 45 × timeoutMs, still below the 60 s idle default
    expect(server.signals[0]?.aborted).toBe(false);
    server.push('event: exit\ndata: 0\n\n');
    expect(decoder.decode((await next).value)).toBe('event: exit\ndata: 0\n\n');
    server.end();
    expect((await reader.read()).done).toBe(true);
    expect(server.fetch).toHaveBeenCalledTimes(1);
  });

  it('with real timers: a body still open 3 × timeoutMs later is not aborted', async () => {
    const server = streamingFetch();
    const { hb } = client(server.fetch, { timeoutMs: 40 });
    const response = await hb.sandboxes.streamOutput('sbx_1', 'exe_1');
    const text = response.text();
    await new Promise((resolve) => setTimeout(resolve, 120));
    expect(server.signals[0]?.aborted).toBe(false);
    server.push('done');
    server.end();
    await expect(text).resolves.toBe('done');
  });

  it('is async-iterable in Node.js', async () => {
    const server = streamingFetch();
    const { hb } = client(server.fetch);
    const response = await hb.sandboxes.streamOutput('sbx_1', 'exe_1');
    server.push('a');
    server.push('b');
    server.end();
    const chunks: string[] = [];
    for await (const chunk of response.body as unknown as AsyncIterable<Uint8Array>) chunks.push(decoder.decode(chunk));
    expect(chunks.join('')).toBe('ab');
  });

  it('timeoutMs still bounds connect + headers', async () => {
    vi.useFakeTimers();
    const fetch = vi.fn(
      (_url: string, init: RequestInit) =>
        new Promise<Response>((_resolve, reject) => {
          const signal = init.signal as AbortSignal;
          signal.addEventListener('abort', () => reject(signal.reason));
        }),
    );
    const { hb } = client(fetch, { timeoutMs: 2_000, maxRetries: 0 });
    const pending = hb.sandboxes.streamOutput('sbx_1', 'exe_1').catch((e: unknown) => e);
    await vi.advanceTimersByTimeAsync(2_000);
    const error = await pending;
    expect(error).toBeInstanceOf(HadronboxConnectionError);
    expect(String((error as Error).message)).toMatch(/timed out/);
  });

  it('errors the body with HadronboxConnectionError after idleTimeoutMs without data, and does not retry', async () => {
    vi.useFakeTimers();
    const server = streamingFetch();
    const { hb, sleeps } = client(server.fetch, { maxRetries: 2 });
    const response = await hb.sandboxes.streamOutput('sbx_1', 'exe_1', { idleTimeoutMs: 5_000 });
    const reader = (response.body as ReadableStream<Uint8Array>).getReader();
    server.push('x');
    await reader.read();
    const next = reader.read().catch((e: unknown) => e);
    await vi.advanceTimersByTimeAsync(5_000);
    const error = await next;
    expect(error).toBeInstanceOf(HadronboxConnectionError);
    expect(error).toMatchObject({ operationId: 'sandboxes.streamOutput' });
    expect(String((error as Error).message)).toMatch(/idle timeout/);
    expect(server.signals[0]?.aborted).toBe(true); // the request (socket) is torn down
    expect(server.fetch).toHaveBeenCalledTimes(1);
    expect(sleeps).toEqual([]);
  });

  it('without any option a stream ends after 60 s of silence (four missed 15 s heartbeats), not before', async () => {
    expect(DEFAULT_STREAM_IDLE_TIMEOUT_MS).toBe(60_000);
    vi.useFakeTimers();
    const server = streamingFetch();
    const { hb } = client(server.fetch);
    const response = await hb.sandboxes.streamOutput('sbx_1', 'exe_1');
    const reader = (response.body as ReadableStream<Uint8Array>).getReader();
    const first = reader.read();
    await vi.advanceTimersByTimeAsync(59_000);
    server.push(': ping\n\n'); // a heartbeat restarts the wait
    expect(decoder.decode((await first).value)).toBe(': ping\n\n');
    const second = reader.read().catch((e: unknown) => e);
    await vi.advanceTimersByTimeAsync(59_999);
    expect(server.signals[0]?.aborted).toBe(false);
    await vi.advanceTimersByTimeAsync(1);
    expect(await second).toBeInstanceOf(HadronboxConnectionError);
  });

  it('uses the client streamIdleTimeoutMs by default; null means no idle limit', async () => {
    vi.useFakeTimers();
    const limited = streamingFetch();
    const a = client(limited.fetch, { streamIdleTimeoutMs: 1_000 });
    const first = await a.hb.sandboxes.streamOutput('sbx_1', 'exe_1');
    const failed = first.text().catch((e: unknown) => e);
    await vi.advanceTimersByTimeAsync(1_000);
    expect(await failed).toBeInstanceOf(HadronboxConnectionError);

    const open = streamingFetch();
    const b = client(open.fetch, { streamIdleTimeoutMs: 1_000 });
    const second = await b.hb.sandboxes.streamOutput('sbx_1', 'exe_1', { idleTimeoutMs: null });
    const text = second.text();
    await vi.advanceTimersByTimeAsync(600_000);
    open.push('late');
    open.end();
    await expect(text).resolves.toBe('late');
  });

  it("the caller's signal ends the stream with HadronboxConnectionError", async () => {
    const server = streamingFetch();
    const { hb } = client(server.fetch);
    const controller = new AbortController();
    const response = await hb.sandboxes.streamOutput('sbx_1', 'exe_1', { signal: controller.signal });
    const reader = (response.body as ReadableStream<Uint8Array>).getReader();
    const next = reader.read().catch((e: unknown) => e);
    controller.abort();
    expect(await next).toBeInstanceOf(HadronboxConnectionError);
  });

  it('cancelling the body aborts the request', async () => {
    const server = streamingFetch();
    const { hb } = client(server.fetch);
    const response = await hb.sandboxes.streamOutput('sbx_1', 'exe_1');
    await (response.body as ReadableStream<Uint8Array>).cancel('done');
    expect(server.signals[0]?.aborted).toBe(true);
  });

  it('a 429 before the headers is retried; error answers map to HadronboxApiError', async () => {
    const stream = new Response('event: exit\n\n', { status: 200, headers: { 'content-type': 'text/event-stream' } });
    const { fetch } = mockFetch(apiError(429, 'RATE_LIMITED', { 'retry-after': '1' }), stream, apiError(404, 'EXECUTION_NOT_FOUND'));
    const { hb, sleeps } = client(fetch);
    await expect((await hb.sandboxes.streamOutput('sbx_1', 'exe_1')).text()).resolves.toBe('event: exit\n\n');
    expect(sleeps).toEqual([1000]);
    await expect(hb.sandboxes.streamOutput('sbx_1', 'exe_2')).rejects.toMatchObject({ status: 404 });
  });
});
