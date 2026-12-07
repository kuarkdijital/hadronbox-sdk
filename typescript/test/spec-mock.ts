/**
 * Mock API derived from openapi/public-v1.json (SDK tests run against the schema, never against the real API). Every request must match a documented operation (method, path, declared query parameters, JSON body
 * with the required keys); the answer is the documented 2xx body built from the schema (examples first).
 */
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

type Json = null | boolean | number | string | Json[] | { [key: string]: Json };
// The OpenAPI document is untyped JSON; `any` keeps the schema walker short (test helper only).
type Schema = Record<string, any>;

/** `openapi/public-v1.json` in the nearest parent directory (the monorepo root or the exported SDK repository). */
function findSpec(): string {
  let dir = dirname(fileURLToPath(import.meta.url));
  for (;;) {
    const candidate = join(dir, 'openapi', 'public-v1.json');
    if (existsSync(candidate)) return candidate;
    const parent = dirname(dir);
    if (parent === dir) throw new Error('openapi/public-v1.json not found above the test directory');
    dir = parent;
  }
}

export const SPEC_FILE = findSpec();

export interface Spec {
  paths: Record<string, Record<string, Schema>>;
  components: { schemas: Record<string, Schema> };
}

export function loadSpec(): Spec {
  return JSON.parse(readFileSync(SPEC_FILE, 'utf8')) as Spec;
}

export function resolve(spec: Spec, schema: Schema): Schema {
  let current = schema;
  while (typeof current['$ref'] === 'string') {
    const name = String(current['$ref']).split('/').pop() as string;
    current = spec.components.schemas[name] as Schema;
  }
  return current;
}

export function sample(spec: Spec, input: Schema, depth = 0): Json {
  const schema = resolve(spec, input);
  if (Array.isArray(schema['allOf'])) {
    return Object.assign({}, ...schema['allOf'].map((part: Schema) => sample(spec, part, depth + 1))) as Json;
  }
  if (schema['example'] !== undefined) return schema['example'] as Json;
  if (Array.isArray(schema['enum'])) return schema['enum'][0] as Json;
  switch (schema['type']) {
    case 'string':
      return schema['format'] === 'date-time' ? '2026-11-25T12:00:00.000Z' : 'text';
    case 'number':
    case 'integer':
      return (schema['minimum'] as number | undefined) ?? 1;
    case 'boolean':
      return true;
    case 'array':
      return depth < 8 ? [sample(spec, schema['items'] as Schema, depth + 1)] : [];
    default:
      if (schema['type'] === 'object' || schema['properties']) {
        return Object.fromEntries(
          Object.entries((schema['properties'] ?? {}) as Record<string, Schema>).map(([key, child]) => [
            key,
            sample(spec, child, depth + 1),
          ]),
        );
      }
      return null;
  }
}

export interface MockCall {
  operationId: string;
  method: string;
  url: string;
  template: string;
  query: Record<string, string>;
  headers: Record<string, string>;
  body: unknown;
}

export interface SpecMock {
  fetch: (input: string, init: RequestInit) => Promise<Response>;
  calls: MockCall[];
}

export function createSpecMock(spec: Spec, baseUrl = 'https://api.hadronbox.tr/v1'): SpecMock {
  const calls: MockCall[] = [];
  const routes = Object.entries(spec.paths).map(([path, item]) => ({
    path,
    item,
    pattern: new RegExp(`^${path.replace(/[.*+?^$()|[\]\\]/g, '\\$&').replace(/\{[^}]+\}/g, '[^/]+')}$`),
  }));
  const fetch = async (input: string, init: RequestInit): Promise<Response> => {
    if (!input.startsWith(baseUrl)) throw new Error(`request outside the base URL: ${input}`);
    const url = new URL(input);
    const method = String(init.method ?? 'GET').toLowerCase();
    const candidates = routes
      .filter((route) => route.pattern.test(url.pathname) && route.item[method])
      .sort((a, b) => (a.path.match(/\{/g) ?? []).length - (b.path.match(/\{/g) ?? []).length);
    const route = candidates[0];
    if (!route) throw new Error(`${method.toUpperCase()} ${url.pathname} is not in openapi/public-v1.json`);
    const operation = route.item[method] as Schema;
    const declared = new Map<string, Schema>(
      ((operation['parameters'] ?? []) as Schema[])
        .filter((p) => p['in'] === 'query')
        .map((p) => [String(p['name']), p]),
    );
    const query = Object.fromEntries(url.searchParams.entries());
    for (const name of Object.keys(query)) {
      if (!declared.has(name)) throw new Error(`undeclared query parameter ${name} for ${operation['operationId']}`);
    }
    for (const [name, param] of declared) {
      if (param['required'] && !(name in query))
        throw new Error(`missing required query ${name} for ${operation['operationId']}`);
    }
    const body = typeof init.body === 'string' ? (JSON.parse(init.body) as unknown) : undefined;
    const requestBody = operation['requestBody'] as Schema | undefined;
    if (requestBody?.['content']['application/octet-stream']) {
      const headers = new Headers(init.headers);
      if (!(init.body instanceof Uint8Array) || headers.get('content-type') !== 'application/octet-stream')
        throw new Error(`${operation['operationId']} takes an application/octet-stream body`);
    } else if (requestBody) {
      const schema = resolve(spec, requestBody['content']['application/json']['schema'] as Schema);
      if (requestBody['required'] && body === undefined)
        throw new Error(`missing body for ${operation['operationId']}`);
      for (const key of (schema['required'] ?? []) as string[]) {
        if (!body || typeof body !== 'object' || !(key in body))
          throw new Error(`body of ${operation['operationId']} lacks ${key}`);
      }
    } else if (body !== undefined) {
      throw new Error(`${operation['operationId']} takes no body`);
    }
    calls.push({
      operationId: String(operation['operationId']),
      method: method.toUpperCase(),
      url: input,
      template: route.path,
      query,
      headers: { ...(init.headers as Record<string, string>) },
      body,
    });
    const status = Object.keys(operation['responses'] as Schema)
      .filter((code) => code.startsWith('2'))
      .sort()[0] as string;
    const content = ((operation['responses'] as Schema)[status]['content'] ?? {}) as Schema;
    if (content['application/json']) {
      return new Response(JSON.stringify(sample(spec, content['application/json']['schema'] as Schema)), {
        status: Number(status),
        headers: { 'content-type': 'application/json' },
      });
    }
    const binary = ['application/octet-stream', 'image/png'].find((type) => content[type]);
    if (binary) {
      return new Response(new Uint8Array([0, 1, 255]), {
        status: Number(status),
        headers: { 'content-type': binary },
      });
    }
    if (content['text/event-stream']) {
      return new Response('event: exit\ndata: 0\n\n', {
        status: Number(status),
        headers: { 'content-type': 'text/event-stream' },
      });
    }
    return new Response(null, { status: Number(status) });
  };
  return { fetch, calls };
}
