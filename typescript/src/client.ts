import { HadronboxConfigError } from './errors.js';
import { GeneratedResources } from './generated/operations.js';
import { Sandbox, type CreateSandboxOptions, type CreateSandboxParams } from './sandbox.js';
import { HttpTransport, normalizeBaseUrl, positiveMs, type FetchLike, type Transport } from './transport.js';
import { SDK_VERSION } from './version.js';

/** Versioned base URL of the public API (the SDK only talks to /v1). */
export const DEFAULT_BASE_URL = 'https://api.hadronbox.tr/v1';
export const DEFAULT_TIMEOUT_MS = 30_000;
/**
 * Longest wait for the next chunk of a stream body (`sandboxes.streamOutput`). The API sends a `: ping` heartbeat comment
 * every 15 s while the stream is open, so any value above ~30 s only ends a dead connection. 60 s
 * = four missed heartbeats: a dead connection is noticed within a minute, a quiet command is never cut off.
 */
export const DEFAULT_STREAM_IDLE_TIMEOUT_MS = 60_000;
export const DEFAULT_MAX_RETRIES = 2;
export const DEFAULT_MAX_RETRY_DELAY_MS = 60_000;
/** The server derives the `sdk-ts` client family from this prefix. */
export const USER_AGENT = `hadronbox-sdk-ts/${SDK_VERSION}`;

export interface HadronboxClientOptions {
  /** API key (`hb_live_…`). Defaults to the HADRONBOX_API_KEY environment variable. */
  readonly apiKey?: string;
  /** Defaults to HADRONBOX_BASE_URL, then https://api.hadronbox.tr/v1. https only (http for localhost). */
  readonly baseUrl?: string;
  /**
   * Per-attempt timeout in ms, a positive integer (default 30 000). For stream operations it covers connect + response
   * headers only.
   */
  readonly timeoutMs?: number;
  /**
   * Stream operations: longest wait for the next chunk in ms (default 60 000; `null` = no limit). The API's 15 s
   * heartbeat keeps a quiet command's stream alive, so only a dead connection (no bytes, not even a heartbeat, for
   * longer) ends the stream with HadronboxConnectionError.
   */
  readonly streamIdleTimeoutMs?: number | null;
  /**
   * Retries after 429 (every method), 503 + Retry-After (GET/PUT/DELETE) and network errors (GET/PUT only; a DELETE
   * that may have gone through is not repeated). Default 2.
   */
  readonly maxRetries?: number;
  /** A Retry-After longer than this is not waited for: the error is thrown at once. Default 60 000 ms. */
  readonly maxRetryDelayMs?: number;
  /** Custom fetch (tests, proxies). Defaults to the global fetch. */
  readonly fetch?: FetchLike;
  /** Appended to the SDK User-Agent, e.g. `my-app/1.2`. Control characters (CR, LF, …) are rejected. */
  readonly userAgentSuffix?: string;
  /** Deprecation warnings (default console.warn). */
  readonly onWarning?: (message: string) => void;
  /** Wait implementation for retries (tests). */
  readonly sleep?: (ms: number) => Promise<void>;
}

function env(name: string): string | undefined {
  const value = (globalThis as { process?: { env?: Record<string, string | undefined> } }).process?.env?.[name];
  return value === '' ? undefined : value;
}

function nonNegativeInteger(name: string, value: number): number {
  if (!Number.isInteger(value) || value < 0) throw new HadronboxConfigError(`${name} must be a non-negative integer`);
  return value;
}

/**
 * hadronbox public API client.
 *
 * ```ts
 * const hb = new HadronboxClient(); // apiKey defaults to HADRONBOX_API_KEY
 * await using sbx = await hb.createSandbox({ name: 'web-1' }); // waits until running, deleted at the end of the scope
 * const { stdout } = await sbx.exec('uname -a');
 * ```
 *
 * The generated resources (`hb.sandboxes`, `hb.ports`, `hb.snapshots`, `hb.services` …) map one method to one
 * endpoint; `createSandbox` / `sandbox` return a {@link Sandbox} with the helpers.
 */
export class HadronboxClient extends GeneratedResources {
  readonly baseUrl: string;
  /** @internal Wait used by the polling helpers (the `sleep` option). */
  readonly sleep: (ms: number) => Promise<void>;

  constructor(options: HadronboxClientOptions = {}) {
    const apiKey = options.apiKey ?? env('HADRONBOX_API_KEY');
    if (!apiKey) throw new HadronboxConfigError('apiKey is required (option apiKey or HADRONBOX_API_KEY)');
    if (/[\r\n]/.test(apiKey)) throw new HadronboxConfigError('apiKey must not contain line breaks');
    const baseUrl = normalizeBaseUrl(options.baseUrl ?? env('HADRONBOX_BASE_URL') ?? DEFAULT_BASE_URL);
    const suffix = options.userAgentSuffix;
    if (suffix !== undefined && /[\u0000-\u001f\u007f]/.test(suffix)) {
      throw new HadronboxConfigError('userAgentSuffix must not contain control characters (CR, LF, …)');
    }
    const fetchImpl = options.fetch ?? (globalThis.fetch as FetchLike | undefined);
    if (!fetchImpl) throw new HadronboxConfigError('no fetch implementation: use Node.js >= 20 or pass options.fetch');
    const sleep = options.sleep ?? ((ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms)));
    const transport: Transport = new HttpTransport({
      apiKey,
      baseUrl,
      userAgent: suffix ? `${USER_AGENT} ${suffix}` : USER_AGENT,
      fetch: fetchImpl,
      timeoutMs: positiveMs('timeoutMs', options.timeoutMs ?? DEFAULT_TIMEOUT_MS),
      streamIdleTimeoutMs:
        options.streamIdleTimeoutMs === null
          ? null
          : positiveMs('streamIdleTimeoutMs', options.streamIdleTimeoutMs ?? DEFAULT_STREAM_IDLE_TIMEOUT_MS),
      maxRetries: nonNegativeInteger('maxRetries', options.maxRetries ?? DEFAULT_MAX_RETRIES),
      maxRetryDelayMs: nonNegativeInteger('maxRetryDelayMs', options.maxRetryDelayMs ?? DEFAULT_MAX_RETRY_DELAY_MS),
      sleep,
      warn: options.onWarning ?? ((message) => console.warn(message)),
    });
    super(transport);
    this.baseUrl = baseUrl;
    this.sleep = sleep;
  }

  /** Create a machine; by default wait until it is `running` (`options.wait: false` returns at once). */
  createSandbox(params: CreateSandboxParams, options: CreateSandboxOptions = {}): Promise<Sandbox> {
    return Sandbox.createWith(this, params, options);
  }

  /** Handle of an existing machine (fetched once; HadronboxApiError SANDBOX_NOT_FOUND if it does not exist). */
  sandbox(id: string): Promise<Sandbox> {
    return Sandbox.connectWith(this, id);
  }
}
