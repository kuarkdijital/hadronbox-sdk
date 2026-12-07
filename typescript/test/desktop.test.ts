import { describe, expect, it } from 'vitest';
import { HadronboxClient, pngSize, toBase64, type Sandbox } from '../src/index.js';
import { FAKE_API_KEY, FakeApi } from './fake-api.js';

/** Desktop automation helpers (kurul Ö8): sandbox.desktop.screenshot() / .action() and the shortcuts. */

function setup() {
  const api = new FakeApi();
  const client = new HadronboxClient({
    apiKey: FAKE_API_KEY,
    baseUrl: 'https://api.test/v1',
    fetch: api.fetch,
    sleep: async () => undefined,
  });
  return { api, client };
}

async function desktop(): Promise<{ api: FakeApi; sandbox: Sandbox }> {
  const { api, client } = setup();
  const sandbox = await client.createSandbox({ name: 'demo' }, { pollIntervalMs: 10 });
  (api.machines.get(sandbox.id) as Record<string, unknown>)['imageKind'] = 'desktop';
  return { api, sandbox };
}

describe('sandbox.desktop', () => {
  it('screenshot returns the PNG, its size and base64; scale goes in the query', async () => {
    const { api, sandbox } = await desktop();
    const shot = await sandbox.desktop.screenshot();
    expect([shot.width, shot.height]).toEqual([1280, 800]);
    expect(shot.data[1]).toBe(0x50);
    expect(atob(shot.base64()).charCodeAt(0)).toBe(0x89);
    expect(api.requests.at(-1)?.url.pathname).toBe('/v1/sandboxes/sbx_1/desktop/screenshot');
    expect(api.requests.at(-1)?.url.searchParams.has('scale')).toBe(false);
    await sandbox.desktop.screenshot({ scale: 50 });
    expect(api.requests.at(-1)?.url.searchParams.get('scale')).toBe('50');
  });

  it('helpers send the documented action bodies', async () => {
    const { api, sandbox } = await desktop();
    expect(await sandbox.desktop.action({ action: 'click', x: 10, y: 20 })).toEqual({ action: 'click' });
    await sandbox.desktop.click(undefined, undefined, { button: 'right' });
    await sandbox.desktop.doubleClick(1, 2);
    await sandbox.desktop.click(3, 4, { clicks: 3 });
    await sandbox.desktop.move(5, 6);
    await sandbox.desktop.drag({ x: 1, y: 2 }, { x: 3, y: 4 });
    await sandbox.desktop.type('merhaba');
    await sandbox.desktop.key('ctrl+l');
    await sandbox.desktop.scroll('down', { amount: 5, x: 7, y: 8 });
    await sandbox.desktop.wait(500);
    expect(await sandbox.desktop.cursorPosition()).toEqual({ x: 11, y: 22 });
    expect(api.desktopActions).toEqual([
      { action: 'click', x: 10, y: 20 },
      { action: 'right_click' },
      { action: 'double_click', x: 1, y: 2 },
      { action: 'triple_click', x: 3, y: 4 },
      { action: 'move', x: 5, y: 6 },
      { action: 'drag', startX: 1, startY: 2, x: 3, y: 4 },
      { action: 'type', text: 'merhaba' },
      { action: 'key', keys: 'ctrl+l' },
      { action: 'scroll', direction: 'down', amount: 5, x: 7, y: 8 },
      { action: 'wait', durationMs: 500 },
      { action: 'cursor_position' },
    ]);
    expect(api.requests.at(-1)?.url.pathname).toBe('/v1/sandboxes/sbx_1/desktop/actions');
    await expect(sandbox.desktop.click(1)).rejects.toThrow(TypeError);
  });

  it('a terminal machine answers DESKTOP_NOT_AVAILABLE', async () => {
    const { client } = setup();
    const sandbox = await client.createSandbox({ name: 'demo' }, { pollIntervalMs: 10 });
    await expect(sandbox.desktop.screenshot()).rejects.toMatchObject({ status: 409, code: 'DESKTOP_NOT_AVAILABLE' });
  });

  it('pngSize refuses non-PNG bytes; toBase64 handles large buffers', () => {
    expect(() => pngSize(new Uint8Array(30))).toThrow(TypeError);
    const big = new Uint8Array(100_000).map((_, i) => i % 256);
    expect(atob(toBase64(big)).length).toBe(100_000);
  });
});
