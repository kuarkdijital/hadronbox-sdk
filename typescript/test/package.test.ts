import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import * as sdk from '../src/index.js';
import { SDK_VERSION } from '../src/version.js';

/** Package metadata of @hadronbox/sdk: own semver, 0.x until the API is GA, published from the public SDK repository. */

const pkg = JSON.parse(readFileSync(new URL('../package.json', import.meta.url), 'utf8')) as Record<string, unknown>;

describe('@hadronbox/sdk package', () => {
  it('is publishable as 0.x and its version matches SDK_VERSION', () => {
    expect(pkg['name']).toBe('@hadronbox/sdk');
    expect(pkg['private']).toBeUndefined();
    expect(pkg['version']).toBe(SDK_VERSION);
    expect(SDK_VERSION).toMatch(/^0\.\d+\.\d+$/);
    expect(pkg['publishConfig']).toEqual({ access: 'public', provenance: true });
    expect(pkg['repository']).toMatchObject({ type: 'git', directory: 'typescript' });
    expect(pkg['files']).toEqual(['dist', 'README.md', 'CHANGELOG.md', 'LICENSE']);
    expect(pkg['type']).toBe('module');
    expect(pkg['exports']).toEqual({ '.': { types: './dist/index.d.ts', import: './dist/index.js' } });
  });

  it('has no runtime dependencies and no publish hooks', () => {
    expect(pkg['dependencies']).toBeUndefined();
    // The monorepo package has none; the public repository's copy pins its build and test tools.
    const dev = Object.keys((pkg['devDependencies'] as Record<string, string> | undefined) ?? {}).sort();
    expect([[], ['@types/node', 'typescript', 'vitest']]).toContainEqual(dev);
    const scripts = pkg['scripts'] as Record<string, string>;
    expect(Object.keys(scripts).filter((name) => /publish|release|prepack|prepare/.test(name))).toEqual([]);
  });

  it('exports the client, the errors, the helpers and the generated route table', () => {
    for (const name of [
      'HadronboxClient',
      'HadronboxApiError',
      'HadronboxRateLimitError',
      'HadronboxTimeoutError',
      'CommandExitError',
      'SandboxStateError',
      'Sandbox',
      'SseParser',
      'readEvents',
      'OPERATIONS',
      'ERROR_CODES',
      'SandboxesResource',
    ]) {
      expect(sdk, name).toHaveProperty(name);
    }
  });
});
