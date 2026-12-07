import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { API_PREFIX, ERROR_CODES, HadronboxClient, OPERATIONS } from '../src/index.js';
import type { OperationDef } from '../src/transport.js';
import { createSpecMock, loadSpec, sample, type Spec } from './spec-mock.js';

/**
 * Contract test: every SDK method's path + method exists in openapi/public-v1.json (both SDKs), the SDKs
 * cover every public operation, and every generated TypeScript method works against the spec-derived mock.
 */

const spec: Spec = loadSpec();
const PYTHON_GENERATED = fileURLToPath(new URL('../../python/hadronbox/_generated.py', import.meta.url));

function specOperations(): Map<string, { method: string; path: string }> {
  const found = new Map<string, { method: string; path: string }>();
  for (const [path, item] of Object.entries(spec.paths)) {
    for (const [method, op] of Object.entries(item))
      found.set(String(op['operationId']), { method: method.toUpperCase(), path });
  }
  return found;
}

function pythonOperations(): Map<string, { method: string; path: string; params: string[] }> {
  const source = readFileSync(PYTHON_GENERATED, 'utf8');
  const rows = [
    ...source.matchAll(
      /^ {4}"([^"]+)": Operation\("([^"]+)", "([A-Z]+)", "([^"]+)", \(([^)]*)\), "(json|empty|stream|binary)"\),$/gm,
    ),
  ];
  return new Map(
    rows.map((m) => [
      m[1] as string,
      {
        method: m[3] as string,
        path: m[4] as string,
        params: [...(m[5] as string).matchAll(/"([^"]+)"/g)].map((p) => p[1] as string),
      },
    ]),
  );
}

const operations = Object.values(OPERATIONS) as OperationDef[];

describe('SDK ↔ openapi/public-v1.json contract', () => {
  it('every TypeScript SDK operation exists in the spec with the same method and path', () => {
    const fromSpec = specOperations();
    for (const op of operations) {
      expect(fromSpec.get(op.id), op.id).toEqual({ method: op.method, path: `${API_PREFIX}${op.path}` });
      expect(op.pathParams, op.id).toEqual([...op.path.matchAll(/\{([^}]+)\}/g)].map((m) => m[1]));
    }
  });

  it('the TypeScript SDK covers every public operation', () => {
    expect(new Set(Object.keys(OPERATIONS))).toEqual(new Set(specOperations().keys()));
  });

  it('every Python SDK operation exists in the spec with the same method and path, and covers all of them', () => {
    const fromSpec = specOperations();
    const python = pythonOperations();
    expect(python.size).toBe(fromSpec.size);
    for (const [id, op] of python) {
      expect(fromSpec.get(id), id).toEqual({ method: op.method, path: `${API_PREFIX}${op.path}` });
      expect(op.params, id).toEqual([...op.path.matchAll(/\{([^}]+)\}/g)].map((m) => m[1]));
    }
  });

  it('ERROR_CODES equals the public error catalogue', () => {
    expect([...ERROR_CODES]).toEqual(spec.components.schemas['ErrorCode']?.['enum']);
  });

  it('every operation has a resource method on the client', () => {
    const hb = new HadronboxClient({ apiKey: 'hb_live_test', fetch: createSpecMock(spec).fetch });
    for (const op of operations) {
      const [resource, name] = op.id.split('.') as [string, string];
      const target = (hb as unknown as Record<string, Record<string, unknown>>)[resource];
      expect(typeof target?.[name], op.id).toBe('function');
    }
  });

  it('every generated method round-trips against the spec-derived mock', async () => {
    const mock = createSpecMock(spec);
    const hb = new HadronboxClient({ apiKey: 'hb_live_test', fetch: mock.fetch });
    for (const op of operations) {
      const [resource, name] = op.id.split('.') as [string, string];
      const method = (hb as unknown as Record<string, Record<string, (...args: unknown[]) => Promise<unknown>>>)[
        resource
      ]?.[name];
      const specOp = spec.paths[`${API_PREFIX}${op.path}`]?.[op.method.toLowerCase()] ?? {};
      const args: unknown[] = op.pathParams.map(() => 'sbx_1');
      const requestBody = specOp['requestBody'] as
        { content: Record<string, { schema: Record<string, unknown> }> } | undefined;
      if (requestBody?.content['application/octet-stream']) args.push(new Uint8Array([0, 1, 255]));
      else if (requestBody) args.push(sample(spec, requestBody.content['application/json']?.schema ?? {}));
      const required = ((specOp['parameters'] ?? []) as Array<Record<string, unknown>>).filter(
        (p) => p['in'] === 'query' && p['required'],
      );
      if (required.length > 0)
        args.push(Object.fromEntries(required.map((p) => [String(p['name']), 'workspace/a.txt'])));
      const result = await method?.call((hb as unknown as Record<string, unknown>)[resource], ...args);
      expect(mock.calls.at(-1)?.operationId, op.id).toBe(op.id);
      if (op.response === 'empty') expect(result, op.id).toBeUndefined();
      else if (op.response === 'stream') expect(result, op.id).toBeInstanceOf(Response);
      else if (op.response === 'binary') expect(result, op.id).toBeInstanceOf(Uint8Array);
      else expect((result as { data?: unknown }).data, op.id).toBeDefined();
    }
    expect(mock.calls).toHaveLength(operations.length);
  });

  it('core operations: list, create, get, exec, me, usage against the mock', async () => {
    const mock = createSpecMock(spec);
    const hb = new HadronboxClient({ apiKey: 'hb_live_test', fetch: mock.fetch });
    const listed = await hb.sandboxes.list({ limit: 5, status: 'running' });
    const created = await hb.sandboxes.create({ name: 'web-1', size: 'small' });
    const fetched = await hb.sandboxes.get(created.data.sandboxId);
    const started = await hb.sandboxes.exec(fetched.data.sandboxId, { command: 'ls -la' });
    const me = await hb.me.get();
    const usage = await hb.usage.summary();
    expect(listed.data[0]?.name).toBe('web-1');
    expect(started.data.executionId).toBe('exe_3f2a');
    expect(['session', 'api_key']).toContain(me.data.auth.type);
    expect(typeof usage.data.machineHours).toBe('number');
    expect(mock.calls.map((c) => c.template)).toEqual([
      '/v1/sandboxes',
      '/v1/sandboxes',
      '/v1/sandboxes/{id}',
      '/v1/sandboxes/{id}/exec',
      '/v1/me',
      '/v1/usage/summary',
    ]);
    expect(mock.calls[0]?.query).toEqual({ limit: '5', status: 'running' });
  });

  it('the spec mock rejects requests outside the contract', async () => {
    const mock = createSpecMock(spec);
    await expect(mock.fetch('https://api.hadronbox.tr/v1/me', { method: 'DELETE' })).rejects.toThrow(/not in openapi/);
    await expect(mock.fetch('https://api.hadronbox.tr/v1/sandboxes?bogus=1', { method: 'GET' })).rejects.toThrow(
      /undeclared/,
    );
    await expect(mock.fetch('https://api.hadronbox.tr/v1/sandboxes/x/files', { method: 'GET' })).rejects.toThrow(
      /missing required/,
    );
    await expect(mock.fetch('https://api.hadronbox.tr/v1/sandboxes', { method: 'POST' })).rejects.toThrow(
      /missing body/,
    );
    await expect(mock.fetch('https://api.hadronbox.tr/v1/sandboxes', { method: 'POST', body: '{}' })).rejects.toThrow(
      /lacks name/,
    );
    await expect(mock.fetch('https://api.hadronbox.tr/v1/me', { method: 'GET', body: '{}' })).rejects.toThrow(
      /takes no body/,
    );
    await expect(mock.fetch('https://evil.example/v1/me', { method: 'GET' })).rejects.toThrow(/outside the base URL/);
  });
});
