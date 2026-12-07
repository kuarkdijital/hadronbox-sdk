// Code generated from openapi/public-v1.json. DO NOT EDIT.

// Route table and resource classes of the public API v1. Paths are relative to the versioned base URL
// (default https://api.hadronbox.tr/v1); the transport in ../transport.ts does auth, retries and errors.
import type { OperationDef, RequestOptions, Transport } from '../transport.js';
import type * as S from './schema.js';

/** Version prefix of every public path in openapi/public-v1.json (part of the default base URL). */
export const API_PREFIX = '/v1';

/** Published error codes (never renamed or reused; new ones may appear — handle unknown codes by HTTP status). */
export const ERROR_CODES = [
  "VALIDATION",
  "SESSION_INVALID",
  "EMAIL_NOT_VERIFIED",
  "NOT_A_MEMBER",
  "FORBIDDEN_ROLE",
  "SESSION_REQUIRED",
  "INVALID_API_KEY",
  "PLAN_UPGRADE_REQUIRED",
  "PLAN_LIMIT_MACHINES",
  "PLAN_LIMIT_SNAPSHOTS",
  "PLAN_CATALOG_MISSING",
  "NAME_TAKEN",
  "ENCRYPTION_UNAVAILABLE",
  "SANDBOX_NOT_FOUND",
  "SANDBOX_NOT_SNAPSHOTTABLE",
  "SNAPSHOT_NOT_FOUND",
  "SNAPSHOT_NOT_READY",
  "TEMPLATE_NOT_FOUND",
  "RESERVED_ENV_KEY",
  "CONFLICTING_SOURCE",
  "INVALID_STATE",
  "SANDBOX_HOST_BUSY",
  "SANDBOX_HOST_UNAVAILABLE",
  "HOST_CAPACITY_EXHAUSTED",
  "MACHINE_IMAGE_UNAVAILABLE",
  "SNAPSHOTS_UNAVAILABLE",
  "PLAN_LIMIT_SIZE",
  "ACCOUNT_SUSPENDED",
  "ACCOUNT_INACTIVE",
  "MACHINE_OWNER_SUSPENDED",
  "AUTO_PAUSE_REQUIRED",
  "IDLE_TIMEOUT_OUT_OF_RANGE",
  "ACCOUNT_DELETION_PENDING",
  "MACHINE_ABUSE_HOLD",
  "RATE_LIMITED",
  "CLI_UPGRADE_REQUIRED",
  "UNAUTHENTICATED",
  "ORGANIZATION_DELETION_PENDING",
  "INSUFFICIENT_SCOPE",
  "NEW_ACCOUNT_LIMIT",
  "TERMINAL_SESSION_NOT_FOUND",
  "PLAN_LIMIT_TERMINALS",
  "TERMINAL_LIMIT_MACHINE",
  "PORT_NOT_FOUND",
  "PORT_ALREADY_EXPOSED",
  "PORT_RESERVED",
  "PLAN_LIMIT_PORTS",
  "FEATURE_NOT_AVAILABLE",
  "EDGE_UNAVAILABLE",
  "PREVIEW_BLOCKED",
  "ORG_REQUIRES_TWO_FACTOR",
  "TOOLS_WITH_SNAPSHOT",
  "TOOLS_DISK_BUDGET",
  "TOOL_NOT_FOUND",
  "TOOL_NOT_RETRYABLE",
  "CREDIT_INSUFFICIENT",
  "PLAN_LIMIT_SERVICES",
  "SERVICE_NOT_FOUND",
  "SERVICE_NAME_TAKEN",
  "SERVICES_UNSUPPORTED",
  "SERVICE_DISABLED",
  "WORKSPACE_SIZE_NOT_ALLOWED",
  "WORKSPACE_SHRINK_REFUSED",
  "WORKSPACE_GROW_UNAVAILABLE",
  "DESKTOP_SIZE_TOO_SMALL",
  "COMMAND_BLOCKED",
  "BUDGET_EXCEEDED",
  "BUDGET_NOT_FOUND",
  "BUDGET_EXISTS",
  "SCHEDULE_NOT_FOUND",
  "SCHEDULE_LIMIT",
  "SCHEDULE_NEW_ORGANIZATION",
  "SCHEDULE_CRON_INVALID",
  "SCHEDULE_DISABLED",
  "SCHEDULE_AGENT_DISABLED",
  "TRIGGER_UNAUTHORIZED",
  "TRIGGER_PAYLOAD_TOO_LARGE",
  "AGENT_RUNS_DISABLED",
  "AGENT_RUN_NOT_FOUND",
  "REPO_URL_INVALID",
  "AGENT_RUN_SECRET_NOT_FOUND",
  "AGENT_RUN_NOT_CANCELLABLE",
  "AGENT_RUN_LIMIT",
  "AGENT_RUN_GROUP_NOT_FOUND",
  "DESKTOP_AUTOMATION_DISABLED",
  "DESKTOP_NOT_AVAILABLE",
  "DESKTOP_AUTOMATION_UNSUPPORTED",
] as const;

export const OPERATIONS = {
  'agents.cancelRun': { id: 'agents.cancelRun', method: 'POST', path: '/agent-runs/{id}/cancel', pathParams: ['id'], response: 'json' },
  'agents.cancelRunGroup': { id: 'agents.cancelRunGroup', method: 'POST', path: '/agent-run-groups/{id}/cancel', pathParams: ['id'], response: 'json' },
  'agents.createRunGroup': { id: 'agents.createRunGroup', method: 'POST', path: '/agent-run-groups', pathParams: [], response: 'json' },
  'agents.getRun': { id: 'agents.getRun', method: 'GET', path: '/agent-runs/{id}', pathParams: ['id'], response: 'json' },
  'agents.getRunGroup': { id: 'agents.getRunGroup', method: 'GET', path: '/agent-run-groups/{id}', pathParams: ['id'], response: 'json' },
  'agents.listRunGroups': { id: 'agents.listRunGroups', method: 'GET', path: '/agent-run-groups', pathParams: [], response: 'json' },
  'agents.listRuns': { id: 'agents.listRuns', method: 'GET', path: '/agent-runs', pathParams: [], response: 'json' },
  'agents.startRun': { id: 'agents.startRun', method: 'POST', path: '/agent-runs', pathParams: [], response: 'json' },
  'agents.streamRunOutput': { id: 'agents.streamRunOutput', method: 'GET', path: '/agent-runs/{id}/output', pathParams: ['id'], response: 'stream' },
  'credits.createBudget': { id: 'credits.createBudget', method: 'POST', path: '/credits/budgets', pathParams: [], response: 'json' },
  'credits.deleteBudget': { id: 'credits.deleteBudget', method: 'DELETE', path: '/credits/budgets/{id}', pathParams: ['id'], response: 'empty' },
  'credits.get': { id: 'credits.get', method: 'GET', path: '/credits', pathParams: [], response: 'json' },
  'credits.ledger': { id: 'credits.ledger', method: 'GET', path: '/credits/ledger', pathParams: [], response: 'json' },
  'credits.listBudgets': { id: 'credits.listBudgets', method: 'GET', path: '/credits/budgets', pathParams: [], response: 'json' },
  'credits.packages': { id: 'credits.packages', method: 'GET', path: '/credits/packages', pathParams: [], response: 'json' },
  'credits.updateBudget': { id: 'credits.updateBudget', method: 'PATCH', path: '/credits/budgets/{id}', pathParams: ['id'], response: 'json' },
  'credits.usage': { id: 'credits.usage', method: 'GET', path: '/credits/usage', pathParams: [], response: 'json' },
  'desktop.action': { id: 'desktop.action', method: 'POST', path: '/sandboxes/{id}/desktop/actions', pathParams: ['id'], response: 'json' },
  'desktop.screenshot': { id: 'desktop.screenshot', method: 'GET', path: '/sandboxes/{id}/desktop/screenshot', pathParams: ['id'], response: 'binary' },
  'me.get': { id: 'me.get', method: 'GET', path: '/me', pathParams: [], response: 'json' },
  'ports.createToken': { id: 'ports.createToken', method: 'POST', path: '/sandboxes/{id}/ports/{portId}/tokens', pathParams: ['id', 'portId'], response: 'json' },
  'ports.expose': { id: 'ports.expose', method: 'POST', path: '/sandboxes/{id}/ports', pathParams: ['id'], response: 'json' },
  'ports.get': { id: 'ports.get', method: 'GET', path: '/sandboxes/{id}/ports/{portId}', pathParams: ['id', 'portId'], response: 'json' },
  'ports.list': { id: 'ports.list', method: 'GET', path: '/sandboxes/{id}/ports', pathParams: ['id'], response: 'json' },
  'ports.remove': { id: 'ports.remove', method: 'DELETE', path: '/sandboxes/{id}/ports/{portId}', pathParams: ['id', 'portId'], response: 'empty' },
  'ports.revokeToken': { id: 'ports.revokeToken', method: 'DELETE', path: '/sandboxes/{id}/ports/{portId}/tokens/{jti}', pathParams: ['id', 'portId', 'jti'], response: 'empty' },
  'sandboxes.addTools': { id: 'sandboxes.addTools', method: 'POST', path: '/sandboxes/{id}/tools', pathParams: ['id'], response: 'json' },
  'sandboxes.bulkPause': { id: 'sandboxes.bulkPause', method: 'POST', path: '/sandboxes/bulk/pause', pathParams: [], response: 'json' },
  'sandboxes.bulkResume': { id: 'sandboxes.bulkResume', method: 'POST', path: '/sandboxes/bulk/resume', pathParams: [], response: 'json' },
  'sandboxes.cancelExecution': { id: 'sandboxes.cancelExecution', method: 'POST', path: '/sandboxes/{id}/executions/{executionId}/cancel', pathParams: ['id', 'executionId'], response: 'json' },
  'sandboxes.create': { id: 'sandboxes.create', method: 'POST', path: '/sandboxes', pathParams: [], response: 'json' },
  'sandboxes.createSchedule': { id: 'sandboxes.createSchedule', method: 'POST', path: '/sandboxes/{id}/schedules', pathParams: ['id'], response: 'json' },
  'sandboxes.destroy': { id: 'sandboxes.destroy', method: 'POST', path: '/sandboxes/{id}/destroy', pathParams: ['id'], response: 'json' },
  'sandboxes.downloadFile': { id: 'sandboxes.downloadFile', method: 'GET', path: '/sandboxes/{id}/files/raw', pathParams: ['id'], response: 'binary' },
  'sandboxes.exec': { id: 'sandboxes.exec', method: 'POST', path: '/sandboxes/{id}/exec', pathParams: ['id'], response: 'json' },
  'sandboxes.get': { id: 'sandboxes.get', method: 'GET', path: '/sandboxes/{id}', pathParams: ['id'], response: 'json' },
  'sandboxes.list': { id: 'sandboxes.list', method: 'GET', path: '/sandboxes', pathParams: [], response: 'json' },
  'sandboxes.listSchedules': { id: 'sandboxes.listSchedules', method: 'GET', path: '/sandboxes/{id}/schedules', pathParams: ['id'], response: 'json' },
  'sandboxes.listTools': { id: 'sandboxes.listTools', method: 'GET', path: '/sandboxes/{id}/tools', pathParams: ['id'], response: 'json' },
  'sandboxes.pause': { id: 'sandboxes.pause', method: 'POST', path: '/sandboxes/{id}/pause', pathParams: ['id'], response: 'json' },
  'sandboxes.readFile': { id: 'sandboxes.readFile', method: 'GET', path: '/sandboxes/{id}/files', pathParams: ['id'], response: 'json' },
  'sandboxes.resume': { id: 'sandboxes.resume', method: 'POST', path: '/sandboxes/{id}/resume', pathParams: ['id'], response: 'json' },
  'sandboxes.retryTool': { id: 'sandboxes.retryTool', method: 'POST', path: '/sandboxes/{id}/tools/{toolId}/retry', pathParams: ['id', 'toolId'], response: 'json' },
  'sandboxes.stop': { id: 'sandboxes.stop', method: 'POST', path: '/sandboxes/{id}/stop', pathParams: ['id'], response: 'json' },
  'sandboxes.streamOutput': { id: 'sandboxes.streamOutput', method: 'GET', path: '/sandboxes/{id}/executions/{executionId}/output', pathParams: ['id', 'executionId'], response: 'stream' },
  'sandboxes.update': { id: 'sandboxes.update', method: 'PATCH', path: '/sandboxes/{id}', pathParams: ['id'], response: 'json' },
  'sandboxes.uploadFile': { id: 'sandboxes.uploadFile', method: 'PUT', path: '/sandboxes/{id}/files/raw', pathParams: ['id'], response: 'json' },
  'sandboxes.usage': { id: 'sandboxes.usage', method: 'GET', path: '/sandboxes/{id}/usage', pathParams: ['id'], response: 'json' },
  'sandboxes.writeFile': { id: 'sandboxes.writeFile', method: 'PUT', path: '/sandboxes/{id}/files', pathParams: ['id'], response: 'json' },
  'schedules.create': { id: 'schedules.create', method: 'POST', path: '/schedules', pathParams: [], response: 'json' },
  'schedules.delete': { id: 'schedules.delete', method: 'DELETE', path: '/schedules/{id}', pathParams: ['id'], response: 'empty' },
  'schedules.get': { id: 'schedules.get', method: 'GET', path: '/schedules/{id}', pathParams: ['id'], response: 'json' },
  'schedules.list': { id: 'schedules.list', method: 'GET', path: '/schedules', pathParams: [], response: 'json' },
  'schedules.listRuns': { id: 'schedules.listRuns', method: 'GET', path: '/schedules/{id}/runs', pathParams: ['id'], response: 'json' },
  'schedules.rotateTriggerToken': { id: 'schedules.rotateTriggerToken', method: 'POST', path: '/schedules/{id}/trigger-token', pathParams: ['id'], response: 'json' },
  'schedules.run': { id: 'schedules.run', method: 'POST', path: '/schedules/{id}/run', pathParams: ['id'], response: 'json' },
  'schedules.update': { id: 'schedules.update', method: 'PATCH', path: '/schedules/{id}', pathParams: ['id'], response: 'json' },
  'services.create': { id: 'services.create', method: 'POST', path: '/sandboxes/{id}/services', pathParams: ['id'], response: 'json' },
  'services.delete': { id: 'services.delete', method: 'DELETE', path: '/sandboxes/{id}/services/{name}', pathParams: ['id', 'name'], response: 'empty' },
  'services.list': { id: 'services.list', method: 'GET', path: '/sandboxes/{id}/services', pathParams: ['id'], response: 'json' },
  'services.logs': { id: 'services.logs', method: 'GET', path: '/sandboxes/{id}/services/{name}/logs', pathParams: ['id', 'name'], response: 'json' },
  'services.restart': { id: 'services.restart', method: 'POST', path: '/sandboxes/{id}/services/{name}/restart', pathParams: ['id', 'name'], response: 'json' },
  'services.start': { id: 'services.start', method: 'POST', path: '/sandboxes/{id}/services/{name}/start', pathParams: ['id', 'name'], response: 'json' },
  'services.stop': { id: 'services.stop', method: 'POST', path: '/sandboxes/{id}/services/{name}/stop', pathParams: ['id', 'name'], response: 'json' },
  'services.update': { id: 'services.update', method: 'PATCH', path: '/sandboxes/{id}/services/{name}', pathParams: ['id', 'name'], response: 'json' },
  'snapshots.create': { id: 'snapshots.create', method: 'POST', path: '/snapshots', pathParams: [], response: 'json' },
  'snapshots.delete': { id: 'snapshots.delete', method: 'DELETE', path: '/snapshots/{id}', pathParams: ['id'], response: 'empty' },
  'snapshots.fanout': { id: 'snapshots.fanout', method: 'POST', path: '/snapshots/{id}/fanout', pathParams: ['id'], response: 'json' },
  'snapshots.list': { id: 'snapshots.list', method: 'GET', path: '/snapshots', pathParams: [], response: 'json' },
  'templates.list': { id: 'templates.list', method: 'GET', path: '/templates', pathParams: [], response: 'json' },
  'terminals.create': { id: 'terminals.create', method: 'POST', path: '/sandboxes/{id}/terminal-sessions', pathParams: ['id'], response: 'json' },
  'terminals.delete': { id: 'terminals.delete', method: 'DELETE', path: '/terminal-sessions/{id}', pathParams: ['id'], response: 'empty' },
  'terminals.get': { id: 'terminals.get', method: 'GET', path: '/terminal-sessions/{id}', pathParams: ['id'], response: 'json' },
  'terminals.issueTicket': { id: 'terminals.issueTicket', method: 'POST', path: '/terminal-sessions/{id}/tickets', pathParams: ['id'], response: 'json' },
  'terminals.list': { id: 'terminals.list', method: 'GET', path: '/sandboxes/{id}/terminal-sessions', pathParams: ['id'], response: 'json' },
  'usage.summary': { id: 'usage.summary', method: 'GET', path: '/usage/summary', pathParams: [], response: 'json' },
  'workspace.get': { id: 'workspace.get', method: 'GET', path: '/workspace', pathParams: [], response: 'json' },
  'workspace.resize': { id: 'workspace.resize', method: 'PUT', path: '/workspace/size', pathParams: [], response: 'json' },
} as const satisfies Record<string, OperationDef>;

export type OperationId = keyof typeof OPERATIONS;

export class AgentsResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** POST /v1/agent-runs/{id}/cancel — Cancel an unfinished run: its command is stopped and the machine is paused (deleted with destroyOnFinish) */
  cancelRun(id: string, options?: RequestOptions): Promise<S.AgentsCancelRunResponse> {
    return this.#transport.request<S.AgentsCancelRunResponse>(OPERATIONS['agents.cancelRun'], { pathParams: { id } }, options);
  }

  /** POST /v1/agent-run-groups/{id}/cancel — Cancel every unfinished run of a group (finished runs are left as they are) */
  cancelRunGroup(id: string, options?: RequestOptions): Promise<S.AgentsCancelRunGroupResponse> {
    return this.#transport.request<S.AgentsCancelRunGroupResponse>(OPERATIONS['agents.cancelRunGroup'], { pathParams: { id } }, options);
  }

  /** POST /v1/agent-run-groups — Compare agents: run the same repository and task with 2..4 agents (one run and one machine each). The machine limit, credit balance and spend budget are checked for the whole group first; there is no queueing */
  createRunGroup(body: S.AgentsCreateRunGroupBody, options?: RequestOptions): Promise<S.AgentsCreateRunGroupResponse> {
    return this.#transport.request<S.AgentsCreateRunGroupResponse>(OPERATIONS['agents.createRunGroup'], { body }, options);
  }

  /** GET /v1/agent-runs/{id} — Get an agent run: status, result (exit code, changed files, diff summary) and failure reason */
  getRun(id: string, options?: RequestOptions): Promise<S.AgentsGetRunResponse> {
    return this.#transport.request<S.AgentsGetRunResponse>(OPERATIONS['agents.getRun'], { pathParams: { id } }, options);
  }

  /** GET /v1/agent-run-groups/{id} — Get a comparison group: per run status, duration, cost, exit code, changed files and diff summary side by side */
  getRunGroup(id: string, options?: RequestOptions): Promise<S.AgentsGetRunGroupResponse> {
    return this.#transport.request<S.AgentsGetRunGroupResponse>(OPERATIONS['agents.getRunGroup'], { pathParams: { id } }, options);
  }

  /** GET /v1/agent-run-groups — List comparison groups (newest first, paginated) */
  listRunGroups(query?: S.AgentsListRunGroupsQuery, options?: RequestOptions): Promise<S.AgentsListRunGroupsResponse> {
    return this.#transport.request<S.AgentsListRunGroupsResponse>(OPERATIONS['agents.listRunGroups'], { query }, options);
  }

  /** GET /v1/agent-runs — List agent runs (newest first, paginated, filter by status / agent) */
  listRuns(query?: S.AgentsListRunsQuery, options?: RequestOptions): Promise<S.AgentsListRunsResponse> {
    return this.#transport.request<S.AgentsListRunsResponse>(OPERATIONS['agents.listRuns'], { query }, options);
  }

  /** POST /v1/agent-runs — Start an agent run: a fresh machine with the chosen AI CLI clones a public repository and runs the task headless. Returns the run (queued) at once */
  startRun(body: S.AgentsStartRunBody, options?: RequestOptions): Promise<S.AgentsStartRunResponse> {
    return this.#transport.request<S.AgentsStartRunResponse>(OPERATIONS['agents.startRun'], { body }, options);
  }

  /**
   * GET /v1/agent-runs/{id}/output — Stream the command output of a run (Server-Sent Events: stdout, stderr, exit); known secret values are masked as ***. A finished run answers its stored tail
   *
   * Resolves once the response headers have arrived; read `response.body` (a ReadableStream, async-iterable in
   * Node.js) as chunks arrive. `timeoutMs` bounds connect + headers only; `idleTimeoutMs` (default: the client
   * `streamIdleTimeoutMs`) bounds the wait for each chunk, and `signal` can end the stream at any time. Nothing is
   * retried once the headers have arrived: a failure while reading errors the body with HadronboxConnectionError.
   */
  streamRunOutput(id: string, options?: RequestOptions): Promise<Response> {
    return this.#transport.request<Response>(OPERATIONS['agents.streamRunOutput'], { pathParams: { id } }, options);
  }
}

export class CreditsResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** POST /v1/credits/budgets — Create a monthly spend budget for the organization (no sandboxId) or one machine. Defaults: warn at 80 %, pause at 100 %. Works whether or not the balance is enforced */
  createBudget(body: S.CreditsCreateBudgetBody, options?: RequestOptions): Promise<S.CreditsCreateBudgetResponse> {
    return this.#transport.request<S.CreditsCreateBudgetResponse>(OPERATIONS['credits.createBudget'], { body }, options);
  }

  /** DELETE /v1/credits/budgets/{id} — Remove a budget. Machines it paused stay paused (resume them yourself) */
  deleteBudget(id: string, options?: RequestOptions): Promise<void> {
    return this.#transport.request<void>(OPERATIONS['credits.deleteBudget'], { pathParams: { id } }, options);
  }

  /** GET /v1/credits — Credit balance (kuruş), state (ok | low ≤ 20 % of the cycle base | exhausted ≤ 0), burn rate, estimated remaining minutes, lots expiring within 14 days and whether the balance is enforced */
  get(options?: RequestOptions): Promise<S.CreditsGetResponse> {
    return this.#transport.request<S.CreditsGetResponse>(OPERATIONS['credits.get'], {}, options);
  }

  /** GET /v1/credits/ledger — Credit ledger, newest first, keyset pages. Hourly usage rows are folded into one row per Istanbul day; filter by type and date range */
  ledger(query?: S.CreditsLedgerQuery, options?: RequestOptions): Promise<S.CreditsLedgerResponse> {
    return this.#transport.request<S.CreditsLedgerResponse>(OPERATIONS['credits.ledger'], { query }, options);
  }

  /** GET /v1/credits/budgets — Spend budgets of the organization with this month's (Europe/Istanbul) spend, percentage and live state; approximate (metering lags a few minutes) */
  listBudgets(options?: RequestOptions): Promise<S.CreditsListBudgetsResponse> {
    return this.#transport.request<S.CreditsListBudgetsResponse>(OPERATIONS['credits.listBudgets'], {}, options);
  }

  /** GET /v1/credits/packages — Active credit packages in display order (price, credit, validity, purchasable); paid packages are monthly */
  packages(options?: RequestOptions): Promise<S.CreditsPackagesResponse> {
    return this.#transport.request<S.CreditsPackagesResponse>(OPERATIONS['credits.packages'], {}, options);
  }

  /** PATCH /v1/credits/budgets/{id} — Change the limit, warning threshold or action of a budget. Machines it paused stay paused (resume them yourself) */
  updateBudget(id: string, body: S.CreditsUpdateBudgetBody, options?: RequestOptions): Promise<S.CreditsUpdateBudgetResponse> {
    return this.#transport.request<S.CreditsUpdateBudgetResponse>(OPERATIONS['credits.updateBudget'], { pathParams: { id }, body }, options);
  }

  /** GET /v1/credits/usage — Spend breakdown from the usage accruals (compute and storage): per Istanbul day or per machine / volume / snapshot, in kuruş, minutes and GiB-hours */
  usage(query?: S.CreditsUsageQuery, options?: RequestOptions): Promise<S.CreditsUsageResponse> {
    return this.#transport.request<S.CreditsUsageResponse>(OPERATIONS['credits.usage'], { query }, options);
  }
}

export class DesktopResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** POST /v1/sandboxes/{id}/desktop/actions — Perform one mouse / keyboard action on a desktop machine (click, type, key, scroll, drag, ...) */
  action(id: string, body: S.DesktopActionBody, options?: RequestOptions): Promise<S.DesktopActionResponse> {
    return this.#transport.request<S.DesktopActionResponse>(OPERATIONS['desktop.action'], { pathParams: { id }, body }, options);
  }

  /** GET /v1/sandboxes/{id}/desktop/screenshot — Screenshot of a desktop machine as PNG (optional downscale; the machine must be running) */
  screenshot(id: string, query?: S.DesktopScreenshotQuery, options?: RequestOptions): Promise<Uint8Array> {
    return this.#transport.request<Uint8Array>(OPERATIONS['desktop.screenshot'], { pathParams: { id }, query }, options);
  }
}

export class MeResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** GET /v1/me — Current user, organization, memberships, plan and auth type. With an API key and User-Agent hadronbox-cli/… it also records the first CLI login once (onboarding) */
  get(options?: RequestOptions): Promise<S.MeGetResponse> {
    return this.#transport.request<S.MeGetResponse>(OPERATIONS['me.get'], {}, options);
  }
}

export class PortsResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** POST /v1/sandboxes/{id}/ports/{portId}/tokens — Create a preview token for a private port (header X-Hadronbox-Preview-Token) */
  createToken(id: string, portId: string, body: S.PortsCreateTokenBody, options?: RequestOptions): Promise<S.PortsCreateTokenResponse> {
    return this.#transport.request<S.PortsCreateTokenResponse>(OPERATIONS['ports.createToken'], { pathParams: { id, portId }, body }, options);
  }

  /** POST /v1/sandboxes/{id}/ports — Expose a machine port at a private preview URL (https://<port>-<random>.hbox.tr) */
  expose(id: string, body: S.PortsExposeBody, options?: RequestOptions): Promise<S.PortsExposeResponse> {
    return this.#transport.request<S.PortsExposeResponse>(OPERATIONS['ports.expose'], { pathParams: { id }, body }, options);
  }

  /** GET /v1/sandboxes/{id}/ports/{portId} — Get one preview port of a machine */
  get(id: string, portId: string, options?: RequestOptions): Promise<S.PortsGetResponse> {
    return this.#transport.request<S.PortsGetResponse>(OPERATIONS['ports.get'], { pathParams: { id, portId } }, options);
  }

  /** GET /v1/sandboxes/{id}/ports — List the preview ports of a machine */
  list(id: string, options?: RequestOptions): Promise<S.PortsListResponse> {
    return this.#transport.request<S.PortsListResponse>(OPERATIONS['ports.list'], { pathParams: { id } }, options);
  }

  /** DELETE /v1/sandboxes/{id}/ports/{portId} — Remove a preview port; its URL stops working at once and is never reused */
  remove(id: string, portId: string, options?: RequestOptions): Promise<void> {
    return this.#transport.request<void>(OPERATIONS['ports.remove'], { pathParams: { id, portId } }, options);
  }

  /** DELETE /v1/sandboxes/{id}/ports/{portId}/tokens/{jti} — Revoke a preview token (effective at the edge within 35 s; 204 for any well-formed jti) */
  revokeToken(id: string, portId: string, jti: string, options?: RequestOptions): Promise<void> {
    return this.#transport.request<void>(OPERATIONS['ports.revokeToken'], { pathParams: { id, portId, jti } }, options);
  }
}

export class SandboxesResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** POST /v1/sandboxes/{id}/tools — Add catalogue tools to a running machine (installed in the background; idempotent) */
  addTools(id: string, body: S.SandboxesAddToolsBody, options?: RequestOptions): Promise<S.SandboxesAddToolsResponse> {
    return this.#transport.request<S.SandboxesAddToolsResponse>(OPERATIONS['sandboxes.addTools'], { pathParams: { id }, body }, options);
  }

  /** POST /v1/sandboxes/bulk/pause — Pause up to 50 machines (per-id results; already paused = ok) */
  bulkPause(body: S.SandboxesBulkPauseBody, options?: RequestOptions): Promise<S.SandboxesBulkPauseResponse> {
    return this.#transport.request<S.SandboxesBulkPauseResponse>(OPERATIONS['sandboxes.bulkPause'], { body }, options);
  }

  /** POST /v1/sandboxes/bulk/resume — Resume up to 50 machines (per-id results; already running = ok) */
  bulkResume(body: S.SandboxesBulkResumeBody, options?: RequestOptions): Promise<S.SandboxesBulkResumeResponse> {
    return this.#transport.request<S.SandboxesBulkResumeResponse>(OPERATIONS['sandboxes.bulkResume'], { body }, options);
  }

  /** POST /v1/sandboxes/{id}/executions/{executionId}/cancel — Stop a running execution (kills its process group in the machine; idempotent) */
  cancelExecution(id: string, executionId: string, options?: RequestOptions): Promise<S.SandboxesCancelExecutionResponse> {
    return this.#transport.request<S.SandboxesCancelExecutionResponse>(OPERATIONS['sandboxes.cancelExecution'], { pathParams: { id, executionId } }, options);
  }

  /** POST /v1/sandboxes — Create machine (idempotent via optional sandboxId) */
  create(body: S.SandboxesCreateBody, options?: RequestOptions): Promise<S.SandboxesCreateResponse> {
    return this.#transport.request<S.SandboxesCreateResponse>(OPERATIONS['sandboxes.create'], { body }, options);
  }

  /** POST /v1/sandboxes/{id}/schedules — Create a scheduled job: a cron expression (Europe/Istanbul, at least 15 minutes apart) and a command run with `sh` on the machine. At most 5 jobs per organization; closed during the first 7 days of an organization */
  createSchedule(id: string, body: S.SandboxesCreateScheduleBody, options?: RequestOptions): Promise<S.SandboxesCreateScheduleResponse> {
    return this.#transport.request<S.SandboxesCreateScheduleResponse>(OPERATIONS['sandboxes.createSchedule'], { pathParams: { id }, body }, options);
  }

  /** POST /v1/sandboxes/{id}/destroy — Delete machine (soft delete; env vars and secret links are hard-deleted) */
  destroy(id: string, options?: RequestOptions): Promise<S.SandboxesDestroyResponse> {
    return this.#transport.request<S.SandboxesDestroyResponse>(OPERATIONS['sandboxes.destroy'], { pathParams: { id } }, options);
  }

  /** GET /v1/sandboxes/{id}/files/raw — Download a file of the machine as raw bytes, streamed (≤ 100 MiB; 8 MiB on hosts not yet upgraded; path relative to /workspace; the machine must be running) */
  downloadFile(id: string, query: S.SandboxesDownloadFileQuery, options?: RequestOptions): Promise<Uint8Array> {
    return this.#transport.request<Uint8Array>(OPERATIONS['sandboxes.downloadFile'], { pathParams: { id }, query }, options);
  }

  /** POST /v1/sandboxes/{id}/exec — Run a command in the machine (returns executionId + pid; stream the output separately) */
  exec(id: string, body: S.SandboxesExecBody, options?: RequestOptions): Promise<S.SandboxesExecResponse> {
    return this.#transport.request<S.SandboxesExecResponse>(OPERATIONS['sandboxes.exec'], { pathParams: { id }, body }, options);
  }

  /** GET /v1/sandboxes/{id} — Get machine by ID (adds envKeys: names only, never values) */
  get(id: string, options?: RequestOptions): Promise<S.SandboxesGetResponse> {
    return this.#transport.request<S.SandboxesGetResponse>(OPERATIONS['sandboxes.get'], { pathParams: { id } }, options);
  }

  /** GET /v1/sandboxes — List machines (paginated, search/sort) with the machine quota */
  list(query?: S.SandboxesListQuery, options?: RequestOptions): Promise<S.SandboxesListResponse> {
    return this.#transport.request<S.SandboxesListResponse>(OPERATIONS['sandboxes.list'], { query }, options);
  }

  /** GET /v1/sandboxes/{id}/schedules — Scheduled jobs of a machine */
  listSchedules(id: string, options?: RequestOptions): Promise<S.SandboxesListSchedulesResponse> {
    return this.#transport.request<S.SandboxesListSchedulesResponse>(OPERATIONS['sandboxes.listSchedules'], { pathParams: { id } }, options);
  }

  /** GET /v1/sandboxes/{id}/tools — Tools of a machine with their install state */
  listTools(id: string, options?: RequestOptions): Promise<S.SandboxesListToolsResponse> {
    return this.#transport.request<S.SandboxesListToolsResponse>(OPERATIONS['sandboxes.listTools'], { pathParams: { id } }, options);
  }

  /** POST /v1/sandboxes/{id}/pause — Pause running machine */
  pause(id: string, options?: RequestOptions): Promise<S.SandboxesPauseResponse> {
    return this.#transport.request<S.SandboxesPauseResponse>(OPERATIONS['sandboxes.pause'], { pathParams: { id } }, options);
  }

  /** GET /v1/sandboxes/{id}/files — Read a file of the machine (path relative to the workspace; no escape from it) */
  readFile(id: string, query: S.SandboxesReadFileQuery, options?: RequestOptions): Promise<S.SandboxesReadFileResponse> {
    return this.#transport.request<S.SandboxesReadFileResponse>(OPERATIONS['sandboxes.readFile'], { pathParams: { id }, query }, options);
  }

  /** POST /v1/sandboxes/{id}/resume — Resume paused machine */
  resume(id: string, options?: RequestOptions): Promise<S.SandboxesResumeResponse> {
    return this.#transport.request<S.SandboxesResumeResponse>(OPERATIONS['sandboxes.resume'], { pathParams: { id } }, options);
  }

  /** POST /v1/sandboxes/{id}/tools/{toolId}/retry — Re-queue a failed tool install */
  retryTool(id: string, toolId: string, options?: RequestOptions): Promise<S.SandboxesRetryToolResponse> {
    return this.#transport.request<S.SandboxesRetryToolResponse>(OPERATIONS['sandboxes.retryTool'], { pathParams: { id, toolId } }, options);
  }

  /** POST /v1/sandboxes/{id}/stop — Stop running/paused machine */
  stop(id: string, options?: RequestOptions): Promise<S.SandboxesStopResponse> {
    return this.#transport.request<S.SandboxesStopResponse>(OPERATIONS['sandboxes.stop'], { pathParams: { id } }, options);
  }

  /**
   * GET /v1/sandboxes/{id}/executions/{executionId}/output — Stream the output of an execution (Server-Sent Events: stdout, stderr, exit)
   *
   * Resolves once the response headers have arrived; read `response.body` (a ReadableStream, async-iterable in
   * Node.js) as chunks arrive. `timeoutMs` bounds connect + headers only; `idleTimeoutMs` (default: the client
   * `streamIdleTimeoutMs`) bounds the wait for each chunk, and `signal` can end the stream at any time. Nothing is
   * retried once the headers have arrived: a failure while reading errors the body with HadronboxConnectionError.
   */
  streamOutput(id: string, executionId: string, options?: RequestOptions): Promise<Response> {
    return this.#transport.request<Response>(OPERATIONS['sandboxes.streamOutput'], { pathParams: { id, executionId } }, options);
  }

  /** PATCH /v1/sandboxes/{id} — Machine auto-pause settings: idleTimeoutMinutes (5..plan idleTimeoutMinutes) and autoPause */
  update(id: string, body: S.SandboxesUpdateBody, options?: RequestOptions): Promise<S.SandboxesUpdateResponse> {
    return this.#transport.request<S.SandboxesUpdateResponse>(OPERATIONS['sandboxes.update'], { pathParams: { id }, body }, options);
  }

  /** PUT /v1/sandboxes/{id}/files/raw — Upload a file to the machine as raw bytes, streamed (≤ 100 MiB with Content-Length; 8 MiB for chunked bodies and hosts not yet upgraded; replaces the file atomically, creates parent directories; the machine must be running) */
  uploadFile(id: string, body: S.SandboxesUploadFileBody, query: S.SandboxesUploadFileQuery, options?: RequestOptions): Promise<S.SandboxesUploadFileResponse> {
    return this.#transport.request<S.SandboxesUploadFileResponse>(OPERATIONS['sandboxes.uploadFile'], { pathParams: { id }, query, body }, options);
  }

  /** GET /v1/sandboxes/{id}/usage — A machine's compute spend this month (Istanbul), its hourly rate, the approximate cost of the current run and its own budget */
  usage(id: string, options?: RequestOptions): Promise<S.SandboxesUsageResponse> {
    return this.#transport.request<S.SandboxesUsageResponse>(OPERATIONS['sandboxes.usage'], { pathParams: { id } }, options);
  }

  /** PUT /v1/sandboxes/{id}/files — Write a file of the machine (path relative to the workspace; no escape from it) */
  writeFile(id: string, body: S.SandboxesWriteFileBody, query: S.SandboxesWriteFileQuery, options?: RequestOptions): Promise<S.SandboxesWriteFileResponse> {
    return this.#transport.request<S.SandboxesWriteFileResponse>(OPERATIONS['sandboxes.writeFile'], { pathParams: { id }, query, body }, options);
  }
}

export class SchedulesResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** POST /v1/schedules — Create an agent job: every firing starts a new agent run in a new machine that is deleted when the run ends. Cron at least 1 hour apart (Europe/Istanbul). Shares the 5-jobs-per-organization limit with command jobs; closed during the first 7 days of an organization */
  create(body: S.SchedulesCreateBody, options?: RequestOptions): Promise<S.SchedulesCreateResponse> {
    return this.#transport.request<S.SchedulesCreateResponse>(OPERATIONS['schedules.create'], { body }, options);
  }

  /** DELETE /v1/schedules/{id} — Delete a scheduled job (its history is no longer listed) */
  delete(id: string, options?: RequestOptions): Promise<void> {
    return this.#transport.request<void>(OPERATIONS['schedules.delete'], { pathParams: { id } }, options);
  }

  /** GET /v1/schedules/{id} — One scheduled job */
  get(id: string, options?: RequestOptions): Promise<S.SchedulesGetResponse> {
    return this.#transport.request<S.SchedulesGetResponse>(OPERATIONS['schedules.get'], { pathParams: { id } }, options);
  }

  /** GET /v1/schedules — Every scheduled job of the organization, command jobs and agent jobs; kind narrows it. Agent jobs have no machine, so they appear here and not under /sandboxes/{id}/schedules */
  list(query?: S.SchedulesListQuery, options?: RequestOptions): Promise<S.SchedulesListResponse> {
    return this.#transport.request<S.SchedulesListResponse>(OPERATIONS['schedules.list'], { query }, options);
  }

  /** GET /v1/schedules/{id}/runs — Run history of a job: the last 50 runs, newest first (status, exit code, duration, output tail) */
  listRuns(id: string, options?: RequestOptions): Promise<S.SchedulesListRunsResponse> {
    return this.#transport.request<S.SchedulesListRunsResponse>(OPERATIONS['schedules.listRuns'], { pathParams: { id } }, options);
  }

  /** POST /v1/schedules/{id}/trigger-token — Create or rotate the incoming-trigger token. The raw token is in this answer only; the previous token stops working at once */
  rotateTriggerToken(id: string, options?: RequestOptions): Promise<S.SchedulesRotateTriggerTokenResponse> {
    return this.#transport.request<S.SchedulesRotateTriggerTokenResponse>(OPERATIONS['schedules.rotateTriggerToken'], { pathParams: { id } }, options);
  }

  /** POST /v1/schedules/{id}/run — Run the job now (also when disabled). Returns the run at once; poll GET /schedules/{id}/runs. status skipped = a previous run is still going */
  run(id: string, options?: RequestOptions): Promise<S.SchedulesRunResponse> {
    return this.#transport.request<S.SchedulesRunResponse>(OPERATIONS['schedules.run'], { pathParams: { id } }, options);
  }

  /** PATCH /v1/schedules/{id} — Change name, cron, timeout or enabled, and the command (command jobs) or repoUrl, branch, task, agent, size, secrets (agent jobs). enabled: true clears the failure counter and the disable reason */
  update(id: string, body: S.SchedulesUpdateBody, options?: RequestOptions): Promise<S.SchedulesUpdateResponse> {
    return this.#transport.request<S.SchedulesUpdateResponse>(OPERATIONS['schedules.update'], { pathParams: { id }, body }, options);
  }
}

export class ServicesResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** POST /v1/sandboxes/{id}/services — Add a background service to a machine */
  create(id: string, body: S.ServicesCreateBody, options?: RequestOptions): Promise<S.ServicesCreateResponse> {
    return this.#transport.request<S.ServicesCreateResponse>(OPERATIONS['services.create'], { pathParams: { id }, body }, options);
  }

  /** DELETE /v1/sandboxes/{id}/services/{name} — Stop and remove a background service */
  delete(id: string, name: string, options?: RequestOptions): Promise<void> {
    return this.#transport.request<void>(OPERATIONS['services.delete'], { pathParams: { id, name } }, options);
  }

  /** GET /v1/sandboxes/{id}/services — Background services of a machine with their state */
  list(id: string, options?: RequestOptions): Promise<S.ServicesListResponse> {
    return this.#transport.request<S.ServicesListResponse>(OPERATIONS['services.list'], { pathParams: { id } }, options);
  }

  /** GET /v1/sandboxes/{id}/services/{name}/logs — Last output of a service (kept in the machine memory only, last 256 KiB) */
  logs(id: string, name: string, query?: S.ServicesLogsQuery, options?: RequestOptions): Promise<S.ServicesLogsResponse> {
    return this.#transport.request<S.ServicesLogsResponse>(OPERATIONS['services.logs'], { pathParams: { id, name }, query }, options);
  }

  /** POST /v1/sandboxes/{id}/services/{name}/restart — Restart a running service now (the machine must be running) */
  restart(id: string, name: string, options?: RequestOptions): Promise<S.ServicesRestartResponse> {
    return this.#transport.request<S.ServicesRestartResponse>(OPERATIONS['services.restart'], { pathParams: { id, name } }, options);
  }

  /** POST /v1/sandboxes/{id}/services/{name}/start — Start a stopped service (enabled = true; idempotent) */
  start(id: string, name: string, options?: RequestOptions): Promise<S.ServicesStartResponse> {
    return this.#transport.request<S.ServicesStartResponse>(OPERATIONS['services.start'], { pathParams: { id, name } }, options);
  }

  /** POST /v1/sandboxes/{id}/services/{name}/stop — Stop a service and keep its definition (enabled = false; idempotent) */
  stop(id: string, name: string, options?: RequestOptions): Promise<S.ServicesStopResponse> {
    return this.#transport.request<S.ServicesStopResponse>(OPERATIONS['services.stop'], { pathParams: { id, name } }, options);
  }

  /** PATCH /v1/sandboxes/{id}/services/{name} — Change the command, working directory or restart policy of a service */
  update(id: string, name: string, body: S.ServicesUpdateBody, options?: RequestOptions): Promise<S.ServicesUpdateResponse> {
    return this.#transport.request<S.ServicesUpdateResponse>(OPERATIONS['services.update'], { pathParams: { id, name }, body }, options);
  }
}

export class SnapshotsResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** POST /v1/snapshots — Take a snapshot of a running or paused machine (asynchronous) */
  create(body: S.SnapshotsCreateBody, options?: RequestOptions): Promise<S.SnapshotsCreateResponse> {
    return this.#transport.request<S.SnapshotsCreateResponse>(OPERATIONS['snapshots.create'], { body }, options);
  }

  /** DELETE /v1/snapshots/{id} — Delete a snapshot (owner, admin or its creator) */
  delete(id: string, options?: RequestOptions): Promise<void> {
    return this.#transport.request<void>(OPERATIONS['snapshots.delete'], { pathParams: { id } }, options);
  }

  /** POST /v1/snapshots/{id}/fanout — Open 1..10 machines from one snapshot at once. The machine limit, credit balance and spend budget are checked first (allOrNothing, default true: nothing is opened when they do not cover every machine) */
  fanout(id: string, body: S.SnapshotsFanoutBody, options?: RequestOptions): Promise<S.SnapshotsFanoutResponse> {
    return this.#transport.request<S.SnapshotsFanoutResponse>(OPERATIONS['snapshots.fanout'], { pathParams: { id }, body }, options);
  }

  /** GET /v1/snapshots — List user snapshots (paginated, search/status/sort) */
  list(query?: S.SnapshotsListQuery, options?: RequestOptions): Promise<S.SnapshotsListResponse> {
    return this.#transport.request<S.SnapshotsListResponse>(OPERATIONS['snapshots.list'], { query }, options);
  }
}

export class TemplatesResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** GET /v1/templates — Machine template catalogue; locked = premium && !plan.premiumTemplates */
  list(options?: RequestOptions): Promise<S.TemplatesListResponse> {
    return this.#transport.request<S.TemplatesListResponse>(OPERATIONS['templates.list'], {}, options);
  }
}

export class TerminalsResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** POST /v1/sandboxes/{id}/terminal-sessions — Open a terminal on a machine: returns a single-use 60 s ticket for wss://edge.hadronbox.tr/v1/term */
  create(id: string, body: S.TerminalsCreateBody, options?: RequestOptions): Promise<S.TerminalsCreateResponse> {
    return this.#transport.request<S.TerminalsCreateResponse>(OPERATIONS['terminals.create'], { pathParams: { id }, body }, options);
  }

  /** DELETE /v1/terminal-sessions/{id} — End a terminal session (its opener, or an owner/admin); the connection closes within 35 s */
  delete(id: string, options?: RequestOptions): Promise<void> {
    return this.#transport.request<void>(OPERATIONS['terminals.delete'], { pathParams: { id } }, options);
  }

  /** GET /v1/terminal-sessions/{id} — One terminal session (audit fields; never input or output) */
  get(id: string, options?: RequestOptions): Promise<S.TerminalsGetResponse> {
    return this.#transport.request<S.TerminalsGetResponse>(OPERATIONS['terminals.get'], { pathParams: { id } }, options);
  }

  /** POST /v1/terminal-sessions/{id}/tickets — New single-use ticket to reconnect to your own session (`resume: true` → send RESUME first) */
  issueTicket(id: string, body: S.TerminalsIssueTicketBody, options?: RequestOptions): Promise<S.TerminalsIssueTicketResponse> {
    return this.#transport.request<S.TerminalsIssueTicketResponse>(OPERATIONS['terminals.issueTicket'], { pathParams: { id }, body }, options);
  }

  /** GET /v1/sandboxes/{id}/terminal-sessions — Terminal sessions of a machine, newest first (members see their own, owner/admin all) */
  list(id: string, query?: S.TerminalsListQuery, options?: RequestOptions): Promise<S.TerminalsListResponse> {
    return this.#transport.request<S.TerminalsListResponse>(OPERATIONS['terminals.list'], { pathParams: { id }, query }, options);
  }
}

export class UsageResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** GET /v1/usage/summary — Usage summary: machine/vCPU hours, daily series (Europe/Istanbul days), per machine, and every plan limit with used / limit / percent / state (ok | warning ≥80% | exceeded ≥100%) */
  summary(query?: S.UsageSummaryQuery, options?: RequestOptions): Promise<S.UsageSummaryResponse> {
    return this.#transport.request<S.UsageSummaryResponse>(OPERATIONS['usage.summary'], { query }, options);
  }
}

export class WorkspaceResource {
  readonly #transport: Transport;

  constructor(transport: Transport) {
    this.#transport = transport;
  }

  /** GET /v1/workspace — Your persistent disk: size, choices and price above 20 GB */
  get(options?: RequestOptions): Promise<S.WorkspaceGetResponse> {
    return this.#transport.request<S.WorkspaceGetResponse>(OPERATIONS['workspace.get'], {}, options);
  }

  /** PUT /v1/workspace/size — Choose a larger persistent disk (20 / 50 / 100 GB, grow only, data kept) */
  resize(body: S.WorkspaceResizeBody, options?: RequestOptions): Promise<S.WorkspaceResizeResponse> {
    return this.#transport.request<S.WorkspaceResizeResponse>(OPERATIONS['workspace.resize'], { body }, options);
  }
}

/** One property per resource; HadronboxClient extends this. */
export class GeneratedResources {
  readonly agents: AgentsResource;
  readonly credits: CreditsResource;
  readonly desktop: DesktopResource;
  readonly me: MeResource;
  readonly ports: PortsResource;
  readonly sandboxes: SandboxesResource;
  readonly schedules: SchedulesResource;
  readonly services: ServicesResource;
  readonly snapshots: SnapshotsResource;
  readonly templates: TemplatesResource;
  readonly terminals: TerminalsResource;
  readonly usage: UsageResource;
  readonly workspace: WorkspaceResource;

  constructor(transport: Transport) {
    this.agents = new AgentsResource(transport);
    this.credits = new CreditsResource(transport);
    this.desktop = new DesktopResource(transport);
    this.me = new MeResource(transport);
    this.ports = new PortsResource(transport);
    this.sandboxes = new SandboxesResource(transport);
    this.schedules = new SchedulesResource(transport);
    this.services = new ServicesResource(transport);
    this.snapshots = new SnapshotsResource(transport);
    this.templates = new TemplatesResource(transport);
    this.terminals = new TerminalsResource(transport);
    this.usage = new UsageResource(transport);
    this.workspace = new WorkspaceResource(transport);
  }
}
