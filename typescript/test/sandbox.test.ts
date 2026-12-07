import { describe, expect, it } from 'vitest';
import {
  CommandExitError,
  HadronboxClient,
  HadronboxConfigError,
  HadronboxConnectionError,
  HadronboxTimeoutError,
  Sandbox,
  SandboxStateError,
} from '../src/index.js';
import { shellQuote } from '../src/sandbox.js';
import { readEvents, SseParser, decodeData, streamEncoding } from '../src/sse.js';
import { FakeApi } from './fake-api.js';

function setup(configure: (api: FakeApi) => void = () => undefined) {
  const api = new FakeApi();
  configure(api);
  const sleeps: number[] = [];
  const client = new HadronboxClient({
    apiKey: 'hb_live_fake',
    baseUrl: 'https://api.test/v1',
    fetch: api.fetch,
    sleep: async (ms) => {
      sleeps.push(ms);
    },
  });
  return { api, client, sleeps };
}

async function running(client: HadronboxClient): Promise<Sandbox> {
  return client.createSandbox({ name: 'demo' }, { pollIntervalMs: 10 });
}

describe('machines', () => {
  it('creates, waits until running and sends the documented body', async () => {
    const { api, client, sleeps } = setup((a) => (a.pollsUntilRunning = 3));
    const sandbox = await client.createSandbox(
      { name: 'demo', size: 'medium', tools: ['node'], env: { A: '1' }, sandboxId: 'sbx_fixed' },
      { pollIntervalMs: 50 },
    );
    expect(sandbox.id).toBe('sbx_fixed');
    expect(sandbox.status).toBe('running');
    expect(sleeps).toEqual([50, 50, 50]);
    const create = api.requests[0];
    expect(create?.method).toBe('POST');
    expect(JSON.parse(create?.body as string)).toEqual({
      name: 'demo',
      size: 'medium',
      sandboxId: 'sbx_fixed',
      tools: ['node'],
      env: [{ key: 'A', value: '1' }],
    });
    expect(api.paths().filter((p) => p === 'GET /v1/sandboxes/sbx_fixed')).toHaveLength(3);
  });

  it('can skip the wait', async () => {
    const { api, client } = setup();
    const sandbox = await client.createSandbox({ name: 'demo' }, { wait: false });
    expect(sandbox.status).toBe('creating');
    expect(api.requests).toHaveLength(1);
  });

  it('throws SandboxStateError when the machine fails to boot', async () => {
    const { client } = setup((a) => (a.finalStatus = 'error'));
    const error = await running(client).catch((e: unknown) => e);
    expect(error).toBeInstanceOf(SandboxStateError);
    expect(error).toMatchObject({ status: 'error', reason: 'boot failed', sandboxId: 'sbx_1' });
  });

  it('times out while waiting', async () => {
    const { client } = setup((a) => (a.pollsUntilRunning = 1_000_000));
    await expect(client.createSandbox({ name: 'demo' }, { timeoutMs: 0 })).rejects.toBeInstanceOf(
      HadronboxTimeoutError,
    );
  });

  it('pauses, resumes, stops and destroys; destroy of a gone machine is fine', async () => {
    const { api, client } = setup();
    const sandbox = await running(client);
    expect((await sandbox.pause()).status).toBe('paused');
    expect((await sandbox.resume()).status).toBe('running');
    expect((await sandbox.stop()).status).toBe('stopped');
    await sandbox.destroy();
    await sandbox.destroy();
    expect(api.paths().slice(-5)).toEqual([
      'POST /v1/sandboxes/sbx_1/pause',
      'POST /v1/sandboxes/sbx_1/resume',
      'POST /v1/sandboxes/sbx_1/stop',
      'POST /v1/sandboxes/sbx_1/destroy',
      'POST /v1/sandboxes/sbx_1/destroy',
    ]);
  });

  it('await using destroys created machines and keeps connected ones', async () => {
    const { api, client } = setup();
    {
      await using sandbox = await running(client);
      expect(sandbox.status).toBe('running');
    }
    expect(api.machines.size).toBe(0);
    await running(client);
    {
      await using handle = await client.sandbox('sbx_1');
      expect(handle.destroyOnDispose).toBe(false);
    }
    expect(api.machines.has('sbx_1')).toBe(true);
  });

  it('Sandbox.create / connect accept a client or client options', async () => {
    const { client } = setup();
    const created = await Sandbox.create({ name: 'demo' }, { client, pollIntervalMs: 1 });
    const connected = await Sandbox.connect(created.id, { client });
    expect(connected.id).toBe(created.id);
    await expect(Sandbox.connect('sbx_1', { clientOptions: { apiKey: '' } })).rejects.toBeInstanceOf(
      HadronboxConfigError,
    );
  });
});

describe('exec', () => {
  it('streams stdout/stderr to callbacks and returns the exit code (JSON encoding)', async () => {
    const { api, client } = setup((a) =>
      a.commands.set('build', [
        ['stdout', 'line 1\n'],
        [':'],
        ['stderr', 'warn: "x"\n'],
        ['stdout', 'tab\there\\n literal\n'],
        ['exit', '0'],
      ]),
    );
    const sandbox = await running(client);
    const out: string[] = [];
    const err: string[] = [];
    const result = await sandbox.exec('build', {
      onStdout: (d) => void out.push(d),
      onStderr: async (d) => void err.push(d),
      timeoutMs: 5_000,
    });
    expect(result).toEqual({
      exitCode: 0,
      stdout: 'line 1\ntab\there\\n literal\n',
      stderr: 'warn: "x"\n',
      executionId: 'exe_1',
    });
    expect(out).toEqual(['line 1\n', 'tab\there\\n literal\n']);
    expect(err).toEqual(['warn: "x"\n']);
    const execBody = JSON.parse(api.requests.find((r) => r.url.pathname.endsWith('/exec'))?.body as string);
    expect(execBody).toEqual({ command: 'build', timeoutMs: 5_000 });
    const stream = api.requests.find((r) => r.url.pathname.endsWith('/output'));
    expect(stream?.headers.get('x-sse-data-encoding')).toBe('json');
  });

  it('falls back to the escaped encoding when the API does not confirm JSON', async () => {
    const { client } = setup((a) => {
      a.jsonEncoding = false;
      a.commands.set('echo', [
        ['stdout', 'a\nb\n'],
        ['exit', '3'],
      ]);
    });
    const sandbox = await running(client);
    const result = await sandbox.exec('echo');
    expect(result.stdout).toBe('a\nb\n');
    expect(result.exitCode).toBe(3);
  });

  it('check throws CommandExitError with the output', async () => {
    const { client } = setup((a) =>
      a.commands.set('false', [
        ['stderr', 'nope\n'],
        ['exit', '1'],
      ]),
    );
    const sandbox = await running(client);
    const error = await sandbox.exec('false', { check: true }).catch((e: unknown) => e);
    expect(error).toBeInstanceOf(CommandExitError);
    expect((error as CommandExitError).result.stderr).toBe('nope\n');
    expect((error as CommandExitError).exitCode).toBe(1);
  });

  it('a non-numeric exit status gives exitCode null', async () => {
    const { client } = setup((a) => a.commands.set('killed', [['exit', 'SIGKILL']]));
    const sandbox = await running(client);
    expect((await sandbox.exec('killed')).exitCode).toBeNull();
  });

  it('an error event or a stream without exit status throws HadronboxConnectionError', async () => {
    const { client } = setup((a) => {
      a.commands.set('broken', [['error', 'stream failed']]);
      a.commands.set('cut', [['stdout', 'partial']]);
    });
    const sandbox = await running(client);
    await expect(sandbox.exec('broken')).rejects.toBeInstanceOf(HadronboxConnectionError);
    await expect(sandbox.exec('cut')).rejects.toThrow(/without an exit status/);
  });

  it('validates timeoutMs before any request', async () => {
    const { api, client } = setup();
    const sandbox = await running(client);
    const before = api.requests.length;
    await expect(sandbox.exec('x', { timeoutMs: 0 })).rejects.toBeInstanceOf(RangeError);
    await expect(sandbox.exec('x', { timeoutMs: 3_600_001 })).rejects.toBeInstanceOf(RangeError);
    expect(api.requests.length).toBe(before);
  });

  it('a user abort cancels the execution in the machine', async () => {
    const { api, client } = setup((a) => {
      a.hanging.add('sleep 100');
      a.commands.set('sleep 100', [['stdout', 'started\n']]);
    });
    const sandbox = await running(client);
    const controller = new AbortController();
    const pending = sandbox.exec('sleep 100', {
      signal: controller.signal,
      onStdout: () => controller.abort(new Error('user stop')),
    });
    await expect(pending).rejects.toThrow();
    expect(api.cancelled).toEqual(['exe_1']);
  });
});

describe('files', () => {
  it('writes text as JSON, large text and bytes as raw upload, and reads both ways', async () => {
    const { api, client } = setup();
    const sandbox = await running(client);
    await sandbox.files.write('notes/a.txt', 'merhaba');
    expect(api.requests.at(-1)?.url.pathname).toBe('/v1/sandboxes/sbx_1/files');
    expect(api.requests.at(-1)?.url.searchParams.get('path')).toBe('notes/a.txt');
    expect(await sandbox.files.read('notes/a.txt')).toBe('merhaba');

    const big = 'x'.repeat(1024 * 1024 + 1);
    await sandbox.files.write('big.txt', big);
    expect(api.requests.at(-1)?.url.pathname).toBe('/v1/sandboxes/sbx_1/files/raw');
    expect(api.requests.at(-1)?.headers.get('content-type')).toBe('application/octet-stream');

    await sandbox.files.upload('bin.dat', new Uint8Array([0, 1, 2, 255]).buffer);
    expect([...(await sandbox.files.download('bin.dat'))]).toEqual([0, 1, 2, 255]);
    await sandbox.files.upload('blob.txt', new Blob(['blob']));
    expect(new TextDecoder().decode(await sandbox.files.readBytes('blob.txt'))).toBe('blob');
  });

  it('lists through find and removes through rm with quoted paths', async () => {
    const { api, client } = setup();
    const sandbox = await running(client);
    expect(await sandbox.files.list('my dir/')).toEqual([
      { name: 'a.txt', path: 'my dir/a.txt', type: 'file', size: 5 },
      { name: 'link', path: 'my dir/link', type: 'symlink', size: 7 },
      { name: 'src', path: 'my dir/src', type: 'dir', size: 4096 },
    ]);
    expect(api.executions.get('exe_1')).toBe("find 'my dir/' -mindepth 1 -maxdepth 1 -printf '%y\\t%s\\t%f\\0'");
    expect((await sandbox.files.list()).map((e) => e.path)).toEqual(['a.txt', 'link', 'src']);
    expect(api.executions.get('exe_2')).toContain('find . ');
    await sandbox.files.list('-odd');
    expect(api.executions.get('exe_3')).toContain('find ./-odd ');
    await sandbox.files.remove("it's", { recursive: true });
    expect(api.executions.get('exe_4')).toBe(`rm -rf -- 'it'"'"'s'`);
    await sandbox.files.remove('a.txt');
    expect(api.executions.get('exe_5')).toBe('rm -f -- a.txt');
  });

  it('shellQuote', () => {
    expect(shellQuote('plain/path.txt')).toBe('plain/path.txt');
    expect(shellQuote('')).toBe("''");
    expect(shellQuote('$(x)')).toBe("'$(x)'");
  });
});

describe('ports, services, snapshots', () => {
  it('exposes a preview port once and reuses it', async () => {
    const { api, client } = setup();
    const sandbox = await running(client);
    expect(await sandbox.previewUrl(3000)).toBe('https://3000-abc123.hbox.tr');
    expect(await sandbox.previewUrl(3000)).toBe('https://3000-abc123.hbox.tr');
    expect(api.paths().filter((p) => p === 'POST /v1/sandboxes/sbx_1/ports')).toHaveLength(1);
    expect(await sandbox.ports.list()).toHaveLength(1);
    await sandbox.ports.remove('prt_3000');
    expect(await sandbox.ports.list()).toHaveLength(0);
  });

  it('manages background services', async () => {
    const { client } = setup();
    const sandbox = await running(client);
    const svc = await sandbox.services.create('web', 'npm start', { restart: 'always' });
    expect(svc.name).toBe('web');
    expect((await sandbox.services.stop('web')).state).toBe('stopped');
    expect((await sandbox.services.start('web')).state).toBe('running');
    expect((await sandbox.services.restart('web')).enabled).toBe(true);
    expect((await sandbox.services.logs('web', { tail: 10 })).output).toContain('listening');
    expect(await sandbox.services.list()).toHaveLength(1);
    await sandbox.services.delete('web');
    expect(await sandbox.services.list()).toHaveLength(0);
  });

  it('takes a snapshot and waits until ready', async () => {
    const { api, client } = setup();
    const sandbox = await running(client);
    const snap = await sandbox.snapshot('base', { pollIntervalMs: 1 });
    expect(snap.status).toBe('ready');
    expect(api.snapshotPolls).toBe(2);
    expect(api.requests.find((r) => r.url.pathname === '/v1/snapshots' && r.method === 'GET')?.url.search).toContain(
      'search=base',
    );
    const quick = await sandbox.snapshot('other', { wait: false });
    expect(quick.status).toBe('creating');
  });
});

describe('request headers', () => {
  it('rejects reserved and invalid extra headers', async () => {
    const { client } = setup();
    await expect(client.sandboxes.get('sbx_1', { headers: { Authorization: 'x' } })).rejects.toBeInstanceOf(
      HadronboxConfigError,
    );
    await expect(client.sandboxes.get('sbx_1', { headers: { 'X-Ok': 'a\nb' } })).rejects.toBeInstanceOf(
      HadronboxConfigError,
    );
  });
});

describe('sse', () => {
  it('parses events, comments, multi-line data and an unterminated last event', async () => {
    const text = ': ping\nevent: stdout\ndata: "a\\nb"\n\nevent:stderr\r\ndata:x\ndata: y\n\ndata: tail';
    const body = new Response(text).body;
    const events = [];
    for await (const event of readEvents(body)) events.push(event);
    expect(events).toEqual([
      { event: 'stdout', data: 'a\nb' },
      { event: 'stderr', data: 'x\ny' },
      { event: 'message', data: 'tail' },
    ]);
  });

  it('decodes both encodings and drops events without data', () => {
    expect(decodeData('a\\nb', 'escaped')).toBe('a\nb');
    expect(decodeData('not json', 'json')).toBe('not json');
    expect(decodeData('42', 'json')).toBe('42');
    expect(streamEncoding(new Headers({ 'x-sse-data-encoding': ' JSON ' }))).toBe('json');
    expect(streamEncoding(new Headers())).toBe('escaped');
    const parser = new SseParser();
    expect(parser.feed('event: exit')).toBeUndefined();
    expect(parser.feed('')).toBeUndefined();
    expect(parser.flush()).toBeUndefined();
  });
});
