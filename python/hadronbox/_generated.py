# Code generated from openapi/public-v1.json. DO NOT EDIT.
"""Generated layer of the hadronbox SDK: route table, error codes, models and resource classes (public API v1)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Optional, Union

from ._model import from_list, from_obj, to_json
from ._async_transport import AsyncStreamResponse, AsyncTransport
from ._transport import Operation, StreamResponse, Transport

API_PREFIX = "/v1"

#: Published error codes (never renamed or reused; new ones may appear - handle unknown codes by HTTP status).
ERROR_CODES: tuple[str, ...] = (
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
)

OPERATIONS: dict[str, Operation] = {
    "agents.cancelRun": Operation("agents.cancelRun", "POST", "/agent-runs/{id}/cancel", ("id",), "json"),
    "agents.cancelRunGroup": Operation("agents.cancelRunGroup", "POST", "/agent-run-groups/{id}/cancel", ("id",), "json"),
    "agents.createRunGroup": Operation("agents.createRunGroup", "POST", "/agent-run-groups", (), "json"),
    "agents.getRun": Operation("agents.getRun", "GET", "/agent-runs/{id}", ("id",), "json"),
    "agents.getRunGroup": Operation("agents.getRunGroup", "GET", "/agent-run-groups/{id}", ("id",), "json"),
    "agents.listRunGroups": Operation("agents.listRunGroups", "GET", "/agent-run-groups", (), "json"),
    "agents.listRuns": Operation("agents.listRuns", "GET", "/agent-runs", (), "json"),
    "agents.startRun": Operation("agents.startRun", "POST", "/agent-runs", (), "json"),
    "agents.streamRunOutput": Operation("agents.streamRunOutput", "GET", "/agent-runs/{id}/output", ("id",), "stream"),
    "credits.createBudget": Operation("credits.createBudget", "POST", "/credits/budgets", (), "json"),
    "credits.deleteBudget": Operation("credits.deleteBudget", "DELETE", "/credits/budgets/{id}", ("id",), "empty"),
    "credits.get": Operation("credits.get", "GET", "/credits", (), "json"),
    "credits.ledger": Operation("credits.ledger", "GET", "/credits/ledger", (), "json"),
    "credits.listBudgets": Operation("credits.listBudgets", "GET", "/credits/budgets", (), "json"),
    "credits.packages": Operation("credits.packages", "GET", "/credits/packages", (), "json"),
    "credits.updateBudget": Operation("credits.updateBudget", "PATCH", "/credits/budgets/{id}", ("id",), "json"),
    "credits.usage": Operation("credits.usage", "GET", "/credits/usage", (), "json"),
    "desktop.action": Operation("desktop.action", "POST", "/sandboxes/{id}/desktop/actions", ("id",), "json"),
    "desktop.screenshot": Operation("desktop.screenshot", "GET", "/sandboxes/{id}/desktop/screenshot", ("id",), "binary"),
    "me.get": Operation("me.get", "GET", "/me", (), "json"),
    "ports.createToken": Operation("ports.createToken", "POST", "/sandboxes/{id}/ports/{portId}/tokens", ("id", "portId"), "json"),
    "ports.expose": Operation("ports.expose", "POST", "/sandboxes/{id}/ports", ("id",), "json"),
    "ports.get": Operation("ports.get", "GET", "/sandboxes/{id}/ports/{portId}", ("id", "portId"), "json"),
    "ports.list": Operation("ports.list", "GET", "/sandboxes/{id}/ports", ("id",), "json"),
    "ports.remove": Operation("ports.remove", "DELETE", "/sandboxes/{id}/ports/{portId}", ("id", "portId"), "empty"),
    "ports.revokeToken": Operation("ports.revokeToken", "DELETE", "/sandboxes/{id}/ports/{portId}/tokens/{jti}", ("id", "portId", "jti"), "empty"),
    "sandboxes.addTools": Operation("sandboxes.addTools", "POST", "/sandboxes/{id}/tools", ("id",), "json"),
    "sandboxes.bulkPause": Operation("sandboxes.bulkPause", "POST", "/sandboxes/bulk/pause", (), "json"),
    "sandboxes.bulkResume": Operation("sandboxes.bulkResume", "POST", "/sandboxes/bulk/resume", (), "json"),
    "sandboxes.cancelExecution": Operation("sandboxes.cancelExecution", "POST", "/sandboxes/{id}/executions/{executionId}/cancel", ("id", "executionId"), "json"),
    "sandboxes.create": Operation("sandboxes.create", "POST", "/sandboxes", (), "json"),
    "sandboxes.createSchedule": Operation("sandboxes.createSchedule", "POST", "/sandboxes/{id}/schedules", ("id",), "json"),
    "sandboxes.destroy": Operation("sandboxes.destroy", "POST", "/sandboxes/{id}/destroy", ("id",), "json"),
    "sandboxes.downloadFile": Operation("sandboxes.downloadFile", "GET", "/sandboxes/{id}/files/raw", ("id",), "binary"),
    "sandboxes.exec": Operation("sandboxes.exec", "POST", "/sandboxes/{id}/exec", ("id",), "json"),
    "sandboxes.get": Operation("sandboxes.get", "GET", "/sandboxes/{id}", ("id",), "json"),
    "sandboxes.list": Operation("sandboxes.list", "GET", "/sandboxes", (), "json"),
    "sandboxes.listSchedules": Operation("sandboxes.listSchedules", "GET", "/sandboxes/{id}/schedules", ("id",), "json"),
    "sandboxes.listTools": Operation("sandboxes.listTools", "GET", "/sandboxes/{id}/tools", ("id",), "json"),
    "sandboxes.pause": Operation("sandboxes.pause", "POST", "/sandboxes/{id}/pause", ("id",), "json"),
    "sandboxes.readFile": Operation("sandboxes.readFile", "GET", "/sandboxes/{id}/files", ("id",), "json"),
    "sandboxes.resume": Operation("sandboxes.resume", "POST", "/sandboxes/{id}/resume", ("id",), "json"),
    "sandboxes.retryTool": Operation("sandboxes.retryTool", "POST", "/sandboxes/{id}/tools/{toolId}/retry", ("id", "toolId"), "json"),
    "sandboxes.stop": Operation("sandboxes.stop", "POST", "/sandboxes/{id}/stop", ("id",), "json"),
    "sandboxes.streamOutput": Operation("sandboxes.streamOutput", "GET", "/sandboxes/{id}/executions/{executionId}/output", ("id", "executionId"), "stream"),
    "sandboxes.update": Operation("sandboxes.update", "PATCH", "/sandboxes/{id}", ("id",), "json"),
    "sandboxes.uploadFile": Operation("sandboxes.uploadFile", "PUT", "/sandboxes/{id}/files/raw", ("id",), "json"),
    "sandboxes.usage": Operation("sandboxes.usage", "GET", "/sandboxes/{id}/usage", ("id",), "json"),
    "sandboxes.writeFile": Operation("sandboxes.writeFile", "PUT", "/sandboxes/{id}/files", ("id",), "json"),
    "schedules.create": Operation("schedules.create", "POST", "/schedules", (), "json"),
    "schedules.delete": Operation("schedules.delete", "DELETE", "/schedules/{id}", ("id",), "empty"),
    "schedules.get": Operation("schedules.get", "GET", "/schedules/{id}", ("id",), "json"),
    "schedules.list": Operation("schedules.list", "GET", "/schedules", (), "json"),
    "schedules.listRuns": Operation("schedules.listRuns", "GET", "/schedules/{id}/runs", ("id",), "json"),
    "schedules.rotateTriggerToken": Operation("schedules.rotateTriggerToken", "POST", "/schedules/{id}/trigger-token", ("id",), "json"),
    "schedules.run": Operation("schedules.run", "POST", "/schedules/{id}/run", ("id",), "json"),
    "schedules.update": Operation("schedules.update", "PATCH", "/schedules/{id}", ("id",), "json"),
    "services.create": Operation("services.create", "POST", "/sandboxes/{id}/services", ("id",), "json"),
    "services.delete": Operation("services.delete", "DELETE", "/sandboxes/{id}/services/{name}", ("id", "name"), "empty"),
    "services.list": Operation("services.list", "GET", "/sandboxes/{id}/services", ("id",), "json"),
    "services.logs": Operation("services.logs", "GET", "/sandboxes/{id}/services/{name}/logs", ("id", "name"), "json"),
    "services.restart": Operation("services.restart", "POST", "/sandboxes/{id}/services/{name}/restart", ("id", "name"), "json"),
    "services.start": Operation("services.start", "POST", "/sandboxes/{id}/services/{name}/start", ("id", "name"), "json"),
    "services.stop": Operation("services.stop", "POST", "/sandboxes/{id}/services/{name}/stop", ("id", "name"), "json"),
    "services.update": Operation("services.update", "PATCH", "/sandboxes/{id}/services/{name}", ("id", "name"), "json"),
    "snapshots.create": Operation("snapshots.create", "POST", "/snapshots", (), "json"),
    "snapshots.delete": Operation("snapshots.delete", "DELETE", "/snapshots/{id}", ("id",), "empty"),
    "snapshots.fanout": Operation("snapshots.fanout", "POST", "/snapshots/{id}/fanout", ("id",), "json"),
    "snapshots.list": Operation("snapshots.list", "GET", "/snapshots", (), "json"),
    "templates.list": Operation("templates.list", "GET", "/templates", (), "json"),
    "terminals.create": Operation("terminals.create", "POST", "/sandboxes/{id}/terminal-sessions", ("id",), "json"),
    "terminals.delete": Operation("terminals.delete", "DELETE", "/terminal-sessions/{id}", ("id",), "empty"),
    "terminals.get": Operation("terminals.get", "GET", "/terminal-sessions/{id}", ("id",), "json"),
    "terminals.issueTicket": Operation("terminals.issueTicket", "POST", "/terminal-sessions/{id}/tickets", ("id",), "json"),
    "terminals.list": Operation("terminals.list", "GET", "/sandboxes/{id}/terminal-sessions", ("id",), "json"),
    "usage.summary": Operation("usage.summary", "GET", "/usage/summary", (), "json"),
    "workspace.get": Operation("workspace.get", "GET", "/workspace", (), "json"),
    "workspace.resize": Operation("workspace.resize", "PUT", "/workspace/size", (), "json"),
}

# Non-object component schemas (enums stay plain values: unknown ones are possible).
ErrorCode = str


@dataclass(frozen=True, kw_only=True)
class AddMachineToolsDto:
    """Schema AddMachineToolsDto (#/components/schemas/AddMachineToolsDto)."""

    tools: list[str]

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AddMachineToolsDto:
        return cls(
            tools=data.get("tools"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["tools"] = to_json(self.tools)
        return out


@dataclass(frozen=True, kw_only=True)
class AgentRun:
    """Schema AgentRun (#/components/schemas/AgentRun)."""

    agent: str  # one of: claude-code, codex, gemini-cli, aider, opencode (unknown values possible)
    branch: Optional[str] = None
    cancel_requested: bool
    changed_files: Optional[float] = None
    created_at: str
    destroy_on_finish: bool
    diff_stat: Optional[str] = None
    exit_code: Optional[float] = None
    failure_reason: Optional[str] = None  # one of: budget_exceeded, credit_insufficient, plan_limit, machine_unavailable, tools_failed, tools_timeout, clone_failed, agent_not_found, agent_failed, github_unavailable, pr_failed, orchestrator_lost, internal_error (unknown values possible)
    finished_at: Optional[str] = None
    github_installation_id: Optional[str] = None
    group_id: Optional[str] = None
    id: str
    issue_number: Optional[float] = None
    machine_id: Optional[str] = None
    output_tail: Optional[str] = None
    pr_number: Optional[float] = None
    pr_url: Optional[str] = None
    repo_url: str
    secrets: list[str]
    size: str  # one of: small, medium, large (unknown values possible)
    started_at: Optional[str] = None
    status: str  # one of: queued, provisioning, installing, cloning, running, succeeded, failed, timed_out, cancelled (unknown values possible)
    task: str
    timeout_minutes: float
    updated_at: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AgentRun:
        return cls(
            agent=data.get("agent"),
            branch=data.get("branch"),
            cancel_requested=data.get("cancelRequested"),
            changed_files=data.get("changedFiles"),
            created_at=data.get("createdAt"),
            destroy_on_finish=data.get("destroyOnFinish"),
            diff_stat=data.get("diffStat"),
            exit_code=data.get("exitCode"),
            failure_reason=data.get("failureReason"),
            finished_at=data.get("finishedAt"),
            github_installation_id=data.get("githubInstallationId"),
            group_id=data.get("groupId"),
            id=data.get("id"),
            issue_number=data.get("issueNumber"),
            machine_id=data.get("machineId"),
            output_tail=data.get("outputTail"),
            pr_number=data.get("prNumber"),
            pr_url=data.get("prUrl"),
            repo_url=data.get("repoUrl"),
            secrets=data.get("secrets"),
            size=data.get("size"),
            started_at=data.get("startedAt"),
            status=data.get("status"),
            task=data.get("task"),
            timeout_minutes=data.get("timeoutMinutes"),
            updated_at=data.get("updatedAt"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["agent"] = to_json(self.agent)
        out["branch"] = to_json(self.branch)
        out["cancelRequested"] = to_json(self.cancel_requested)
        out["changedFiles"] = to_json(self.changed_files)
        out["createdAt"] = to_json(self.created_at)
        out["destroyOnFinish"] = to_json(self.destroy_on_finish)
        out["diffStat"] = to_json(self.diff_stat)
        out["exitCode"] = to_json(self.exit_code)
        out["failureReason"] = to_json(self.failure_reason)
        out["finishedAt"] = to_json(self.finished_at)
        out["githubInstallationId"] = to_json(self.github_installation_id)
        out["groupId"] = to_json(self.group_id)
        out["id"] = to_json(self.id)
        out["issueNumber"] = to_json(self.issue_number)
        out["machineId"] = to_json(self.machine_id)
        out["outputTail"] = to_json(self.output_tail)
        out["prNumber"] = to_json(self.pr_number)
        out["prUrl"] = to_json(self.pr_url)
        out["repoUrl"] = to_json(self.repo_url)
        out["secrets"] = to_json(self.secrets)
        out["size"] = to_json(self.size)
        out["startedAt"] = to_json(self.started_at)
        out["status"] = to_json(self.status)
        out["task"] = to_json(self.task)
        out["timeoutMinutes"] = to_json(self.timeout_minutes)
        out["updatedAt"] = to_json(self.updated_at)
        return out


@dataclass(frozen=True, kw_only=True)
class AgentRunGroup:
    """Schema AgentRunGroup (#/components/schemas/AgentRunGroup)."""

    branch: Optional[str] = None
    created_at: str
    id: str
    name: Optional[str] = None
    repo_url: str
    runs: list[AgentRunGroupRun]
    status: str  # one of: running, finished (unknown values possible)
    task: str
    total_cost_kurus: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AgentRunGroup:
        return cls(
            branch=data.get("branch"),
            created_at=data.get("createdAt"),
            id=data.get("id"),
            name=data.get("name"),
            repo_url=data.get("repoUrl"),
            runs=from_list(AgentRunGroupRun, data.get("runs")),
            status=data.get("status"),
            task=data.get("task"),
            total_cost_kurus=data.get("totalCostKurus"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["branch"] = to_json(self.branch)
        out["createdAt"] = to_json(self.created_at)
        out["id"] = to_json(self.id)
        out["name"] = to_json(self.name)
        out["repoUrl"] = to_json(self.repo_url)
        out["runs"] = to_json(self.runs)
        out["status"] = to_json(self.status)
        out["task"] = to_json(self.task)
        out["totalCostKurus"] = to_json(self.total_cost_kurus)
        return out


@dataclass(frozen=True, kw_only=True)
class AgentRunGroupRun:
    """Schema AgentRunGroupRun (#/components/schemas/AgentRunGroupRun)."""

    agent: str  # one of: claude-code, codex, gemini-cli, aider, opencode (unknown values possible)
    changed_files: Optional[float] = None
    cost_kurus: Optional[float] = None
    destroy_on_finish: bool
    diff_stat: Optional[str] = None
    duration_seconds: Optional[float] = None
    exit_code: Optional[float] = None
    failure_reason: Optional[str] = None  # one of: budget_exceeded, credit_insufficient, plan_limit, machine_unavailable, tools_failed, tools_timeout, clone_failed, agent_not_found, agent_failed, github_unavailable, pr_failed, orchestrator_lost, internal_error (unknown values possible)
    finished_at: Optional[str] = None
    id: str
    machine_id: Optional[str] = None
    machine_seconds: float
    started_at: Optional[str] = None
    status: str  # one of: queued, provisioning, installing, cloning, running, succeeded, failed, timed_out, cancelled (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AgentRunGroupRun:
        return cls(
            agent=data.get("agent"),
            changed_files=data.get("changedFiles"),
            cost_kurus=data.get("costKurus"),
            destroy_on_finish=data.get("destroyOnFinish"),
            diff_stat=data.get("diffStat"),
            duration_seconds=data.get("durationSeconds"),
            exit_code=data.get("exitCode"),
            failure_reason=data.get("failureReason"),
            finished_at=data.get("finishedAt"),
            id=data.get("id"),
            machine_id=data.get("machineId"),
            machine_seconds=data.get("machineSeconds"),
            started_at=data.get("startedAt"),
            status=data.get("status"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["agent"] = to_json(self.agent)
        out["changedFiles"] = to_json(self.changed_files)
        out["costKurus"] = to_json(self.cost_kurus)
        out["destroyOnFinish"] = to_json(self.destroy_on_finish)
        out["diffStat"] = to_json(self.diff_stat)
        out["durationSeconds"] = to_json(self.duration_seconds)
        out["exitCode"] = to_json(self.exit_code)
        out["failureReason"] = to_json(self.failure_reason)
        out["finishedAt"] = to_json(self.finished_at)
        out["id"] = to_json(self.id)
        out["machineId"] = to_json(self.machine_id)
        out["machineSeconds"] = to_json(self.machine_seconds)
        out["startedAt"] = to_json(self.started_at)
        out["status"] = to_json(self.status)
        return out


@dataclass(frozen=True, kw_only=True)
class ApiError:
    """Schema ApiError (#/components/schemas/ApiError)."""

    code: Optional[ErrorCode] = None
    details: Optional[dict[str, Any]] = None
    error: str
    message: str
    status_code: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ApiError:
        return cls(
            code=data.get("code"),
            details=data.get("details"),
            error=data.get("error"),
            message=data.get("message"),
            status_code=data.get("statusCode"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.code is not None:
            out["code"] = to_json(self.code)
        if self.details is not None:
            out["details"] = to_json(self.details)
        out["error"] = to_json(self.error)
        out["message"] = to_json(self.message)
        out["statusCode"] = to_json(self.status_code)
        return out


@dataclass(frozen=True, kw_only=True)
class Budget:
    """Schema Budget (#/components/schemas/Budget)."""

    action: str  # one of: warn, pause (unknown values possible)
    created_at: str
    id: str
    limit_kurus: float
    period_end: str
    period_start: str
    sandbox_id: Optional[str] = None
    sandbox_name: Optional[str] = None
    scope: str  # one of: organization, machine (unknown values possible)
    spent_kurus: float
    state: str  # one of: ok, warning, exceeded (unknown values possible)
    updated_at: str
    used_percent: float
    warn_percent: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Budget:
        return cls(
            action=data.get("action"),
            created_at=data.get("createdAt"),
            id=data.get("id"),
            limit_kurus=data.get("limitKurus"),
            period_end=data.get("periodEnd"),
            period_start=data.get("periodStart"),
            sandbox_id=data.get("sandboxId"),
            sandbox_name=data.get("sandboxName"),
            scope=data.get("scope"),
            spent_kurus=data.get("spentKurus"),
            state=data.get("state"),
            updated_at=data.get("updatedAt"),
            used_percent=data.get("usedPercent"),
            warn_percent=data.get("warnPercent"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["action"] = to_json(self.action)
        out["createdAt"] = to_json(self.created_at)
        out["id"] = to_json(self.id)
        out["limitKurus"] = to_json(self.limit_kurus)
        out["periodEnd"] = to_json(self.period_end)
        out["periodStart"] = to_json(self.period_start)
        out["sandboxId"] = to_json(self.sandbox_id)
        out["sandboxName"] = to_json(self.sandbox_name)
        out["scope"] = to_json(self.scope)
        out["spentKurus"] = to_json(self.spent_kurus)
        out["state"] = to_json(self.state)
        out["updatedAt"] = to_json(self.updated_at)
        out["usedPercent"] = to_json(self.used_percent)
        out["warnPercent"] = to_json(self.warn_percent)
        return out


@dataclass(frozen=True, kw_only=True)
class BudgetList:
    """Schema BudgetList (#/components/schemas/BudgetList)."""

    items: list[Budget]
    organization_spent_kurus: float
    period_end: str
    period_start: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> BudgetList:
        return cls(
            items=from_list(Budget, data.get("items")),
            organization_spent_kurus=data.get("organizationSpentKurus"),
            period_end=data.get("periodEnd"),
            period_start=data.get("periodStart"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["items"] = to_json(self.items)
        out["organizationSpentKurus"] = to_json(self.organization_spent_kurus)
        out["periodEnd"] = to_json(self.period_end)
        out["periodStart"] = to_json(self.period_start)
        return out


@dataclass(frozen=True, kw_only=True)
class BulkItemError:
    """Schema BulkItemError (#/components/schemas/BulkItemError)."""

    code: str  # one of: SANDBOX_NOT_FOUND, INVALID_STATE, MACHINE_OWNER_SUSPENDED, MACHINE_ABUSE_HOLD, NEW_ACCOUNT_LIMIT (unknown values possible)
    message: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> BulkItemError:
        return cls(
            code=data.get("code"),
            message=data.get("message"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["code"] = to_json(self.code)
        out["message"] = to_json(self.message)
        return out


@dataclass(frozen=True, kw_only=True)
class BulkItemResult:
    """Schema BulkItemResult (#/components/schemas/BulkItemResult)."""

    error: Optional[BulkItemError] = None
    ok: bool
    sandbox_id: str
    status: Optional[str] = None  # one of: creating, running, paused, stopped, error (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> BulkItemResult:
        return cls(
            error=from_obj(BulkItemError, data.get("error")),
            ok=data.get("ok"),
            sandbox_id=data.get("sandboxId"),
            status=data.get("status"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.error is not None:
            out["error"] = to_json(self.error)
        out["ok"] = to_json(self.ok)
        out["sandboxId"] = to_json(self.sandbox_id)
        if self.status is not None:
            out["status"] = to_json(self.status)
        return out


@dataclass(frozen=True, kw_only=True)
class BulkResult:
    """Schema BulkResult (#/components/schemas/BulkResult)."""

    results: list[BulkItemResult]

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> BulkResult:
        return cls(
            results=from_list(BulkItemResult, data.get("results")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["results"] = to_json(self.results)
        return out


@dataclass(frozen=True, kw_only=True)
class BulkSandboxDto:
    """Schema BulkSandboxDto (#/components/schemas/BulkSandboxDto)."""

    ids: list[str]

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> BulkSandboxDto:
        return cls(
            ids=data.get("ids"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["ids"] = to_json(self.ids)
        return out


@dataclass(frozen=True, kw_only=True)
class CancelExecution:
    """Schema CancelExecution (#/components/schemas/CancelExecution)."""

    cancelled: bool
    execution_id: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CancelExecution:
        return cls(
            cancelled=data.get("cancelled"),
            execution_id=data.get("executionId"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["cancelled"] = to_json(self.cancelled)
        out["executionId"] = to_json(self.execution_id)
        return out


@dataclass(frozen=True, kw_only=True)
class CreateAgentRunDto:
    """Schema CreateAgentRunDto (#/components/schemas/CreateAgentRunDto)."""

    agent: str  # one of: claude-code, codex, gemini-cli, aider, opencode (unknown values possible)
    branch: Optional[str] = None
    destroy_on_finish: Optional[bool] = None
    repo_url: str
    secrets: Optional[list[str]] = None
    size: Optional[str] = None  # one of: small, medium, large (unknown values possible)
    task: str
    timeout_minutes: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreateAgentRunDto:
        return cls(
            agent=data.get("agent"),
            branch=data.get("branch"),
            destroy_on_finish=data.get("destroyOnFinish"),
            repo_url=data.get("repoUrl"),
            secrets=data.get("secrets"),
            size=data.get("size"),
            task=data.get("task"),
            timeout_minutes=data.get("timeoutMinutes"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["agent"] = to_json(self.agent)
        if self.branch is not None:
            out["branch"] = to_json(self.branch)
        if self.destroy_on_finish is not None:
            out["destroyOnFinish"] = to_json(self.destroy_on_finish)
        out["repoUrl"] = to_json(self.repo_url)
        if self.secrets is not None:
            out["secrets"] = to_json(self.secrets)
        if self.size is not None:
            out["size"] = to_json(self.size)
        out["task"] = to_json(self.task)
        if self.timeout_minutes is not None:
            out["timeoutMinutes"] = to_json(self.timeout_minutes)
        return out


@dataclass(frozen=True, kw_only=True)
class CreateAgentRunGroupDto:
    """Schema CreateAgentRunGroupDto (#/components/schemas/CreateAgentRunGroupDto)."""

    agents: list[str]
    branch: Optional[str] = None
    destroy_on_finish: Optional[bool] = None
    name: Optional[str] = None
    repo_url: str
    secrets: Optional[list[str]] = None
    size: Optional[str] = None  # one of: small, medium, large (unknown values possible)
    task: str
    timeout_minutes: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreateAgentRunGroupDto:
        return cls(
            agents=data.get("agents"),
            branch=data.get("branch"),
            destroy_on_finish=data.get("destroyOnFinish"),
            name=data.get("name"),
            repo_url=data.get("repoUrl"),
            secrets=data.get("secrets"),
            size=data.get("size"),
            task=data.get("task"),
            timeout_minutes=data.get("timeoutMinutes"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["agents"] = to_json(self.agents)
        if self.branch is not None:
            out["branch"] = to_json(self.branch)
        if self.destroy_on_finish is not None:
            out["destroyOnFinish"] = to_json(self.destroy_on_finish)
        if self.name is not None:
            out["name"] = to_json(self.name)
        out["repoUrl"] = to_json(self.repo_url)
        if self.secrets is not None:
            out["secrets"] = to_json(self.secrets)
        if self.size is not None:
            out["size"] = to_json(self.size)
        out["task"] = to_json(self.task)
        if self.timeout_minutes is not None:
            out["timeoutMinutes"] = to_json(self.timeout_minutes)
        return out


@dataclass(frozen=True, kw_only=True)
class CreateAgentScheduleDto:
    """Schema CreateAgentScheduleDto (#/components/schemas/CreateAgentScheduleDto)."""

    agent: str  # one of: claude-code, codex, gemini-cli, aider, opencode (unknown values possible)
    branch: Optional[str] = None
    cron: str
    kind: str  # one of: agent (unknown values possible)
    name: str
    repo_url: str
    secrets: Optional[list[str]] = None
    size: Optional[str] = None  # one of: small, medium, large (unknown values possible)
    task: str
    timeout_minutes: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreateAgentScheduleDto:
        return cls(
            agent=data.get("agent"),
            branch=data.get("branch"),
            cron=data.get("cron"),
            kind=data.get("kind"),
            name=data.get("name"),
            repo_url=data.get("repoUrl"),
            secrets=data.get("secrets"),
            size=data.get("size"),
            task=data.get("task"),
            timeout_minutes=data.get("timeoutMinutes"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["agent"] = to_json(self.agent)
        if self.branch is not None:
            out["branch"] = to_json(self.branch)
        out["cron"] = to_json(self.cron)
        out["kind"] = to_json(self.kind)
        out["name"] = to_json(self.name)
        out["repoUrl"] = to_json(self.repo_url)
        if self.secrets is not None:
            out["secrets"] = to_json(self.secrets)
        if self.size is not None:
            out["size"] = to_json(self.size)
        out["task"] = to_json(self.task)
        if self.timeout_minutes is not None:
            out["timeoutMinutes"] = to_json(self.timeout_minutes)
        return out


@dataclass(frozen=True, kw_only=True)
class CreateBudgetDto:
    """Schema CreateBudgetDto (#/components/schemas/CreateBudgetDto)."""

    action: Optional[str] = None  # one of: warn, pause (unknown values possible)
    limit_kurus: float
    sandbox_id: Optional[str] = None
    warn_percent: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreateBudgetDto:
        return cls(
            action=data.get("action"),
            limit_kurus=data.get("limitKurus"),
            sandbox_id=data.get("sandboxId"),
            warn_percent=data.get("warnPercent"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.action is not None:
            out["action"] = to_json(self.action)
        out["limitKurus"] = to_json(self.limit_kurus)
        if self.sandbox_id is not None:
            out["sandboxId"] = to_json(self.sandbox_id)
        if self.warn_percent is not None:
            out["warnPercent"] = to_json(self.warn_percent)
        return out


@dataclass(frozen=True, kw_only=True)
class CreateMachineServiceDto:
    """Schema CreateMachineServiceDto (#/components/schemas/CreateMachineServiceDto)."""

    command: str
    cwd: Optional[str] = None
    enabled: Optional[bool] = None
    name: str
    restart: Optional[str] = None  # one of: always, on-failure (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreateMachineServiceDto:
        return cls(
            command=data.get("command"),
            cwd=data.get("cwd"),
            enabled=data.get("enabled"),
            name=data.get("name"),
            restart=data.get("restart"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["command"] = to_json(self.command)
        if self.cwd is not None:
            out["cwd"] = to_json(self.cwd)
        if self.enabled is not None:
            out["enabled"] = to_json(self.enabled)
        out["name"] = to_json(self.name)
        if self.restart is not None:
            out["restart"] = to_json(self.restart)
        return out


@dataclass(frozen=True, kw_only=True)
class CreateSandboxDto:
    """Schema CreateSandboxDto (#/components/schemas/CreateSandboxDto)."""

    auto_pause: Optional[bool] = None
    env: Optional[list[SandboxEnvVarDto]] = None
    golden_image: Optional[str] = None
    idle_timeout_minutes: Optional[float] = None
    image_tag: Optional[str] = None
    name: str
    sandbox_id: Optional[str] = None
    size: Optional[str] = None  # one of: small, medium, large (unknown values possible)
    snapshot_id: Optional[str] = None
    template_code: Optional[str] = None
    tools: Optional[list[str]] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreateSandboxDto:
        return cls(
            auto_pause=data.get("autoPause"),
            env=from_list(SandboxEnvVarDto, data.get("env")),
            golden_image=data.get("goldenImage"),
            idle_timeout_minutes=data.get("idleTimeoutMinutes"),
            image_tag=data.get("imageTag"),
            name=data.get("name"),
            sandbox_id=data.get("sandboxId"),
            size=data.get("size"),
            snapshot_id=data.get("snapshotId"),
            template_code=data.get("templateCode"),
            tools=data.get("tools"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.auto_pause is not None:
            out["autoPause"] = to_json(self.auto_pause)
        if self.env is not None:
            out["env"] = to_json(self.env)
        if self.golden_image is not None:
            out["goldenImage"] = to_json(self.golden_image)
        if self.idle_timeout_minutes is not None:
            out["idleTimeoutMinutes"] = to_json(self.idle_timeout_minutes)
        if self.image_tag is not None:
            out["imageTag"] = to_json(self.image_tag)
        out["name"] = to_json(self.name)
        if self.sandbox_id is not None:
            out["sandboxId"] = to_json(self.sandbox_id)
        if self.size is not None:
            out["size"] = to_json(self.size)
        if self.snapshot_id is not None:
            out["snapshotId"] = to_json(self.snapshot_id)
        if self.template_code is not None:
            out["templateCode"] = to_json(self.template_code)
        if self.tools is not None:
            out["tools"] = to_json(self.tools)
        return out


@dataclass(frozen=True, kw_only=True)
class CreateScheduleDto:
    """Schema CreateScheduleDto (#/components/schemas/CreateScheduleDto)."""

    command: str
    cron: str
    name: str
    timeout_minutes: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreateScheduleDto:
        return cls(
            command=data.get("command"),
            cron=data.get("cron"),
            name=data.get("name"),
            timeout_minutes=data.get("timeoutMinutes"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["command"] = to_json(self.command)
        out["cron"] = to_json(self.cron)
        out["name"] = to_json(self.name)
        if self.timeout_minutes is not None:
            out["timeoutMinutes"] = to_json(self.timeout_minutes)
        return out


@dataclass(frozen=True, kw_only=True)
class CreateSnapshotDto:
    """Schema CreateSnapshotDto (#/components/schemas/CreateSnapshotDto)."""

    name: str
    sandbox_id: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreateSnapshotDto:
        return cls(
            name=data.get("name"),
            sandbox_id=data.get("sandboxId"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["name"] = to_json(self.name)
        out["sandboxId"] = to_json(self.sandbox_id)
        return out


@dataclass(frozen=True, kw_only=True)
class CreateTerminalSessionDto:
    """Schema CreateTerminalSessionDto (#/components/schemas/CreateTerminalSessionDto)."""

    client_kind: Optional[str] = None  # one of: cli, web, sdk (unknown values possible)
    cols: float
    command: Optional[str] = None
    rows: float
    term: Optional[str] = None  # one of: xterm-256color, xterm, screen-256color, tmux-256color, vt100 (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreateTerminalSessionDto:
        return cls(
            client_kind=data.get("clientKind"),
            cols=data.get("cols"),
            command=data.get("command"),
            rows=data.get("rows"),
            term=data.get("term"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.client_kind is not None:
            out["clientKind"] = to_json(self.client_kind)
        out["cols"] = to_json(self.cols)
        if self.command is not None:
            out["command"] = to_json(self.command)
        out["rows"] = to_json(self.rows)
        if self.term is not None:
            out["term"] = to_json(self.term)
        return out


@dataclass(frozen=True, kw_only=True)
class Credit:
    """Schema Credit (#/components/schemas/Credit)."""

    active_lots: list[CreditActiveLot]
    balance_kurus: float
    burn_rate_kurus_per_hour: Optional[float] = None
    cycle_base_kurus: float
    enforced: bool
    estimated_remaining_minutes: Optional[float] = None
    expiring_lots: list[CreditExpiringLot]
    state: str  # one of: ok, low, exhausted (unknown values possible)
    used_percent: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Credit:
        return cls(
            active_lots=from_list(CreditActiveLot, data.get("activeLots")),
            balance_kurus=data.get("balanceKurus"),
            burn_rate_kurus_per_hour=data.get("burnRateKurusPerHour"),
            cycle_base_kurus=data.get("cycleBaseKurus"),
            enforced=data.get("enforced"),
            estimated_remaining_minutes=data.get("estimatedRemainingMinutes"),
            expiring_lots=from_list(CreditExpiringLot, data.get("expiringLots")),
            state=data.get("state"),
            used_percent=data.get("usedPercent"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["activeLots"] = to_json(self.active_lots)
        out["balanceKurus"] = to_json(self.balance_kurus)
        out["burnRateKurusPerHour"] = to_json(self.burn_rate_kurus_per_hour)
        out["cycleBaseKurus"] = to_json(self.cycle_base_kurus)
        out["enforced"] = to_json(self.enforced)
        out["estimatedRemainingMinutes"] = to_json(self.estimated_remaining_minutes)
        out["expiringLots"] = to_json(self.expiring_lots)
        out["state"] = to_json(self.state)
        out["usedPercent"] = to_json(self.used_percent)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditActiveLot:
    """Schema CreditActiveLot (#/components/schemas/CreditActiveLot)."""

    amount_kurus: float
    expires_at: Optional[str] = None
    granted_at: str
    package_name: Optional[str] = None
    remaining_kurus: float
    source: str  # one of: beta, paid, promo, operator (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditActiveLot:
        return cls(
            amount_kurus=data.get("amountKurus"),
            expires_at=data.get("expiresAt"),
            granted_at=data.get("grantedAt"),
            package_name=data.get("packageName"),
            remaining_kurus=data.get("remainingKurus"),
            source=data.get("source"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["amountKurus"] = to_json(self.amount_kurus)
        out["expiresAt"] = to_json(self.expires_at)
        out["grantedAt"] = to_json(self.granted_at)
        out["packageName"] = to_json(self.package_name)
        out["remainingKurus"] = to_json(self.remaining_kurus)
        out["source"] = to_json(self.source)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditExpiringLot:
    """Schema CreditExpiringLot (#/components/schemas/CreditExpiringLot)."""

    amount_kurus: float
    expires_at: str
    remaining_kurus: float
    source: str  # one of: beta, paid, promo, operator (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditExpiringLot:
        return cls(
            amount_kurus=data.get("amountKurus"),
            expires_at=data.get("expiresAt"),
            remaining_kurus=data.get("remainingKurus"),
            source=data.get("source"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["amountKurus"] = to_json(self.amount_kurus)
        out["expiresAt"] = to_json(self.expires_at)
        out["remainingKurus"] = to_json(self.remaining_kurus)
        out["source"] = to_json(self.source)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditLedgerEntry:
    """Schema CreditLedgerEntry (#/components/schemas/CreditLedgerEntry)."""

    actor: str
    amount_kurus: float
    balance_after_kurus: float
    created_at: str
    date: Optional[str] = None
    entry_count: float
    id: str
    package_code: Optional[str] = None
    package_name: Optional[str] = None
    source: Optional[str] = None  # one of: beta, paid, promo, operator (unknown values possible)
    type: str  # one of: grant, usage, adjustment, expiry, refund, reversal (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditLedgerEntry:
        return cls(
            actor=data.get("actor"),
            amount_kurus=data.get("amountKurus"),
            balance_after_kurus=data.get("balanceAfterKurus"),
            created_at=data.get("createdAt"),
            date=data.get("date"),
            entry_count=data.get("entryCount"),
            id=data.get("id"),
            package_code=data.get("packageCode"),
            package_name=data.get("packageName"),
            source=data.get("source"),
            type=data.get("type"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["actor"] = to_json(self.actor)
        out["amountKurus"] = to_json(self.amount_kurus)
        out["balanceAfterKurus"] = to_json(self.balance_after_kurus)
        out["createdAt"] = to_json(self.created_at)
        out["date"] = to_json(self.date)
        out["entryCount"] = to_json(self.entry_count)
        out["id"] = to_json(self.id)
        out["packageCode"] = to_json(self.package_code)
        out["packageName"] = to_json(self.package_name)
        out["source"] = to_json(self.source)
        out["type"] = to_json(self.type)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditLedgerPage:
    """Schema CreditLedgerPage (#/components/schemas/CreditLedgerPage)."""

    items: list[CreditLedgerEntry]
    next_cursor: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditLedgerPage:
        return cls(
            items=from_list(CreditLedgerEntry, data.get("items")),
            next_cursor=data.get("nextCursor"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["items"] = to_json(self.items)
        out["nextCursor"] = to_json(self.next_cursor)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditPackage:
    """Schema CreditPackage (#/components/schemas/CreditPackage)."""

    billing: str  # one of: monthly, one_time (unknown values possible)
    code: str
    credit_kurus: float
    description: Optional[str] = None
    id: str
    kind: str  # one of: beta, paid, promo, operator (unknown values possible)
    name: str
    price_kurus: float
    purchasable: bool
    validity_days: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditPackage:
        return cls(
            billing=data.get("billing"),
            code=data.get("code"),
            credit_kurus=data.get("creditKurus"),
            description=data.get("description"),
            id=data.get("id"),
            kind=data.get("kind"),
            name=data.get("name"),
            price_kurus=data.get("priceKurus"),
            purchasable=data.get("purchasable"),
            validity_days=data.get("validityDays"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["billing"] = to_json(self.billing)
        out["code"] = to_json(self.code)
        out["creditKurus"] = to_json(self.credit_kurus)
        out["description"] = to_json(self.description)
        out["id"] = to_json(self.id)
        out["kind"] = to_json(self.kind)
        out["name"] = to_json(self.name)
        out["priceKurus"] = to_json(self.price_kurus)
        out["purchasable"] = to_json(self.purchasable)
        out["validityDays"] = to_json(self.validity_days)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditUsage:
    """Schema CreditUsage (#/components/schemas/CreditUsage)."""

    from_: str
    group_by: str  # one of: day, machine (unknown values possible)
    items: list[CreditUsageRow]
    to: str
    totals: CreditUsageTotals

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditUsage:
        return cls(
            from_=data.get("from"),
            group_by=data.get("groupBy"),
            items=from_list(CreditUsageRow, data.get("items")),
            to=data.get("to"),
            totals=from_obj(CreditUsageTotals, data.get("totals")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["from"] = to_json(self.from_)
        out["groupBy"] = to_json(self.group_by)
        out["items"] = to_json(self.items)
        out["to"] = to_json(self.to)
        out["totals"] = to_json(self.totals)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditUsageRow:
    """Schema CreditUsageRow (#/components/schemas/CreditUsageRow)."""

    compute_kurus: float
    compute_minutes: float
    key: str
    kind: str  # one of: day, machine, volume, snapshot (unknown values possible)
    label: Optional[str] = None
    storage_gib_hours: float
    storage_kurus: float
    total_kurus: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditUsageRow:
        return cls(
            compute_kurus=data.get("computeKurus"),
            compute_minutes=data.get("computeMinutes"),
            key=data.get("key"),
            kind=data.get("kind"),
            label=data.get("label"),
            storage_gib_hours=data.get("storageGibHours"),
            storage_kurus=data.get("storageKurus"),
            total_kurus=data.get("totalKurus"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["computeKurus"] = to_json(self.compute_kurus)
        out["computeMinutes"] = to_json(self.compute_minutes)
        out["key"] = to_json(self.key)
        out["kind"] = to_json(self.kind)
        out["label"] = to_json(self.label)
        out["storageGibHours"] = to_json(self.storage_gib_hours)
        out["storageKurus"] = to_json(self.storage_kurus)
        out["totalKurus"] = to_json(self.total_kurus)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditUsageTotals:
    """Schema CreditUsageTotals (#/components/schemas/CreditUsageTotals)."""

    compute_kurus: float
    compute_minutes: float
    storage_gib_hours: float
    storage_kurus: float
    total_kurus: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditUsageTotals:
        return cls(
            compute_kurus=data.get("computeKurus"),
            compute_minutes=data.get("computeMinutes"),
            storage_gib_hours=data.get("storageGibHours"),
            storage_kurus=data.get("storageKurus"),
            total_kurus=data.get("totalKurus"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["computeKurus"] = to_json(self.compute_kurus)
        out["computeMinutes"] = to_json(self.compute_minutes)
        out["storageGibHours"] = to_json(self.storage_gib_hours)
        out["storageKurus"] = to_json(self.storage_kurus)
        out["totalKurus"] = to_json(self.total_kurus)
        return out


@dataclass(frozen=True, kw_only=True)
class DesktopActionRequest:
    """Schema DesktopActionRequest (#/components/schemas/DesktopActionRequest)."""

    action: str  # one of: click, double_click, triple_click, right_click, middle_click, mouse_down, mouse_up, move, drag, type, key, scroll, wait, cursor_position (unknown values possible)
    amount: Optional[int] = None
    direction: Optional[str] = None  # one of: up, down, left, right (unknown values possible)
    duration_ms: Optional[int] = None
    keys: Optional[str] = None
    start_x: Optional[int] = None
    start_y: Optional[int] = None
    text: Optional[str] = None
    x: Optional[int] = None
    y: Optional[int] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> DesktopActionRequest:
        return cls(
            action=data.get("action"),
            amount=data.get("amount"),
            direction=data.get("direction"),
            duration_ms=data.get("durationMs"),
            keys=data.get("keys"),
            start_x=data.get("startX"),
            start_y=data.get("startY"),
            text=data.get("text"),
            x=data.get("x"),
            y=data.get("y"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["action"] = to_json(self.action)
        if self.amount is not None:
            out["amount"] = to_json(self.amount)
        if self.direction is not None:
            out["direction"] = to_json(self.direction)
        if self.duration_ms is not None:
            out["durationMs"] = to_json(self.duration_ms)
        if self.keys is not None:
            out["keys"] = to_json(self.keys)
        if self.start_x is not None:
            out["startX"] = to_json(self.start_x)
        if self.start_y is not None:
            out["startY"] = to_json(self.start_y)
        if self.text is not None:
            out["text"] = to_json(self.text)
        if self.x is not None:
            out["x"] = to_json(self.x)
        if self.y is not None:
            out["y"] = to_json(self.y)
        return out


@dataclass(frozen=True, kw_only=True)
class DesktopActionResult:
    """Schema DesktopActionResult (#/components/schemas/DesktopActionResult)."""

    action: str  # one of: click, double_click, triple_click, right_click, middle_click, mouse_down, mouse_up, move, drag, type, key, scroll, wait, cursor_position (unknown values possible)
    cursor: Optional[DesktopCursor] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> DesktopActionResult:
        return cls(
            action=data.get("action"),
            cursor=from_obj(DesktopCursor, data.get("cursor")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["action"] = to_json(self.action)
        if self.cursor is not None:
            out["cursor"] = to_json(self.cursor)
        return out


@dataclass(frozen=True, kw_only=True)
class DesktopCursor:
    """Schema DesktopCursor (#/components/schemas/DesktopCursor)."""

    x: float
    y: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> DesktopCursor:
        return cls(
            x=data.get("x"),
            y=data.get("y"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["x"] = to_json(self.x)
        out["y"] = to_json(self.y)
        return out


@dataclass(frozen=True, kw_only=True)
class ExecDaemonDto:
    """Schema ExecDaemonDto (#/components/schemas/ExecDaemonDto)."""

    command: str
    timeout_ms: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ExecDaemonDto:
        return cls(
            command=data.get("command"),
            timeout_ms=data.get("timeoutMs"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["command"] = to_json(self.command)
        if self.timeout_ms is not None:
            out["timeoutMs"] = to_json(self.timeout_ms)
        return out


@dataclass(frozen=True, kw_only=True)
class ExecStarted:
    """Schema ExecStarted (#/components/schemas/ExecStarted)."""

    execution_id: str
    pid: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ExecStarted:
        return cls(
            execution_id=data.get("executionId"),
            pid=data.get("pid"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["executionId"] = to_json(self.execution_id)
        if self.pid is not None:
            out["pid"] = to_json(self.pid)
        return out


@dataclass(frozen=True, kw_only=True)
class ExposePortDto:
    """Schema ExposePortDto (#/components/schemas/ExposePortDto)."""

    access: Optional[str] = None  # one of: private, public (unknown values possible)
    auto_wake: Optional[bool] = None
    label: Optional[str] = None
    port: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ExposePortDto:
        return cls(
            access=data.get("access"),
            auto_wake=data.get("autoWake"),
            label=data.get("label"),
            port=data.get("port"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.access is not None:
            out["access"] = to_json(self.access)
        if self.auto_wake is not None:
            out["autoWake"] = to_json(self.auto_wake)
        if self.label is not None:
            out["label"] = to_json(self.label)
        out["port"] = to_json(self.port)
        return out


@dataclass(frozen=True, kw_only=True)
class ExposedPort:
    """Schema ExposedPort (#/components/schemas/ExposedPort)."""

    access: str  # one of: private, public (unknown values possible)
    auto_wake: bool
    blocked: bool
    created_at: str
    id: str
    label: Optional[str] = None
    port: float
    sandbox_id: str
    url: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ExposedPort:
        return cls(
            access=data.get("access"),
            auto_wake=data.get("autoWake"),
            blocked=data.get("blocked"),
            created_at=data.get("createdAt"),
            id=data.get("id"),
            label=data.get("label"),
            port=data.get("port"),
            sandbox_id=data.get("sandboxId"),
            url=data.get("url"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["access"] = to_json(self.access)
        out["autoWake"] = to_json(self.auto_wake)
        out["blocked"] = to_json(self.blocked)
        out["createdAt"] = to_json(self.created_at)
        out["id"] = to_json(self.id)
        out["label"] = to_json(self.label)
        out["port"] = to_json(self.port)
        out["sandboxId"] = to_json(self.sandbox_id)
        out["url"] = to_json(self.url)
        return out


@dataclass(frozen=True, kw_only=True)
class FanoutSnapshotDto:
    """Schema FanoutSnapshotDto (#/components/schemas/FanoutSnapshotDto)."""

    all_or_nothing: Optional[bool] = None
    count: float
    name_prefix: Optional[str] = None
    size: Optional[str] = None  # one of: small, medium, large (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> FanoutSnapshotDto:
        return cls(
            all_or_nothing=data.get("allOrNothing"),
            count=data.get("count"),
            name_prefix=data.get("namePrefix"),
            size=data.get("size"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.all_or_nothing is not None:
            out["allOrNothing"] = to_json(self.all_or_nothing)
        out["count"] = to_json(self.count)
        if self.name_prefix is not None:
            out["namePrefix"] = to_json(self.name_prefix)
        if self.size is not None:
            out["size"] = to_json(self.size)
        return out


@dataclass(frozen=True, kw_only=True)
class IssuePreviewTokenDto:
    """Schema IssuePreviewTokenDto (#/components/schemas/IssuePreviewTokenDto)."""

    ttl_seconds: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> IssuePreviewTokenDto:
        return cls(
            ttl_seconds=data.get("ttlSeconds"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.ttl_seconds is not None:
            out["ttlSeconds"] = to_json(self.ttl_seconds)
        return out


@dataclass(frozen=True, kw_only=True)
class IssueTerminalTicketDto:
    """Schema IssueTerminalTicketDto (#/components/schemas/IssueTerminalTicketDto)."""

    cols: Optional[float] = None
    rows: Optional[float] = None
    term: Optional[str] = None  # one of: xterm-256color, xterm, screen-256color, tmux-256color, vt100 (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> IssueTerminalTicketDto:
        return cls(
            cols=data.get("cols"),
            rows=data.get("rows"),
            term=data.get("term"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.cols is not None:
            out["cols"] = to_json(self.cols)
        if self.rows is not None:
            out["rows"] = to_json(self.rows)
        if self.term is not None:
            out["term"] = to_json(self.term)
        return out


@dataclass(frozen=True, kw_only=True)
class Machine:
    """Schema Machine (#/components/schemas/Machine)."""

    auto_pause: bool
    created_at: str
    deleted_at: Optional[str] = None
    disk_mib: Optional[float] = None
    display_geometry: Optional[str] = None
    golden_image: str
    idle_timeout_minutes: Optional[float] = None
    image_kind: str  # one of: terminal, desktop (unknown values possible)
    image_tag: Optional[str] = None
    last_active_at: Optional[str] = None
    memory_mib: Optional[float] = None
    name: str
    organization_id: str
    owner_user_id: Optional[str] = None
    paused_reason: Optional[str] = None  # one of: user, idle, max_runtime, suspended, abuse, credit_exhausted, budget (unknown values possible)
    running_since: Optional[str] = None
    sandbox_id: str
    size: Optional[str] = None  # one of: small, medium, large (unknown values possible)
    source: MachineSource
    source_snapshot_id: Optional[str] = None
    status: str  # one of: creating, running, paused, stopped, error (unknown values possible)
    status_reason: Optional[str] = None
    template_code: Optional[str] = None
    updated_at: str
    vcpu_count: Optional[float] = None
    workspace: str  # one of: persistent, ephemeral (unknown values possible)
    workspace_requested_size_mib: Optional[float] = None
    workspace_size_mib: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Machine:
        return cls(
            auto_pause=data.get("autoPause"),
            created_at=data.get("createdAt"),
            deleted_at=data.get("deletedAt"),
            disk_mib=data.get("diskMib"),
            display_geometry=data.get("displayGeometry"),
            golden_image=data.get("goldenImage"),
            idle_timeout_minutes=data.get("idleTimeoutMinutes"),
            image_kind=data.get("imageKind"),
            image_tag=data.get("imageTag"),
            last_active_at=data.get("lastActiveAt"),
            memory_mib=data.get("memoryMib"),
            name=data.get("name"),
            organization_id=data.get("organizationId"),
            owner_user_id=data.get("ownerUserId"),
            paused_reason=data.get("pausedReason"),
            running_since=data.get("runningSince"),
            sandbox_id=data.get("sandboxId"),
            size=data.get("size"),
            source=from_obj(MachineSource, data.get("source")),
            source_snapshot_id=data.get("sourceSnapshotId"),
            status=data.get("status"),
            status_reason=data.get("statusReason"),
            template_code=data.get("templateCode"),
            updated_at=data.get("updatedAt"),
            vcpu_count=data.get("vcpuCount"),
            workspace=data.get("workspace"),
            workspace_requested_size_mib=data.get("workspaceRequestedSizeMib"),
            workspace_size_mib=data.get("workspaceSizeMib"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["autoPause"] = to_json(self.auto_pause)
        out["createdAt"] = to_json(self.created_at)
        out["deletedAt"] = to_json(self.deleted_at)
        out["diskMib"] = to_json(self.disk_mib)
        out["displayGeometry"] = to_json(self.display_geometry)
        out["goldenImage"] = to_json(self.golden_image)
        out["idleTimeoutMinutes"] = to_json(self.idle_timeout_minutes)
        out["imageKind"] = to_json(self.image_kind)
        out["imageTag"] = to_json(self.image_tag)
        out["lastActiveAt"] = to_json(self.last_active_at)
        out["memoryMib"] = to_json(self.memory_mib)
        out["name"] = to_json(self.name)
        out["organizationId"] = to_json(self.organization_id)
        out["ownerUserId"] = to_json(self.owner_user_id)
        out["pausedReason"] = to_json(self.paused_reason)
        out["runningSince"] = to_json(self.running_since)
        out["sandboxId"] = to_json(self.sandbox_id)
        out["size"] = to_json(self.size)
        out["source"] = to_json(self.source)
        out["sourceSnapshotId"] = to_json(self.source_snapshot_id)
        out["status"] = to_json(self.status)
        out["statusReason"] = to_json(self.status_reason)
        out["templateCode"] = to_json(self.template_code)
        out["updatedAt"] = to_json(self.updated_at)
        out["vcpuCount"] = to_json(self.vcpu_count)
        out["workspace"] = to_json(self.workspace)
        out["workspaceRequestedSizeMib"] = to_json(self.workspace_requested_size_mib)
        out["workspaceSizeMib"] = to_json(self.workspace_size_mib)
        return out


@dataclass(frozen=True, kw_only=True)
class MachineDetail:
    """Schema MachineDetail (#/components/schemas/MachineDetail)."""

    auto_pause: bool
    created_at: str
    deleted_at: Optional[str] = None
    disk_mib: Optional[float] = None
    display_geometry: Optional[str] = None
    env_keys: list[str]
    golden_image: str
    idle_timeout_minutes: Optional[float] = None
    image_kind: str  # one of: terminal, desktop (unknown values possible)
    image_tag: Optional[str] = None
    last_active_at: Optional[str] = None
    memory_mib: Optional[float] = None
    name: str
    organization_id: str
    owner_user_id: Optional[str] = None
    paused_reason: Optional[str] = None  # one of: user, idle, max_runtime, suspended, abuse, credit_exhausted, budget (unknown values possible)
    running_since: Optional[str] = None
    sandbox_id: str
    size: Optional[str] = None  # one of: small, medium, large (unknown values possible)
    source: MachineSource
    source_snapshot_id: Optional[str] = None
    status: str  # one of: creating, running, paused, stopped, error (unknown values possible)
    status_reason: Optional[str] = None
    template_code: Optional[str] = None
    updated_at: str
    vcpu_count: Optional[float] = None
    workspace: str  # one of: persistent, ephemeral (unknown values possible)
    workspace_requested_size_mib: Optional[float] = None
    workspace_size_mib: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MachineDetail:
        return cls(
            auto_pause=data.get("autoPause"),
            created_at=data.get("createdAt"),
            deleted_at=data.get("deletedAt"),
            disk_mib=data.get("diskMib"),
            display_geometry=data.get("displayGeometry"),
            env_keys=data.get("envKeys"),
            golden_image=data.get("goldenImage"),
            idle_timeout_minutes=data.get("idleTimeoutMinutes"),
            image_kind=data.get("imageKind"),
            image_tag=data.get("imageTag"),
            last_active_at=data.get("lastActiveAt"),
            memory_mib=data.get("memoryMib"),
            name=data.get("name"),
            organization_id=data.get("organizationId"),
            owner_user_id=data.get("ownerUserId"),
            paused_reason=data.get("pausedReason"),
            running_since=data.get("runningSince"),
            sandbox_id=data.get("sandboxId"),
            size=data.get("size"),
            source=from_obj(MachineSource, data.get("source")),
            source_snapshot_id=data.get("sourceSnapshotId"),
            status=data.get("status"),
            status_reason=data.get("statusReason"),
            template_code=data.get("templateCode"),
            updated_at=data.get("updatedAt"),
            vcpu_count=data.get("vcpuCount"),
            workspace=data.get("workspace"),
            workspace_requested_size_mib=data.get("workspaceRequestedSizeMib"),
            workspace_size_mib=data.get("workspaceSizeMib"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["autoPause"] = to_json(self.auto_pause)
        out["createdAt"] = to_json(self.created_at)
        out["deletedAt"] = to_json(self.deleted_at)
        out["diskMib"] = to_json(self.disk_mib)
        out["displayGeometry"] = to_json(self.display_geometry)
        out["envKeys"] = to_json(self.env_keys)
        out["goldenImage"] = to_json(self.golden_image)
        out["idleTimeoutMinutes"] = to_json(self.idle_timeout_minutes)
        out["imageKind"] = to_json(self.image_kind)
        out["imageTag"] = to_json(self.image_tag)
        out["lastActiveAt"] = to_json(self.last_active_at)
        out["memoryMib"] = to_json(self.memory_mib)
        out["name"] = to_json(self.name)
        out["organizationId"] = to_json(self.organization_id)
        out["ownerUserId"] = to_json(self.owner_user_id)
        out["pausedReason"] = to_json(self.paused_reason)
        out["runningSince"] = to_json(self.running_since)
        out["sandboxId"] = to_json(self.sandbox_id)
        out["size"] = to_json(self.size)
        out["source"] = to_json(self.source)
        out["sourceSnapshotId"] = to_json(self.source_snapshot_id)
        out["status"] = to_json(self.status)
        out["statusReason"] = to_json(self.status_reason)
        out["templateCode"] = to_json(self.template_code)
        out["updatedAt"] = to_json(self.updated_at)
        out["vcpuCount"] = to_json(self.vcpu_count)
        out["workspace"] = to_json(self.workspace)
        out["workspaceRequestedSizeMib"] = to_json(self.workspace_requested_size_mib)
        out["workspaceSizeMib"] = to_json(self.workspace_size_mib)
        return out


@dataclass(frozen=True, kw_only=True)
class MachineQuota:
    """Schema MachineQuota (#/components/schemas/MachineQuota)."""

    limit: float
    organization_used: float
    scope: str  # one of: organization, owner (unknown values possible)
    used: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MachineQuota:
        return cls(
            limit=data.get("limit"),
            organization_used=data.get("organizationUsed"),
            scope=data.get("scope"),
            used=data.get("used"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["limit"] = to_json(self.limit)
        out["organizationUsed"] = to_json(self.organization_used)
        out["scope"] = to_json(self.scope)
        out["used"] = to_json(self.used)
        return out


@dataclass(frozen=True, kw_only=True)
class MachineService:
    """Schema MachineService (#/components/schemas/MachineService)."""

    command: Optional[str] = None
    created_at: str
    cwd: str
    enabled: bool
    last_error: Optional[str] = None
    last_exit_code: Optional[float] = None
    last_exit_signal: Optional[str] = None
    name: str
    observed_at: Optional[str] = None
    pid: Optional[float] = None
    restart: str  # one of: always, on-failure (unknown values possible)
    restarts: float
    state: str  # one of: pending, starting, running, backoff, crashloop, stopped, failed, unsupported (unknown values possible)
    state_since: Optional[str] = None
    updated_at: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MachineService:
        return cls(
            command=data.get("command"),
            created_at=data.get("createdAt"),
            cwd=data.get("cwd"),
            enabled=data.get("enabled"),
            last_error=data.get("lastError"),
            last_exit_code=data.get("lastExitCode"),
            last_exit_signal=data.get("lastExitSignal"),
            name=data.get("name"),
            observed_at=data.get("observedAt"),
            pid=data.get("pid"),
            restart=data.get("restart"),
            restarts=data.get("restarts"),
            state=data.get("state"),
            state_since=data.get("stateSince"),
            updated_at=data.get("updatedAt"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["command"] = to_json(self.command)
        out["createdAt"] = to_json(self.created_at)
        out["cwd"] = to_json(self.cwd)
        out["enabled"] = to_json(self.enabled)
        out["lastError"] = to_json(self.last_error)
        out["lastExitCode"] = to_json(self.last_exit_code)
        out["lastExitSignal"] = to_json(self.last_exit_signal)
        out["name"] = to_json(self.name)
        out["observedAt"] = to_json(self.observed_at)
        out["pid"] = to_json(self.pid)
        out["restart"] = to_json(self.restart)
        out["restarts"] = to_json(self.restarts)
        out["state"] = to_json(self.state)
        out["stateSince"] = to_json(self.state_since)
        out["updatedAt"] = to_json(self.updated_at)
        return out


@dataclass(frozen=True, kw_only=True)
class MachineServiceLogs:
    """Schema MachineServiceLogs (#/components/schemas/MachineServiceLogs)."""

    bytes: float
    name: str
    output: str
    truncated: bool

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MachineServiceLogs:
        return cls(
            bytes=data.get("bytes"),
            name=data.get("name"),
            output=data.get("output"),
            truncated=data.get("truncated"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["bytes"] = to_json(self.bytes)
        out["name"] = to_json(self.name)
        out["output"] = to_json(self.output)
        out["truncated"] = to_json(self.truncated)
        return out


@dataclass(frozen=True, kw_only=True)
class MachineSource:
    """Schema MachineSource (#/components/schemas/MachineSource)."""

    label: str
    ref: str
    type: str  # one of: template, snapshot, image (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MachineSource:
        return cls(
            label=data.get("label"),
            ref=data.get("ref"),
            type=data.get("type"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["label"] = to_json(self.label)
        out["ref"] = to_json(self.ref)
        out["type"] = to_json(self.type)
        return out


@dataclass(frozen=True, kw_only=True)
class MachineTool:
    """Schema MachineTool (#/components/schemas/MachineTool)."""

    error_code: Optional[str] = None
    id: str
    progress_pct: float
    state: str  # one of: pending, installing, ready, failed (unknown values possible)
    step: Optional[str] = None
    updated_at: str
    version: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MachineTool:
        return cls(
            error_code=data.get("errorCode"),
            id=data.get("id"),
            progress_pct=data.get("progressPct"),
            state=data.get("state"),
            step=data.get("step"),
            updated_at=data.get("updatedAt"),
            version=data.get("version"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["errorCode"] = to_json(self.error_code)
        out["id"] = to_json(self.id)
        out["progressPct"] = to_json(self.progress_pct)
        out["state"] = to_json(self.state)
        out["step"] = to_json(self.step)
        out["updatedAt"] = to_json(self.updated_at)
        out["version"] = to_json(self.version)
        return out


@dataclass(frozen=True, kw_only=True)
class MachineUsage:
    """Schema MachineUsage (#/components/schemas/MachineUsage)."""

    budget: Optional[Budget] = None
    current_run: Optional[MachineUsageRun] = None
    hourly_rate_kurus: float
    month_spent_kurus: float
    period_end: str
    period_start: str
    running_rate_kurus_per_hour: Optional[float] = None
    sandbox_id: str
    status: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MachineUsage:
        return cls(
            budget=from_obj(Budget, data.get("budget")),
            current_run=from_obj(MachineUsageRun, data.get("currentRun")),
            hourly_rate_kurus=data.get("hourlyRateKurus"),
            month_spent_kurus=data.get("monthSpentKurus"),
            period_end=data.get("periodEnd"),
            period_start=data.get("periodStart"),
            running_rate_kurus_per_hour=data.get("runningRateKurusPerHour"),
            sandbox_id=data.get("sandboxId"),
            status=data.get("status"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["budget"] = to_json(self.budget)
        out["currentRun"] = to_json(self.current_run)
        out["hourlyRateKurus"] = to_json(self.hourly_rate_kurus)
        out["monthSpentKurus"] = to_json(self.month_spent_kurus)
        out["periodEnd"] = to_json(self.period_end)
        out["periodStart"] = to_json(self.period_start)
        out["runningRateKurusPerHour"] = to_json(self.running_rate_kurus_per_hour)
        out["sandboxId"] = to_json(self.sandbox_id)
        out["status"] = to_json(self.status)
        return out


@dataclass(frozen=True, kw_only=True)
class MachineUsageRun:
    """Schema MachineUsageRun (#/components/schemas/MachineUsageRun)."""

    cost_kurus: float
    minutes: float
    started_at: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MachineUsageRun:
        return cls(
            cost_kurus=data.get("costKurus"),
            minutes=data.get("minutes"),
            started_at=data.get("startedAt"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["costKurus"] = to_json(self.cost_kurus)
        out["minutes"] = to_json(self.minutes)
        out["startedAt"] = to_json(self.started_at)
        return out


@dataclass(frozen=True, kw_only=True)
class MeApiKey:
    """Schema MeApiKey (#/components/schemas/MeApiKey)."""

    id: str
    name: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeApiKey:
        return cls(
            id=data.get("id"),
            name=data.get("name"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["id"] = to_json(self.id)
        out["name"] = to_json(self.name)
        return out


@dataclass(frozen=True, kw_only=True)
class MeAuth:
    """Schema MeAuth (#/components/schemas/MeAuth)."""

    api_key: Optional[MeApiKey] = None
    type: str  # one of: session, api_key (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeAuth:
        return cls(
            api_key=from_obj(MeApiKey, data.get("apiKey")),
            type=data.get("type"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.api_key is not None:
            out["apiKey"] = to_json(self.api_key)
        out["type"] = to_json(self.type)
        return out


@dataclass(frozen=True, kw_only=True)
class MeBetaInvites:
    """Schema MeBetaInvites (#/components/schemas/MeBetaInvites)."""

    enabled: bool
    total: float
    used: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeBetaInvites:
        return cls(
            enabled=data.get("enabled"),
            total=data.get("total"),
            used=data.get("used"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["enabled"] = to_json(self.enabled)
        out["total"] = to_json(self.total)
        out["used"] = to_json(self.used)
        return out


@dataclass(frozen=True, kw_only=True)
class MeConsent:
    """Schema MeConsent (#/components/schemas/MeConsent)."""

    accepted_at: Optional[str] = None
    changed: MeConsentChanged
    current: MeConsentCurrent
    kvkk_notice_version: Optional[str] = None
    required: bool
    terms_version: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeConsent:
        return cls(
            accepted_at=data.get("acceptedAt"),
            changed=from_obj(MeConsentChanged, data.get("changed")),
            current=from_obj(MeConsentCurrent, data.get("current")),
            kvkk_notice_version=data.get("kvkkNoticeVersion"),
            required=data.get("required"),
            terms_version=data.get("termsVersion"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["acceptedAt"] = to_json(self.accepted_at)
        out["changed"] = to_json(self.changed)
        out["current"] = to_json(self.current)
        out["kvkkNoticeVersion"] = to_json(self.kvkk_notice_version)
        out["required"] = to_json(self.required)
        out["termsVersion"] = to_json(self.terms_version)
        return out


@dataclass(frozen=True, kw_only=True)
class MeConsentChanged:
    """Schema MeConsentChanged (#/components/schemas/MeConsentChanged)."""

    kvkk_notice: bool
    terms: bool

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeConsentChanged:
        return cls(
            kvkk_notice=data.get("kvkkNotice"),
            terms=data.get("terms"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["kvkkNotice"] = to_json(self.kvkk_notice)
        out["terms"] = to_json(self.terms)
        return out


@dataclass(frozen=True, kw_only=True)
class MeConsentCurrent:
    """Schema MeConsentCurrent (#/components/schemas/MeConsentCurrent)."""

    kvkk_notice_version: str
    terms_version: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeConsentCurrent:
        return cls(
            kvkk_notice_version=data.get("kvkkNoticeVersion"),
            terms_version=data.get("termsVersion"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["kvkkNoticeVersion"] = to_json(self.kvkk_notice_version)
        out["termsVersion"] = to_json(self.terms_version)
        return out


@dataclass(frozen=True, kw_only=True)
class MeCredit:
    """Schema MeCredit (#/components/schemas/MeCredit)."""

    balance_kurus: float
    enforced: bool
    state: str  # one of: ok, low, exhausted (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeCredit:
        return cls(
            balance_kurus=data.get("balanceKurus"),
            enforced=data.get("enforced"),
            state=data.get("state"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["balanceKurus"] = to_json(self.balance_kurus)
        out["enforced"] = to_json(self.enforced)
        out["state"] = to_json(self.state)
        return out


@dataclass(frozen=True, kw_only=True)
class MeFeatures:
    """Schema MeFeatures (#/components/schemas/MeFeatures)."""

    agent_runs: bool

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeFeatures:
        return cls(
            agent_runs=data.get("agentRuns"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["agentRuns"] = to_json(self.agent_runs)
        return out


@dataclass(frozen=True, kw_only=True)
class MeMachineSize:
    """Schema MeMachineSize (#/components/schemas/MeMachineSize)."""

    allowed: bool
    disk_gib: float
    memory_gib: float
    size: str  # one of: small, medium, large (unknown values possible)
    vcpu: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeMachineSize:
        return cls(
            allowed=data.get("allowed"),
            disk_gib=data.get("diskGib"),
            memory_gib=data.get("memoryGib"),
            size=data.get("size"),
            vcpu=data.get("vcpu"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["allowed"] = to_json(self.allowed)
        out["diskGib"] = to_json(self.disk_gib)
        out["memoryGib"] = to_json(self.memory_gib)
        out["size"] = to_json(self.size)
        out["vcpu"] = to_json(self.vcpu)
        return out


@dataclass(frozen=True, kw_only=True)
class MeMembership:
    """Schema MeMembership (#/components/schemas/MeMembership)."""

    role: str  # one of: owner, admin, member (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeMembership:
        return cls(
            role=data.get("role"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["role"] = to_json(self.role)
        return out


@dataclass(frozen=True, kw_only=True)
class MeMembershipItem:
    """Schema MeMembershipItem (#/components/schemas/MeMembershipItem)."""

    is_personal: bool
    name: str
    organization_id: str
    role: str  # one of: owner, admin, member (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeMembershipItem:
        return cls(
            is_personal=data.get("isPersonal"),
            name=data.get("name"),
            organization_id=data.get("organizationId"),
            role=data.get("role"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["isPersonal"] = to_json(self.is_personal)
        out["name"] = to_json(self.name)
        out["organizationId"] = to_json(self.organization_id)
        out["role"] = to_json(self.role)
        return out


@dataclass(frozen=True, kw_only=True)
class MeOrganization:
    """Schema MeOrganization (#/components/schemas/MeOrganization)."""

    deletion_kind: Optional[str] = None  # one of: standalone, account (unknown values possible)
    deletion_scheduled_at: Optional[str] = None
    id: str
    is_personal: bool
    name: str
    slug: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeOrganization:
        return cls(
            deletion_kind=data.get("deletionKind"),
            deletion_scheduled_at=data.get("deletionScheduledAt"),
            id=data.get("id"),
            is_personal=data.get("isPersonal"),
            name=data.get("name"),
            slug=data.get("slug"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["deletionKind"] = to_json(self.deletion_kind)
        out["deletionScheduledAt"] = to_json(self.deletion_scheduled_at)
        out["id"] = to_json(self.id)
        out["isPersonal"] = to_json(self.is_personal)
        out["name"] = to_json(self.name)
        out["slug"] = to_json(self.slug)
        return out


@dataclass(frozen=True, kw_only=True)
class MePackage:
    """Schema MePackage (#/components/schemas/MePackage)."""

    code: str
    name: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MePackage:
        return cls(
            code=data.get("code"),
            name=data.get("name"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["code"] = to_json(self.code)
        out["name"] = to_json(self.name)
        return out


@dataclass(frozen=True, kw_only=True)
class MePlan:
    """Schema MePlan (#/components/schemas/MePlan)."""

    code: str
    expires_at: Optional[str] = None
    limits: PlanLimits
    machine_sizes: list[MeMachineSize]
    name: str
    package: Optional[MePackage] = None
    source: str  # one of: free_default, subscription (unknown values possible)
    tier: str  # one of: free, pro (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MePlan:
        return cls(
            code=data.get("code"),
            expires_at=data.get("expiresAt"),
            limits=from_obj(PlanLimits, data.get("limits")),
            machine_sizes=from_list(MeMachineSize, data.get("machineSizes")),
            name=data.get("name"),
            package=from_obj(MePackage, data.get("package")),
            source=data.get("source"),
            tier=data.get("tier"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["code"] = to_json(self.code)
        out["expiresAt"] = to_json(self.expires_at)
        out["limits"] = to_json(self.limits)
        out["machineSizes"] = to_json(self.machine_sizes)
        out["name"] = to_json(self.name)
        out["package"] = to_json(self.package)
        out["source"] = to_json(self.source)
        out["tier"] = to_json(self.tier)
        return out


@dataclass(frozen=True, kw_only=True)
class MeResponse:
    """Schema MeResponse (#/components/schemas/MeResponse)."""

    auth: MeAuth
    beta_invites: MeBetaInvites
    consent_required: bool
    credit: Optional[MeCredit] = None
    features: MeFeatures
    membership: MeMembership
    memberships: list[MeMembershipItem]
    organization: MeOrganization
    plan: MePlan
    platform_operator: bool
    user: MeUser

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeResponse:
        return cls(
            auth=from_obj(MeAuth, data.get("auth")),
            beta_invites=from_obj(MeBetaInvites, data.get("betaInvites")),
            consent_required=data.get("consentRequired"),
            credit=from_obj(MeCredit, data.get("credit")),
            features=from_obj(MeFeatures, data.get("features")),
            membership=from_obj(MeMembership, data.get("membership")),
            memberships=from_list(MeMembershipItem, data.get("memberships")),
            organization=from_obj(MeOrganization, data.get("organization")),
            plan=from_obj(MePlan, data.get("plan")),
            platform_operator=data.get("platformOperator"),
            user=from_obj(MeUser, data.get("user")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["auth"] = to_json(self.auth)
        out["betaInvites"] = to_json(self.beta_invites)
        out["consentRequired"] = to_json(self.consent_required)
        out["credit"] = to_json(self.credit)
        out["features"] = to_json(self.features)
        out["membership"] = to_json(self.membership)
        out["memberships"] = to_json(self.memberships)
        out["organization"] = to_json(self.organization)
        out["plan"] = to_json(self.plan)
        out["platformOperator"] = to_json(self.platform_operator)
        out["user"] = to_json(self.user)
        return out


@dataclass(frozen=True, kw_only=True)
class MeUser:
    """Schema MeUser (#/components/schemas/MeUser)."""

    consent: MeConsent
    created_at: str
    email: str
    email_verified: bool
    id: str
    locale: str  # one of: tr, en (unknown values possible)
    name: str
    notify_usage_emails: bool
    pending_email: Optional[str] = None
    pending_email_expires_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeUser:
        return cls(
            consent=from_obj(MeConsent, data.get("consent")),
            created_at=data.get("createdAt"),
            email=data.get("email"),
            email_verified=data.get("emailVerified"),
            id=data.get("id"),
            locale=data.get("locale"),
            name=data.get("name"),
            notify_usage_emails=data.get("notifyUsageEmails"),
            pending_email=data.get("pendingEmail"),
            pending_email_expires_at=data.get("pendingEmailExpiresAt"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["consent"] = to_json(self.consent)
        out["createdAt"] = to_json(self.created_at)
        out["email"] = to_json(self.email)
        out["emailVerified"] = to_json(self.email_verified)
        out["id"] = to_json(self.id)
        out["locale"] = to_json(self.locale)
        out["name"] = to_json(self.name)
        out["notifyUsageEmails"] = to_json(self.notify_usage_emails)
        out["pendingEmail"] = to_json(self.pending_email)
        out["pendingEmailExpiresAt"] = to_json(self.pending_email_expires_at)
        return out


@dataclass(frozen=True, kw_only=True)
class Pagination:
    """Schema Pagination (#/components/schemas/Pagination)."""

    limit: float
    page: float
    total: float
    total_pages: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Pagination:
        return cls(
            limit=data.get("limit"),
            page=data.get("page"),
            total=data.get("total"),
            total_pages=data.get("totalPages"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["limit"] = to_json(self.limit)
        out["page"] = to_json(self.page)
        out["total"] = to_json(self.total)
        out["totalPages"] = to_json(self.total_pages)
        return out


@dataclass(frozen=True, kw_only=True)
class PlanLimits:
    """Schema PlanLimits (#/components/schemas/PlanLimits)."""

    auto_pause_optional: bool
    desktop_allowed: bool
    idle_timeout_minutes: float
    max_exposed_ports: float
    max_members: float
    max_memory_mib: float
    max_run_minutes: Optional[float] = None
    max_sandboxes: float
    max_services_per_machine: float
    max_snapshots: float
    max_storage_mib: float
    max_terminal_sessions: float
    max_vcpu: float
    max_workspace_volume_mib: float  # one of: 20480, 51200, 102400 (unknown values possible)
    premium_templates: bool
    public_ports_allowed: bool

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> PlanLimits:
        return cls(
            auto_pause_optional=data.get("autoPauseOptional"),
            desktop_allowed=data.get("desktopAllowed"),
            idle_timeout_minutes=data.get("idleTimeoutMinutes"),
            max_exposed_ports=data.get("maxExposedPorts"),
            max_members=data.get("maxMembers"),
            max_memory_mib=data.get("maxMemoryMib"),
            max_run_minutes=data.get("maxRunMinutes"),
            max_sandboxes=data.get("maxSandboxes"),
            max_services_per_machine=data.get("maxServicesPerMachine"),
            max_snapshots=data.get("maxSnapshots"),
            max_storage_mib=data.get("maxStorageMib"),
            max_terminal_sessions=data.get("maxTerminalSessions"),
            max_vcpu=data.get("maxVcpu"),
            max_workspace_volume_mib=data.get("maxWorkspaceVolumeMib"),
            premium_templates=data.get("premiumTemplates"),
            public_ports_allowed=data.get("publicPortsAllowed"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["autoPauseOptional"] = to_json(self.auto_pause_optional)
        out["desktopAllowed"] = to_json(self.desktop_allowed)
        out["idleTimeoutMinutes"] = to_json(self.idle_timeout_minutes)
        out["maxExposedPorts"] = to_json(self.max_exposed_ports)
        out["maxMembers"] = to_json(self.max_members)
        out["maxMemoryMib"] = to_json(self.max_memory_mib)
        out["maxRunMinutes"] = to_json(self.max_run_minutes)
        out["maxSandboxes"] = to_json(self.max_sandboxes)
        out["maxServicesPerMachine"] = to_json(self.max_services_per_machine)
        out["maxSnapshots"] = to_json(self.max_snapshots)
        out["maxStorageMib"] = to_json(self.max_storage_mib)
        out["maxTerminalSessions"] = to_json(self.max_terminal_sessions)
        out["maxVcpu"] = to_json(self.max_vcpu)
        out["maxWorkspaceVolumeMib"] = to_json(self.max_workspace_volume_mib)
        out["premiumTemplates"] = to_json(self.premium_templates)
        out["publicPortsAllowed"] = to_json(self.public_ports_allowed)
        return out


@dataclass(frozen=True, kw_only=True)
class PreviewToken:
    """Schema PreviewToken (#/components/schemas/PreviewToken)."""

    expires_at: str
    jti: str
    token: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> PreviewToken:
        return cls(
            expires_at=data.get("expiresAt"),
            jti=data.get("jti"),
            token=data.get("token"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["expiresAt"] = to_json(self.expires_at)
        out["jti"] = to_json(self.jti)
        out["token"] = to_json(self.token)
        return out


@dataclass(frozen=True, kw_only=True)
class ReadFile:
    """Schema ReadFile (#/components/schemas/ReadFile)."""

    content: str
    path: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ReadFile:
        return cls(
            content=data.get("content"),
            path=data.get("path"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["content"] = to_json(self.content)
        out["path"] = to_json(self.path)
        return out


@dataclass(frozen=True, kw_only=True)
class ResponseMeta:
    """Schema ResponseMeta (#/components/schemas/ResponseMeta)."""

    timestamp: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ResponseMeta:
        return cls(
            timestamp=data.get("timestamp"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["timestamp"] = to_json(self.timestamp)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxEnvVarDto:
    """Schema SandboxEnvVarDto (#/components/schemas/SandboxEnvVarDto)."""

    key: str
    value: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxEnvVarDto:
        return cls(
            key=data.get("key"),
            value=data.get("value"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["key"] = to_json(self.key)
        out["value"] = to_json(self.value)
        return out


@dataclass(frozen=True, kw_only=True)
class Schedule:
    """Schema Schedule (#/components/schemas/Schedule)."""

    agent: Optional[ScheduleAgent] = None
    command: Optional[str] = None
    consecutive_failures: float
    created_at: str
    cron: str
    disabled_reason: Optional[str] = None
    enabled: bool
    id: str
    kind: str  # one of: command, agent (unknown values possible)
    last_run_at: Optional[str] = None
    last_status: Optional[str] = None  # one of: running, succeeded, failed, timed_out, skipped (unknown values possible)
    name: str
    next_run_at: Optional[str] = None
    sandbox_id: Optional[str] = None
    sandbox_name: Optional[str] = None
    timeout_minutes: float
    trigger_enabled: bool
    trigger_token_rotated_at: Optional[str] = None
    trigger_url: Optional[str] = None
    updated_at: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Schedule:
        return cls(
            agent=from_obj(ScheduleAgent, data.get("agent")),
            command=data.get("command"),
            consecutive_failures=data.get("consecutiveFailures"),
            created_at=data.get("createdAt"),
            cron=data.get("cron"),
            disabled_reason=data.get("disabledReason"),
            enabled=data.get("enabled"),
            id=data.get("id"),
            kind=data.get("kind"),
            last_run_at=data.get("lastRunAt"),
            last_status=data.get("lastStatus"),
            name=data.get("name"),
            next_run_at=data.get("nextRunAt"),
            sandbox_id=data.get("sandboxId"),
            sandbox_name=data.get("sandboxName"),
            timeout_minutes=data.get("timeoutMinutes"),
            trigger_enabled=data.get("triggerEnabled"),
            trigger_token_rotated_at=data.get("triggerTokenRotatedAt"),
            trigger_url=data.get("triggerUrl"),
            updated_at=data.get("updatedAt"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["agent"] = to_json(self.agent)
        out["command"] = to_json(self.command)
        out["consecutiveFailures"] = to_json(self.consecutive_failures)
        out["createdAt"] = to_json(self.created_at)
        out["cron"] = to_json(self.cron)
        out["disabledReason"] = to_json(self.disabled_reason)
        out["enabled"] = to_json(self.enabled)
        out["id"] = to_json(self.id)
        out["kind"] = to_json(self.kind)
        out["lastRunAt"] = to_json(self.last_run_at)
        out["lastStatus"] = to_json(self.last_status)
        out["name"] = to_json(self.name)
        out["nextRunAt"] = to_json(self.next_run_at)
        out["sandboxId"] = to_json(self.sandbox_id)
        out["sandboxName"] = to_json(self.sandbox_name)
        out["timeoutMinutes"] = to_json(self.timeout_minutes)
        out["triggerEnabled"] = to_json(self.trigger_enabled)
        out["triggerTokenRotatedAt"] = to_json(self.trigger_token_rotated_at)
        out["triggerUrl"] = to_json(self.trigger_url)
        out["updatedAt"] = to_json(self.updated_at)
        return out


@dataclass(frozen=True, kw_only=True)
class ScheduleAgent:
    """Schema ScheduleAgent (#/components/schemas/ScheduleAgent)."""

    agent: str  # one of: claude-code, codex, gemini-cli, aider, opencode (unknown values possible)
    branch: Optional[str] = None
    repo_url: str
    secrets: list[str]
    size: str  # one of: small, medium, large (unknown values possible)
    task: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ScheduleAgent:
        return cls(
            agent=data.get("agent"),
            branch=data.get("branch"),
            repo_url=data.get("repoUrl"),
            secrets=data.get("secrets"),
            size=data.get("size"),
            task=data.get("task"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["agent"] = to_json(self.agent)
        out["branch"] = to_json(self.branch)
        out["repoUrl"] = to_json(self.repo_url)
        out["secrets"] = to_json(self.secrets)
        out["size"] = to_json(self.size)
        out["task"] = to_json(self.task)
        return out


@dataclass(frozen=True, kw_only=True)
class ScheduleRun:
    """Schema ScheduleRun (#/components/schemas/ScheduleRun)."""

    agent_run_id: Optional[str] = None
    duration_ms: Optional[float] = None
    error_code: Optional[str] = None
    exit_code: Optional[float] = None
    finished_at: Optional[str] = None
    id: str
    output_tail: Optional[str] = None
    pr_url: Optional[str] = None
    schedule_id: str
    started_at: str
    status: str  # one of: running, succeeded, failed, timed_out, skipped (unknown values possible)
    trigger: str  # one of: cron, url, manual (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ScheduleRun:
        return cls(
            agent_run_id=data.get("agentRunId"),
            duration_ms=data.get("durationMs"),
            error_code=data.get("errorCode"),
            exit_code=data.get("exitCode"),
            finished_at=data.get("finishedAt"),
            id=data.get("id"),
            output_tail=data.get("outputTail"),
            pr_url=data.get("prUrl"),
            schedule_id=data.get("scheduleId"),
            started_at=data.get("startedAt"),
            status=data.get("status"),
            trigger=data.get("trigger"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["agentRunId"] = to_json(self.agent_run_id)
        out["durationMs"] = to_json(self.duration_ms)
        out["errorCode"] = to_json(self.error_code)
        out["exitCode"] = to_json(self.exit_code)
        out["finishedAt"] = to_json(self.finished_at)
        out["id"] = to_json(self.id)
        out["outputTail"] = to_json(self.output_tail)
        out["prUrl"] = to_json(self.pr_url)
        out["scheduleId"] = to_json(self.schedule_id)
        out["startedAt"] = to_json(self.started_at)
        out["status"] = to_json(self.status)
        out["trigger"] = to_json(self.trigger)
        return out


@dataclass(frozen=True, kw_only=True)
class Snapshot:
    """Schema Snapshot (#/components/schemas/Snapshot)."""

    created_at: str
    image_kind: str  # one of: terminal, desktop (unknown values possible)
    name: str
    ready_at: Optional[str] = None
    ref: str
    size_bytes: Optional[str] = None
    snapshot_id: str
    source_machine: SnapshotSourceMachine
    status: str  # one of: pending, creating, ready, failed (unknown values possible)
    status_reason: Optional[str] = None
    template_code: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Snapshot:
        return cls(
            created_at=data.get("createdAt"),
            image_kind=data.get("imageKind"),
            name=data.get("name"),
            ready_at=data.get("readyAt"),
            ref=data.get("ref"),
            size_bytes=data.get("sizeBytes"),
            snapshot_id=data.get("snapshotId"),
            source_machine=from_obj(SnapshotSourceMachine, data.get("sourceMachine")),
            status=data.get("status"),
            status_reason=data.get("statusReason"),
            template_code=data.get("templateCode"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["createdAt"] = to_json(self.created_at)
        out["imageKind"] = to_json(self.image_kind)
        out["name"] = to_json(self.name)
        out["readyAt"] = to_json(self.ready_at)
        out["ref"] = to_json(self.ref)
        out["sizeBytes"] = to_json(self.size_bytes)
        out["snapshotId"] = to_json(self.snapshot_id)
        out["sourceMachine"] = to_json(self.source_machine)
        out["status"] = to_json(self.status)
        out["statusReason"] = to_json(self.status_reason)
        out["templateCode"] = to_json(self.template_code)
        return out


@dataclass(frozen=True, kw_only=True)
class SnapshotFanout:
    """Schema SnapshotFanout (#/components/schemas/SnapshotFanout)."""

    created: list[Machine]
    estimate: SnapshotFanoutEstimate
    failed: list[SnapshotFanoutFailure]
    requested: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SnapshotFanout:
        return cls(
            created=from_list(Machine, data.get("created")),
            estimate=from_obj(SnapshotFanoutEstimate, data.get("estimate")),
            failed=from_list(SnapshotFanoutFailure, data.get("failed")),
            requested=data.get("requested"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["created"] = to_json(self.created)
        out["estimate"] = to_json(self.estimate)
        out["failed"] = to_json(self.failed)
        out["requested"] = to_json(self.requested)
        return out


@dataclass(frozen=True, kw_only=True)
class SnapshotFanoutEstimate:
    """Schema SnapshotFanoutEstimate (#/components/schemas/SnapshotFanoutEstimate)."""

    hourly_kurus_each: Optional[float] = None
    hourly_kurus_total: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SnapshotFanoutEstimate:
        return cls(
            hourly_kurus_each=data.get("hourlyKurusEach"),
            hourly_kurus_total=data.get("hourlyKurusTotal"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["hourlyKurusEach"] = to_json(self.hourly_kurus_each)
        out["hourlyKurusTotal"] = to_json(self.hourly_kurus_total)
        return out


@dataclass(frozen=True, kw_only=True)
class SnapshotFanoutFailure:
    """Schema SnapshotFanoutFailure (#/components/schemas/SnapshotFanoutFailure)."""

    code: str
    index: float
    name: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SnapshotFanoutFailure:
        return cls(
            code=data.get("code"),
            index=data.get("index"),
            name=data.get("name"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["code"] = to_json(self.code)
        out["index"] = to_json(self.index)
        out["name"] = to_json(self.name)
        return out


@dataclass(frozen=True, kw_only=True)
class SnapshotSourceMachine:
    """Schema SnapshotSourceMachine (#/components/schemas/SnapshotSourceMachine)."""

    name: str
    sandbox_id: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SnapshotSourceMachine:
        return cls(
            name=data.get("name"),
            sandbox_id=data.get("sandboxId"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["name"] = to_json(self.name)
        out["sandboxId"] = to_json(self.sandbox_id)
        return out


@dataclass(frozen=True, kw_only=True)
class Template:
    """Schema Template (#/components/schemas/Template)."""

    code: str
    description: str
    image_kind: str  # one of: terminal, desktop (unknown values possible)
    is_default: bool
    locked: bool
    name: str
    premium: bool
    ref: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Template:
        return cls(
            code=data.get("code"),
            description=data.get("description"),
            image_kind=data.get("imageKind"),
            is_default=data.get("isDefault"),
            locked=data.get("locked"),
            name=data.get("name"),
            premium=data.get("premium"),
            ref=data.get("ref"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["code"] = to_json(self.code)
        out["description"] = to_json(self.description)
        out["imageKind"] = to_json(self.image_kind)
        out["isDefault"] = to_json(self.is_default)
        out["locked"] = to_json(self.locked)
        out["name"] = to_json(self.name)
        out["premium"] = to_json(self.premium)
        out["ref"] = to_json(self.ref)
        return out


@dataclass(frozen=True, kw_only=True)
class TerminalSession:
    """Schema TerminalSession (#/components/schemas/TerminalSession)."""

    api_key_id: Optional[str] = None
    bytes_in: float
    bytes_out: float
    client_kind: str  # one of: cli, web, sdk (unknown values possible)
    command: Optional[str] = None
    created_at: str
    end_reason: Optional[str] = None  # one of: exit, idle_detach, max_duration, revoked, machine_stopped, error (unknown values possible)
    ended_at: Optional[str] = None
    exit_code: Optional[float] = None
    exit_signal: Optional[str] = None
    id: str
    last_activity_at: Optional[str] = None
    last_attached_at: Optional[str] = None
    sandbox_id: str
    started_at: Optional[str] = None
    status: str  # one of: pending, active, detached, ended (unknown values possible)
    user_id: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> TerminalSession:
        return cls(
            api_key_id=data.get("apiKeyId"),
            bytes_in=data.get("bytesIn"),
            bytes_out=data.get("bytesOut"),
            client_kind=data.get("clientKind"),
            command=data.get("command"),
            created_at=data.get("createdAt"),
            end_reason=data.get("endReason"),
            ended_at=data.get("endedAt"),
            exit_code=data.get("exitCode"),
            exit_signal=data.get("exitSignal"),
            id=data.get("id"),
            last_activity_at=data.get("lastActivityAt"),
            last_attached_at=data.get("lastAttachedAt"),
            sandbox_id=data.get("sandboxId"),
            started_at=data.get("startedAt"),
            status=data.get("status"),
            user_id=data.get("userId"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["apiKeyId"] = to_json(self.api_key_id)
        out["bytesIn"] = to_json(self.bytes_in)
        out["bytesOut"] = to_json(self.bytes_out)
        out["clientKind"] = to_json(self.client_kind)
        out["command"] = to_json(self.command)
        out["createdAt"] = to_json(self.created_at)
        out["endReason"] = to_json(self.end_reason)
        out["endedAt"] = to_json(self.ended_at)
        out["exitCode"] = to_json(self.exit_code)
        out["exitSignal"] = to_json(self.exit_signal)
        out["id"] = to_json(self.id)
        out["lastActivityAt"] = to_json(self.last_activity_at)
        out["lastAttachedAt"] = to_json(self.last_attached_at)
        out["sandboxId"] = to_json(self.sandbox_id)
        out["startedAt"] = to_json(self.started_at)
        out["status"] = to_json(self.status)
        out["userId"] = to_json(self.user_id)
        return out


@dataclass(frozen=True, kw_only=True)
class TerminalTicket:
    """Schema TerminalTicket (#/components/schemas/TerminalTicket)."""

    expires_in: float
    resume: bool
    session_id: str
    status: str  # one of: running, waking (unknown values possible)
    ticket: str
    ws_url: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> TerminalTicket:
        return cls(
            expires_in=data.get("expiresIn"),
            resume=data.get("resume"),
            session_id=data.get("sessionId"),
            status=data.get("status"),
            ticket=data.get("ticket"),
            ws_url=data.get("wsUrl"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["expiresIn"] = to_json(self.expires_in)
        out["resume"] = to_json(self.resume)
        out["sessionId"] = to_json(self.session_id)
        out["status"] = to_json(self.status)
        out["ticket"] = to_json(self.ticket)
        out["wsUrl"] = to_json(self.ws_url)
        return out


@dataclass(frozen=True, kw_only=True)
class TriggerToken:
    """Schema TriggerToken (#/components/schemas/TriggerToken)."""

    rotated_at: str
    token: str
    trigger_url: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> TriggerToken:
        return cls(
            rotated_at=data.get("rotatedAt"),
            token=data.get("token"),
            trigger_url=data.get("triggerUrl"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["rotatedAt"] = to_json(self.rotated_at)
        out["token"] = to_json(self.token)
        out["triggerUrl"] = to_json(self.trigger_url)
        return out


@dataclass(frozen=True, kw_only=True)
class UpdateBudgetDto:
    """Schema UpdateBudgetDto (#/components/schemas/UpdateBudgetDto)."""

    action: Optional[str] = None  # one of: warn, pause (unknown values possible)
    limit_kurus: Optional[float] = None
    warn_percent: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UpdateBudgetDto:
        return cls(
            action=data.get("action"),
            limit_kurus=data.get("limitKurus"),
            warn_percent=data.get("warnPercent"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.action is not None:
            out["action"] = to_json(self.action)
        if self.limit_kurus is not None:
            out["limitKurus"] = to_json(self.limit_kurus)
        if self.warn_percent is not None:
            out["warnPercent"] = to_json(self.warn_percent)
        return out


@dataclass(frozen=True, kw_only=True)
class UpdateMachineServiceDto:
    """Schema UpdateMachineServiceDto (#/components/schemas/UpdateMachineServiceDto)."""

    command: Optional[str] = None
    cwd: Optional[str] = None
    restart: Optional[str] = None  # one of: always, on-failure (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UpdateMachineServiceDto:
        return cls(
            command=data.get("command"),
            cwd=data.get("cwd"),
            restart=data.get("restart"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.command is not None:
            out["command"] = to_json(self.command)
        if self.cwd is not None:
            out["cwd"] = to_json(self.cwd)
        if self.restart is not None:
            out["restart"] = to_json(self.restart)
        return out


@dataclass(frozen=True, kw_only=True)
class UpdateSandboxSettingsDto:
    """Schema UpdateSandboxSettingsDto (#/components/schemas/UpdateSandboxSettingsDto)."""

    auto_pause: Optional[bool] = None
    idle_timeout_minutes: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UpdateSandboxSettingsDto:
        return cls(
            auto_pause=data.get("autoPause"),
            idle_timeout_minutes=data.get("idleTimeoutMinutes"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.auto_pause is not None:
            out["autoPause"] = to_json(self.auto_pause)
        if self.idle_timeout_minutes is not None:
            out["idleTimeoutMinutes"] = to_json(self.idle_timeout_minutes)
        return out


@dataclass(frozen=True, kw_only=True)
class UpdateScheduleDto:
    """Schema UpdateScheduleDto (#/components/schemas/UpdateScheduleDto)."""

    agent: Optional[str] = None  # one of: claude-code, codex, gemini-cli, aider, opencode (unknown values possible)
    branch: Optional[str] = None
    command: Optional[str] = None
    cron: Optional[str] = None
    enabled: Optional[bool] = None
    name: Optional[str] = None
    repo_url: Optional[str] = None
    secrets: Optional[list[str]] = None
    size: Optional[str] = None  # one of: small, medium, large (unknown values possible)
    task: Optional[str] = None
    timeout_minutes: Optional[float] = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UpdateScheduleDto:
        return cls(
            agent=data.get("agent"),
            branch=data.get("branch"),
            command=data.get("command"),
            cron=data.get("cron"),
            enabled=data.get("enabled"),
            name=data.get("name"),
            repo_url=data.get("repoUrl"),
            secrets=data.get("secrets"),
            size=data.get("size"),
            task=data.get("task"),
            timeout_minutes=data.get("timeoutMinutes"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if self.agent is not None:
            out["agent"] = to_json(self.agent)
        if self.branch is not None:
            out["branch"] = to_json(self.branch)
        if self.command is not None:
            out["command"] = to_json(self.command)
        if self.cron is not None:
            out["cron"] = to_json(self.cron)
        if self.enabled is not None:
            out["enabled"] = to_json(self.enabled)
        if self.name is not None:
            out["name"] = to_json(self.name)
        if self.repo_url is not None:
            out["repoUrl"] = to_json(self.repo_url)
        if self.secrets is not None:
            out["secrets"] = to_json(self.secrets)
        if self.size is not None:
            out["size"] = to_json(self.size)
        if self.task is not None:
            out["task"] = to_json(self.task)
        if self.timeout_minutes is not None:
            out["timeoutMinutes"] = to_json(self.timeout_minutes)
        return out


@dataclass(frozen=True, kw_only=True)
class UpdateWorkspaceSizeDto:
    """Schema UpdateWorkspaceSizeDto (#/components/schemas/UpdateWorkspaceSizeDto)."""

    size_gib: float  # one of: 20, 50, 100 (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UpdateWorkspaceSizeDto:
        return cls(
            size_gib=data.get("sizeGib"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["sizeGib"] = to_json(self.size_gib)
        return out


@dataclass(frozen=True, kw_only=True)
class UsageDay:
    """Schema UsageDay (#/components/schemas/UsageDay)."""

    date: str
    hours: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageDay:
        return cls(
            date=data.get("date"),
            hours=data.get("hours"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["date"] = to_json(self.date)
        out["hours"] = to_json(self.hours)
        return out


@dataclass(frozen=True, kw_only=True)
class UsageDisk:
    """Schema UsageDisk (#/components/schemas/UsageDisk)."""

    machine_count: float
    snapshot_bytes: str
    total_gib: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageDisk:
        return cls(
            machine_count=data.get("machineCount"),
            snapshot_bytes=data.get("snapshotBytes"),
            total_gib=data.get("totalGib"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["machineCount"] = to_json(self.machine_count)
        out["snapshotBytes"] = to_json(self.snapshot_bytes)
        out["totalGib"] = to_json(self.total_gib)
        return out


@dataclass(frozen=True, kw_only=True)
class UsageLimit:
    """Schema UsageLimit (#/components/schemas/UsageLimit)."""

    enforced: bool
    key: str  # one of: machines, snapshots, members, maxRunMinutes, exposedPorts, terminalSessions (unknown values possible)
    limit: Optional[float] = None
    percent: Optional[float] = None
    scope: str  # one of: organization, machine, user (unknown values possible)
    state: str  # one of: ok, warning, exceeded (unknown values possible)
    unit: str  # one of: count, vcpu, mib, minutes, boolean (unknown values possible)
    used: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageLimit:
        return cls(
            enforced=data.get("enforced"),
            key=data.get("key"),
            limit=data.get("limit"),
            percent=data.get("percent"),
            scope=data.get("scope"),
            state=data.get("state"),
            unit=data.get("unit"),
            used=data.get("used"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["enforced"] = to_json(self.enforced)
        out["key"] = to_json(self.key)
        out["limit"] = to_json(self.limit)
        out["percent"] = to_json(self.percent)
        out["scope"] = to_json(self.scope)
        out["state"] = to_json(self.state)
        out["unit"] = to_json(self.unit)
        out["used"] = to_json(self.used)
        return out


@dataclass(frozen=True, kw_only=True)
class UsageMachine:
    """Schema UsageMachine (#/components/schemas/UsageMachine)."""

    deleted: bool
    hours: float
    last_run_at: Optional[str] = None
    memory_mib: float
    name: str
    sandbox_id: str
    vcpu_count: float
    vcpu_hours: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageMachine:
        return cls(
            deleted=data.get("deleted"),
            hours=data.get("hours"),
            last_run_at=data.get("lastRunAt"),
            memory_mib=data.get("memoryMib"),
            name=data.get("name"),
            sandbox_id=data.get("sandboxId"),
            vcpu_count=data.get("vcpuCount"),
            vcpu_hours=data.get("vcpuHours"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["deleted"] = to_json(self.deleted)
        out["hours"] = to_json(self.hours)
        out["lastRunAt"] = to_json(self.last_run_at)
        out["memoryMib"] = to_json(self.memory_mib)
        out["name"] = to_json(self.name)
        out["sandboxId"] = to_json(self.sandbox_id)
        out["vcpuCount"] = to_json(self.vcpu_count)
        out["vcpuHours"] = to_json(self.vcpu_hours)
        return out


@dataclass(frozen=True, kw_only=True)
class UsageQuota:
    """Schema UsageQuota (#/components/schemas/UsageQuota)."""

    limit: float
    organization_used: float
    scope: str  # one of: organization, owner (unknown values possible)
    used: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageQuota:
        return cls(
            limit=data.get("limit"),
            organization_used=data.get("organizationUsed"),
            scope=data.get("scope"),
            used=data.get("used"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["limit"] = to_json(self.limit)
        out["organizationUsed"] = to_json(self.organization_used)
        out["scope"] = to_json(self.scope)
        out["used"] = to_json(self.used)
        return out


@dataclass(frozen=True, kw_only=True)
class UsageRange:
    """Schema UsageRange (#/components/schemas/UsageRange)."""

    from_: str
    key: str  # one of: 7d, 14d, 30d, period (unknown values possible)
    to: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageRange:
        return cls(
            from_=data.get("from"),
            key=data.get("key"),
            to=data.get("to"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["from"] = to_json(self.from_)
        out["key"] = to_json(self.key)
        out["to"] = to_json(self.to)
        return out


@dataclass(frozen=True, kw_only=True)
class UsageSummary:
    """Schema UsageSummary (#/components/schemas/UsageSummary)."""

    billable: bool
    daily: list[UsageDay]
    disk: UsageDisk
    generated_at: str
    limits: list[UsageLimit]
    machine_hours: float
    machines: list[UsageMachine]
    payments_enabled: bool
    quota: UsageQuota
    range: UsageRange
    vcpu_hours: float

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageSummary:
        return cls(
            billable=data.get("billable"),
            daily=from_list(UsageDay, data.get("daily")),
            disk=from_obj(UsageDisk, data.get("disk")),
            generated_at=data.get("generatedAt"),
            limits=from_list(UsageLimit, data.get("limits")),
            machine_hours=data.get("machineHours"),
            machines=from_list(UsageMachine, data.get("machines")),
            payments_enabled=data.get("paymentsEnabled"),
            quota=from_obj(UsageQuota, data.get("quota")),
            range=from_obj(UsageRange, data.get("range")),
            vcpu_hours=data.get("vcpuHours"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["billable"] = to_json(self.billable)
        out["daily"] = to_json(self.daily)
        out["disk"] = to_json(self.disk)
        out["generatedAt"] = to_json(self.generated_at)
        out["limits"] = to_json(self.limits)
        out["machineHours"] = to_json(self.machine_hours)
        out["machines"] = to_json(self.machines)
        out["paymentsEnabled"] = to_json(self.payments_enabled)
        out["quota"] = to_json(self.quota)
        out["range"] = to_json(self.range)
        out["vcpuHours"] = to_json(self.vcpu_hours)
        return out


@dataclass(frozen=True, kw_only=True)
class WorkspaceSizeSchema:
    """Schema WorkspaceSizeSchema (#/components/schemas/WorkspaceSizeSchema)."""

    applies: str  # one of: now, next_start (unknown values possible)
    choices: list[float]
    exists: bool
    extra_price_per_gib_month_kurus: float
    grow_available: bool
    included_gib: float
    max_size_gib: Optional[float] = None
    pending_size_gib: Optional[float] = None
    size_gib: Optional[float] = None
    unavailable_reason: Optional[str] = None  # one of: host_agent, host_capacity, in_transition, lost (unknown values possible)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> WorkspaceSizeSchema:
        return cls(
            applies=data.get("applies"),
            choices=data.get("choices"),
            exists=data.get("exists"),
            extra_price_per_gib_month_kurus=data.get("extraPricePerGibMonthKurus"),
            grow_available=data.get("growAvailable"),
            included_gib=data.get("includedGib"),
            max_size_gib=data.get("maxSizeGib"),
            pending_size_gib=data.get("pendingSizeGib"),
            size_gib=data.get("sizeGib"),
            unavailable_reason=data.get("unavailableReason"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["applies"] = to_json(self.applies)
        out["choices"] = to_json(self.choices)
        out["exists"] = to_json(self.exists)
        out["extraPricePerGibMonthKurus"] = to_json(self.extra_price_per_gib_month_kurus)
        out["growAvailable"] = to_json(self.grow_available)
        out["includedGib"] = to_json(self.included_gib)
        out["maxSizeGib"] = to_json(self.max_size_gib)
        out["pendingSizeGib"] = to_json(self.pending_size_gib)
        out["sizeGib"] = to_json(self.size_gib)
        out["unavailableReason"] = to_json(self.unavailable_reason)
        return out


@dataclass(frozen=True, kw_only=True)
class WriteFile:
    """Schema WriteFile (#/components/schemas/WriteFile)."""

    bytes_written: float
    path: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> WriteFile:
        return cls(
            bytes_written=data.get("bytesWritten"),
            path=data.get("path"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["bytesWritten"] = to_json(self.bytes_written)
        out["path"] = to_json(self.path)
        return out


@dataclass(frozen=True, kw_only=True)
class WriteFileDto:
    """Schema WriteFileDto (#/components/schemas/WriteFileDto)."""

    content: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> WriteFileDto:
        return cls(
            content=data.get("content"),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["content"] = to_json(self.content)
        return out


@dataclass(frozen=True, kw_only=True)
class AgentsCancelRunResponse:
    """Response of agents.cancelRun (POST /v1/agent-runs/{id}/cancel)."""

    data: AgentRun
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AgentsCancelRunResponse:
        return cls(
            data=from_obj(AgentRun, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class AgentsCancelRunGroupResponse:
    """Response of agents.cancelRunGroup (POST /v1/agent-run-groups/{id}/cancel)."""

    data: AgentRunGroup
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AgentsCancelRunGroupResponse:
        return cls(
            data=from_obj(AgentRunGroup, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class AgentsCreateRunGroupResponse:
    """Response of agents.createRunGroup (POST /v1/agent-run-groups)."""

    data: AgentRunGroup
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AgentsCreateRunGroupResponse:
        return cls(
            data=from_obj(AgentRunGroup, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class AgentsGetRunResponse:
    """Response of agents.getRun (GET /v1/agent-runs/{id})."""

    data: AgentRun
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AgentsGetRunResponse:
        return cls(
            data=from_obj(AgentRun, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class AgentsGetRunGroupResponse:
    """Response of agents.getRunGroup (GET /v1/agent-run-groups/{id})."""

    data: AgentRunGroup
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AgentsGetRunGroupResponse:
        return cls(
            data=from_obj(AgentRunGroup, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class AgentsListRunGroupsResponse:
    """Response of agents.listRunGroups (GET /v1/agent-run-groups)."""

    data: list[AgentRunGroup]
    meta: ResponseMeta
    pagination: Pagination

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AgentsListRunGroupsResponse:
        return cls(
            data=from_list(AgentRunGroup, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
            pagination=from_obj(Pagination, data.get("pagination")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        out["pagination"] = to_json(self.pagination)
        return out


@dataclass(frozen=True, kw_only=True)
class AgentsListRunsResponse:
    """Response of agents.listRuns (GET /v1/agent-runs)."""

    data: list[AgentRun]
    meta: ResponseMeta
    pagination: Pagination

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AgentsListRunsResponse:
        return cls(
            data=from_list(AgentRun, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
            pagination=from_obj(Pagination, data.get("pagination")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        out["pagination"] = to_json(self.pagination)
        return out


@dataclass(frozen=True, kw_only=True)
class AgentsStartRunResponse:
    """Response of agents.startRun (POST /v1/agent-runs)."""

    data: AgentRun
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AgentsStartRunResponse:
        return cls(
            data=from_obj(AgentRun, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditsCreateBudgetResponse:
    """Response of credits.createBudget (POST /v1/credits/budgets)."""

    data: Budget
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditsCreateBudgetResponse:
        return cls(
            data=from_obj(Budget, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditsGetResponse:
    """Response of credits.get (GET /v1/credits)."""

    data: Credit
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditsGetResponse:
        return cls(
            data=from_obj(Credit, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditsLedgerResponse:
    """Response of credits.ledger (GET /v1/credits/ledger)."""

    data: CreditLedgerPage
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditsLedgerResponse:
        return cls(
            data=from_obj(CreditLedgerPage, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditsListBudgetsResponse:
    """Response of credits.listBudgets (GET /v1/credits/budgets)."""

    data: BudgetList
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditsListBudgetsResponse:
        return cls(
            data=from_obj(BudgetList, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditsPackagesResponse:
    """Response of credits.packages (GET /v1/credits/packages)."""

    data: list[CreditPackage]
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditsPackagesResponse:
        return cls(
            data=from_list(CreditPackage, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditsUpdateBudgetResponse:
    """Response of credits.updateBudget (PATCH /v1/credits/budgets/{id})."""

    data: Budget
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditsUpdateBudgetResponse:
        return cls(
            data=from_obj(Budget, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class CreditsUsageResponse:
    """Response of credits.usage (GET /v1/credits/usage)."""

    data: CreditUsage
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CreditsUsageResponse:
        return cls(
            data=from_obj(CreditUsage, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class DesktopActionResponse:
    """Response of desktop.action (POST /v1/sandboxes/{id}/desktop/actions)."""

    data: DesktopActionResult
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> DesktopActionResponse:
        return cls(
            data=from_obj(DesktopActionResult, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class MeGetResponse:
    """Response of me.get (GET /v1/me)."""

    data: MeResponse
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MeGetResponse:
        return cls(
            data=from_obj(MeResponse, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class PortsCreateTokenResponse:
    """Response of ports.createToken (POST /v1/sandboxes/{id}/ports/{portId}/tokens)."""

    data: PreviewToken
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> PortsCreateTokenResponse:
        return cls(
            data=from_obj(PreviewToken, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class PortsExposeResponse:
    """Response of ports.expose (POST /v1/sandboxes/{id}/ports)."""

    data: ExposedPort
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> PortsExposeResponse:
        return cls(
            data=from_obj(ExposedPort, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class PortsGetResponse:
    """Response of ports.get (GET /v1/sandboxes/{id}/ports/{portId})."""

    data: ExposedPort
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> PortsGetResponse:
        return cls(
            data=from_obj(ExposedPort, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class PortsListResponse:
    """Response of ports.list (GET /v1/sandboxes/{id}/ports)."""

    data: list[ExposedPort]
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> PortsListResponse:
        return cls(
            data=from_list(ExposedPort, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesAddToolsResponse:
    """Response of sandboxes.addTools (POST /v1/sandboxes/{id}/tools)."""

    data: list[MachineTool]
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesAddToolsResponse:
        return cls(
            data=from_list(MachineTool, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesBulkPauseResponse:
    """Response of sandboxes.bulkPause (POST /v1/sandboxes/bulk/pause)."""

    data: BulkResult
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesBulkPauseResponse:
        return cls(
            data=from_obj(BulkResult, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesBulkResumeResponse:
    """Response of sandboxes.bulkResume (POST /v1/sandboxes/bulk/resume)."""

    data: BulkResult
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesBulkResumeResponse:
        return cls(
            data=from_obj(BulkResult, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesCancelExecutionResponse:
    """Response of sandboxes.cancelExecution (POST /v1/sandboxes/{id}/executions/{executionId}/cancel)."""

    data: CancelExecution
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesCancelExecutionResponse:
        return cls(
            data=from_obj(CancelExecution, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesCreateResponse:
    """Response of sandboxes.create (POST /v1/sandboxes)."""

    data: Machine
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesCreateResponse:
        return cls(
            data=from_obj(Machine, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesCreateScheduleResponse:
    """Response of sandboxes.createSchedule (POST /v1/sandboxes/{id}/schedules)."""

    data: Schedule
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesCreateScheduleResponse:
        return cls(
            data=from_obj(Schedule, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesDestroyResponse:
    """Response of sandboxes.destroy (POST /v1/sandboxes/{id}/destroy)."""

    data: Machine
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesDestroyResponse:
        return cls(
            data=from_obj(Machine, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesExecResponse:
    """Response of sandboxes.exec (POST /v1/sandboxes/{id}/exec)."""

    data: ExecStarted
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesExecResponse:
        return cls(
            data=from_obj(ExecStarted, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesGetResponse:
    """Response of sandboxes.get (GET /v1/sandboxes/{id})."""

    data: MachineDetail
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesGetResponse:
        return cls(
            data=from_obj(MachineDetail, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesListResponse:
    """Response of sandboxes.list (GET /v1/sandboxes)."""

    data: list[Machine]
    meta: ResponseMeta
    pagination: Pagination
    quota: MachineQuota

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesListResponse:
        return cls(
            data=from_list(Machine, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
            pagination=from_obj(Pagination, data.get("pagination")),
            quota=from_obj(MachineQuota, data.get("quota")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        out["pagination"] = to_json(self.pagination)
        out["quota"] = to_json(self.quota)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesListSchedulesResponse:
    """Response of sandboxes.listSchedules (GET /v1/sandboxes/{id}/schedules)."""

    data: list[Schedule]
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesListSchedulesResponse:
        return cls(
            data=from_list(Schedule, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesListToolsResponse:
    """Response of sandboxes.listTools (GET /v1/sandboxes/{id}/tools)."""

    data: list[MachineTool]
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesListToolsResponse:
        return cls(
            data=from_list(MachineTool, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesPauseResponse:
    """Response of sandboxes.pause (POST /v1/sandboxes/{id}/pause)."""

    data: Machine
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesPauseResponse:
        return cls(
            data=from_obj(Machine, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesReadFileResponse:
    """Response of sandboxes.readFile (GET /v1/sandboxes/{id}/files)."""

    data: ReadFile
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesReadFileResponse:
        return cls(
            data=from_obj(ReadFile, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesResumeResponse:
    """Response of sandboxes.resume (POST /v1/sandboxes/{id}/resume)."""

    data: Machine
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesResumeResponse:
        return cls(
            data=from_obj(Machine, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesRetryToolResponse:
    """Response of sandboxes.retryTool (POST /v1/sandboxes/{id}/tools/{toolId}/retry)."""

    data: MachineTool
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesRetryToolResponse:
        return cls(
            data=from_obj(MachineTool, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesStopResponse:
    """Response of sandboxes.stop (POST /v1/sandboxes/{id}/stop)."""

    data: Machine
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesStopResponse:
        return cls(
            data=from_obj(Machine, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesUpdateResponse:
    """Response of sandboxes.update (PATCH /v1/sandboxes/{id})."""

    data: Machine
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesUpdateResponse:
        return cls(
            data=from_obj(Machine, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesUploadFileResponse:
    """Response of sandboxes.uploadFile (PUT /v1/sandboxes/{id}/files/raw)."""

    data: WriteFile
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesUploadFileResponse:
        return cls(
            data=from_obj(WriteFile, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesUsageResponse:
    """Response of sandboxes.usage (GET /v1/sandboxes/{id}/usage)."""

    data: MachineUsage
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesUsageResponse:
        return cls(
            data=from_obj(MachineUsage, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SandboxesWriteFileResponse:
    """Response of sandboxes.writeFile (PUT /v1/sandboxes/{id}/files)."""

    data: WriteFile
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SandboxesWriteFileResponse:
        return cls(
            data=from_obj(WriteFile, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SchedulesCreateResponse:
    """Response of schedules.create (POST /v1/schedules)."""

    data: Schedule
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SchedulesCreateResponse:
        return cls(
            data=from_obj(Schedule, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SchedulesGetResponse:
    """Response of schedules.get (GET /v1/schedules/{id})."""

    data: Schedule
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SchedulesGetResponse:
        return cls(
            data=from_obj(Schedule, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SchedulesListResponse:
    """Response of schedules.list (GET /v1/schedules)."""

    data: list[Schedule]
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SchedulesListResponse:
        return cls(
            data=from_list(Schedule, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SchedulesListRunsResponse:
    """Response of schedules.listRuns (GET /v1/schedules/{id}/runs)."""

    data: list[ScheduleRun]
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SchedulesListRunsResponse:
        return cls(
            data=from_list(ScheduleRun, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SchedulesRotateTriggerTokenResponse:
    """Response of schedules.rotateTriggerToken (POST /v1/schedules/{id}/trigger-token)."""

    data: TriggerToken
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SchedulesRotateTriggerTokenResponse:
        return cls(
            data=from_obj(TriggerToken, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SchedulesRunResponse:
    """Response of schedules.run (POST /v1/schedules/{id}/run)."""

    data: ScheduleRun
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SchedulesRunResponse:
        return cls(
            data=from_obj(ScheduleRun, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SchedulesUpdateResponse:
    """Response of schedules.update (PATCH /v1/schedules/{id})."""

    data: Schedule
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SchedulesUpdateResponse:
        return cls(
            data=from_obj(Schedule, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class ServicesCreateResponse:
    """Response of services.create (POST /v1/sandboxes/{id}/services)."""

    data: MachineService
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ServicesCreateResponse:
        return cls(
            data=from_obj(MachineService, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class ServicesListResponse:
    """Response of services.list (GET /v1/sandboxes/{id}/services)."""

    data: list[MachineService]
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ServicesListResponse:
        return cls(
            data=from_list(MachineService, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class ServicesLogsResponse:
    """Response of services.logs (GET /v1/sandboxes/{id}/services/{name}/logs)."""

    data: MachineServiceLogs
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ServicesLogsResponse:
        return cls(
            data=from_obj(MachineServiceLogs, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class ServicesRestartResponse:
    """Response of services.restart (POST /v1/sandboxes/{id}/services/{name}/restart)."""

    data: MachineService
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ServicesRestartResponse:
        return cls(
            data=from_obj(MachineService, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class ServicesStartResponse:
    """Response of services.start (POST /v1/sandboxes/{id}/services/{name}/start)."""

    data: MachineService
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ServicesStartResponse:
        return cls(
            data=from_obj(MachineService, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class ServicesStopResponse:
    """Response of services.stop (POST /v1/sandboxes/{id}/services/{name}/stop)."""

    data: MachineService
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ServicesStopResponse:
        return cls(
            data=from_obj(MachineService, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class ServicesUpdateResponse:
    """Response of services.update (PATCH /v1/sandboxes/{id}/services/{name})."""

    data: MachineService
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> ServicesUpdateResponse:
        return cls(
            data=from_obj(MachineService, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SnapshotsCreateResponse:
    """Response of snapshots.create (POST /v1/snapshots)."""

    data: Snapshot
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SnapshotsCreateResponse:
        return cls(
            data=from_obj(Snapshot, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SnapshotsFanoutResponse:
    """Response of snapshots.fanout (POST /v1/snapshots/{id}/fanout)."""

    data: SnapshotFanout
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SnapshotsFanoutResponse:
        return cls(
            data=from_obj(SnapshotFanout, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class SnapshotsListResponse:
    """Response of snapshots.list (GET /v1/snapshots)."""

    data: list[Snapshot]
    meta: ResponseMeta
    pagination: Pagination

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SnapshotsListResponse:
        return cls(
            data=from_list(Snapshot, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
            pagination=from_obj(Pagination, data.get("pagination")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        out["pagination"] = to_json(self.pagination)
        return out


@dataclass(frozen=True, kw_only=True)
class TemplatesListResponse:
    """Response of templates.list (GET /v1/templates)."""

    data: list[Template]
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> TemplatesListResponse:
        return cls(
            data=from_list(Template, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class TerminalsCreateResponse:
    """Response of terminals.create (POST /v1/sandboxes/{id}/terminal-sessions)."""

    data: TerminalTicket
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> TerminalsCreateResponse:
        return cls(
            data=from_obj(TerminalTicket, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class TerminalsGetResponse:
    """Response of terminals.get (GET /v1/terminal-sessions/{id})."""

    data: TerminalSession
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> TerminalsGetResponse:
        return cls(
            data=from_obj(TerminalSession, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class TerminalsIssueTicketResponse:
    """Response of terminals.issueTicket (POST /v1/terminal-sessions/{id}/tickets)."""

    data: TerminalTicket
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> TerminalsIssueTicketResponse:
        return cls(
            data=from_obj(TerminalTicket, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class TerminalsListResponse:
    """Response of terminals.list (GET /v1/sandboxes/{id}/terminal-sessions)."""

    data: list[TerminalSession]
    meta: ResponseMeta
    pagination: Pagination

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> TerminalsListResponse:
        return cls(
            data=from_list(TerminalSession, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
            pagination=from_obj(Pagination, data.get("pagination")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        out["pagination"] = to_json(self.pagination)
        return out


@dataclass(frozen=True, kw_only=True)
class UsageSummaryResponse:
    """Response of usage.summary (GET /v1/usage/summary)."""

    data: UsageSummary
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageSummaryResponse:
        return cls(
            data=from_obj(UsageSummary, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class WorkspaceGetResponse:
    """Response of workspace.get (GET /v1/workspace)."""

    data: WorkspaceSizeSchema
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> WorkspaceGetResponse:
        return cls(
            data=from_obj(WorkspaceSizeSchema, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


@dataclass(frozen=True, kw_only=True)
class WorkspaceResizeResponse:
    """Response of workspace.resize (PUT /v1/workspace/size)."""

    data: WorkspaceSizeSchema
    meta: ResponseMeta

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> WorkspaceResizeResponse:
        return cls(
            data=from_obj(WorkspaceSizeSchema, data.get("data")),
            meta=from_obj(ResponseMeta, data.get("meta")),
        )

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {}
        out["data"] = to_json(self.data)
        out["meta"] = to_json(self.meta)
        return out


class AgentsResource:
    """Operations agents.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def cancel_run(self, id: str, *, timeout: Optional[float] = None) -> AgentsCancelRunResponse:
        """POST /v1/agent-runs/{id}/cancel - Cancel an unfinished run: its command is stopped and the machine is paused (deleted with destroyOnFinish)"""
        raw = self._transport.request(
            OPERATIONS["agents.cancelRun"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return AgentsCancelRunResponse.from_dict(raw)

    def cancel_run_group(self, id: str, *, timeout: Optional[float] = None) -> AgentsCancelRunGroupResponse:
        """POST /v1/agent-run-groups/{id}/cancel - Cancel every unfinished run of a group (finished runs are left as they are)"""
        raw = self._transport.request(
            OPERATIONS["agents.cancelRunGroup"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return AgentsCancelRunGroupResponse.from_dict(raw)

    def create_run_group(self, body: Union[CreateAgentRunGroupDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> AgentsCreateRunGroupResponse:
        """POST /v1/agent-run-groups - Compare agents: run the same repository and task with 2..4 agents (one run and one machine each). The machine limit, credit balance and spend budget are checked for the whole group first; there is no queueing"""
        raw = self._transport.request(
            OPERATIONS["agents.createRunGroup"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return AgentsCreateRunGroupResponse.from_dict(raw)

    def get_run(self, id: str, *, timeout: Optional[float] = None) -> AgentsGetRunResponse:
        """GET /v1/agent-runs/{id} - Get an agent run: status, result (exit code, changed files, diff summary) and failure reason"""
        raw = self._transport.request(
            OPERATIONS["agents.getRun"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return AgentsGetRunResponse.from_dict(raw)

    def get_run_group(self, id: str, *, timeout: Optional[float] = None) -> AgentsGetRunGroupResponse:
        """GET /v1/agent-run-groups/{id} - Get a comparison group: per run status, duration, cost, exit code, changed files and diff summary side by side"""
        raw = self._transport.request(
            OPERATIONS["agents.getRunGroup"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return AgentsGetRunGroupResponse.from_dict(raw)

    def list_run_groups(self, *, limit: Optional[float] = None, page: Optional[float] = None, timeout: Optional[float] = None) -> AgentsListRunGroupsResponse:
        """GET /v1/agent-run-groups - List comparison groups (newest first, paginated)"""
        raw = self._transport.request(
            OPERATIONS["agents.listRunGroups"],
            path_params={},
            query={"limit": limit, "page": page},
            body=None,
            timeout=timeout,
        )
        return AgentsListRunGroupsResponse.from_dict(raw)

    def list_runs(self, *, agent: Optional[str] = None, limit: Optional[float] = None, page: Optional[float] = None, status: Optional[str] = None, timeout: Optional[float] = None) -> AgentsListRunsResponse:
        """GET /v1/agent-runs - List agent runs (newest first, paginated, filter by status / agent)"""
        raw = self._transport.request(
            OPERATIONS["agents.listRuns"],
            path_params={},
            query={"agent": agent, "limit": limit, "page": page, "status": status},
            body=None,
            timeout=timeout,
        )
        return AgentsListRunsResponse.from_dict(raw)

    def start_run(self, body: Union[CreateAgentRunDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> AgentsStartRunResponse:
        """POST /v1/agent-runs - Start an agent run: a fresh machine with the chosen AI CLI clones a public repository and runs the task headless. Returns the run (queued) at once"""
        raw = self._transport.request(
            OPERATIONS["agents.startRun"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return AgentsStartRunResponse.from_dict(raw)

    def stream_run_output(self, id: str, *, timeout: Optional[float] = None, idle_timeout: Optional[float] = None) -> StreamResponse:
        """GET /v1/agent-runs/{id}/output - Stream the command output of a run (Server-Sent Events: stdout, stderr, exit); known secret values are masked as ***. A finished run answers its stored tail

        Returns an open StreamResponse: iterate it for chunks as they arrive (or use iter_lines()), then
        close it (it is a context manager). ``timeout`` bounds connect + response headers; ``idle_timeout``
        (default: the client stream_idle_timeout) bounds the wait for each chunk. Once the headers have
        arrived nothing is retried: a failure while reading raises HadronboxConnectionError.
        """
        return self._transport.stream(
            OPERATIONS["agents.streamRunOutput"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
            idle_timeout=idle_timeout,
        )


class CreditsResource:
    """Operations credits.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def create_budget(self, body: Union[CreateBudgetDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> CreditsCreateBudgetResponse:
        """POST /v1/credits/budgets - Create a monthly spend budget for the organization (no sandboxId) or one machine. Defaults: warn at 80 %, pause at 100 %. Works whether or not the balance is enforced"""
        raw = self._transport.request(
            OPERATIONS["credits.createBudget"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return CreditsCreateBudgetResponse.from_dict(raw)

    def delete_budget(self, id: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/credits/budgets/{id} - Remove a budget. Machines it paused stay paused (resume them yourself)"""
        raw = self._transport.request(
            OPERATIONS["credits.deleteBudget"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    def get(self, *, timeout: Optional[float] = None) -> CreditsGetResponse:
        """GET /v1/credits - Credit balance (kuruş), state (ok | low ≤ 20 % of the cycle base | exhausted ≤ 0), burn rate, estimated remaining minutes, lots expiring within 14 days and whether the balance is enforced"""
        raw = self._transport.request(
            OPERATIONS["credits.get"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return CreditsGetResponse.from_dict(raw)

    def ledger(self, *, cursor: Optional[str] = None, from_: Optional[str] = None, limit: Optional[float] = None, to: Optional[str] = None, type: Optional[str] = None, timeout: Optional[float] = None) -> CreditsLedgerResponse:
        """GET /v1/credits/ledger - Credit ledger, newest first, keyset pages. Hourly usage rows are folded into one row per Istanbul day; filter by type and date range"""
        raw = self._transport.request(
            OPERATIONS["credits.ledger"],
            path_params={},
            query={"cursor": cursor, "from": from_, "limit": limit, "to": to, "type": type},
            body=None,
            timeout=timeout,
        )
        return CreditsLedgerResponse.from_dict(raw)

    def list_budgets(self, *, timeout: Optional[float] = None) -> CreditsListBudgetsResponse:
        """GET /v1/credits/budgets - Spend budgets of the organization with this month's (Europe/Istanbul) spend, percentage and live state; approximate (metering lags a few minutes)"""
        raw = self._transport.request(
            OPERATIONS["credits.listBudgets"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return CreditsListBudgetsResponse.from_dict(raw)

    def packages(self, *, timeout: Optional[float] = None) -> CreditsPackagesResponse:
        """GET /v1/credits/packages - Active credit packages in display order (price, credit, validity, purchasable); paid packages are monthly"""
        raw = self._transport.request(
            OPERATIONS["credits.packages"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return CreditsPackagesResponse.from_dict(raw)

    def update_budget(self, id: str, body: Union[UpdateBudgetDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> CreditsUpdateBudgetResponse:
        """PATCH /v1/credits/budgets/{id} - Change the limit, warning threshold or action of a budget. Machines it paused stay paused (resume them yourself)"""
        raw = self._transport.request(
            OPERATIONS["credits.updateBudget"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return CreditsUpdateBudgetResponse.from_dict(raw)

    def usage(self, *, from_: Optional[str] = None, group_by: Optional[str] = None, to: Optional[str] = None, timeout: Optional[float] = None) -> CreditsUsageResponse:
        """GET /v1/credits/usage - Spend breakdown from the usage accruals (compute and storage): per Istanbul day or per machine / volume / snapshot, in kuruş, minutes and GiB-hours"""
        raw = self._transport.request(
            OPERATIONS["credits.usage"],
            path_params={},
            query={"from": from_, "groupBy": group_by, "to": to},
            body=None,
            timeout=timeout,
        )
        return CreditsUsageResponse.from_dict(raw)


class DesktopResource:
    """Operations desktop.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def action(self, id: str, body: Union[DesktopActionRequest, Mapping[str, Any]], *, timeout: Optional[float] = None) -> DesktopActionResponse:
        """POST /v1/sandboxes/{id}/desktop/actions - Perform one mouse / keyboard action on a desktop machine (click, type, key, scroll, drag, ...)"""
        raw = self._transport.request(
            OPERATIONS["desktop.action"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return DesktopActionResponse.from_dict(raw)

    def screenshot(self, id: str, *, scale: Optional[int] = None, timeout: Optional[float] = None) -> bytes:
        """GET /v1/sandboxes/{id}/desktop/screenshot - Screenshot of a desktop machine as PNG (optional downscale; the machine must be running)"""
        raw = self._transport.request(
            OPERATIONS["desktop.screenshot"],
            path_params={"id": id},
            query={"scale": scale},
            body=None,
            timeout=timeout,
        )
        return raw


class MeResource:
    """Operations me.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def get(self, *, timeout: Optional[float] = None) -> MeGetResponse:
        """GET /v1/me - Current user, organization, memberships, plan and auth type. With an API key and User-Agent hadronbox-cli/… it also records the first CLI login once (onboarding)"""
        raw = self._transport.request(
            OPERATIONS["me.get"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return MeGetResponse.from_dict(raw)


class PortsResource:
    """Operations ports.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def create_token(self, id: str, portId: str, body: Union[IssuePreviewTokenDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> PortsCreateTokenResponse:
        """POST /v1/sandboxes/{id}/ports/{portId}/tokens - Create a preview token for a private port (header X-Hadronbox-Preview-Token)"""
        raw = self._transport.request(
            OPERATIONS["ports.createToken"],
            path_params={"id": id, "portId": portId},
            query={},
            body=body,
            timeout=timeout,
        )
        return PortsCreateTokenResponse.from_dict(raw)

    def expose(self, id: str, body: Union[ExposePortDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> PortsExposeResponse:
        """POST /v1/sandboxes/{id}/ports - Expose a machine port at a private preview URL (https://<port>-<random>.hbox.tr)"""
        raw = self._transport.request(
            OPERATIONS["ports.expose"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return PortsExposeResponse.from_dict(raw)

    def get(self, id: str, portId: str, *, timeout: Optional[float] = None) -> PortsGetResponse:
        """GET /v1/sandboxes/{id}/ports/{portId} - Get one preview port of a machine"""
        raw = self._transport.request(
            OPERATIONS["ports.get"],
            path_params={"id": id, "portId": portId},
            query={},
            body=None,
            timeout=timeout,
        )
        return PortsGetResponse.from_dict(raw)

    def list(self, id: str, *, timeout: Optional[float] = None) -> PortsListResponse:
        """GET /v1/sandboxes/{id}/ports - List the preview ports of a machine"""
        raw = self._transport.request(
            OPERATIONS["ports.list"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return PortsListResponse.from_dict(raw)

    def remove(self, id: str, portId: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/sandboxes/{id}/ports/{portId} - Remove a preview port; its URL stops working at once and is never reused"""
        raw = self._transport.request(
            OPERATIONS["ports.remove"],
            path_params={"id": id, "portId": portId},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    def revoke_token(self, id: str, portId: str, jti: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/sandboxes/{id}/ports/{portId}/tokens/{jti} - Revoke a preview token (effective at the edge within 35 s; 204 for any well-formed jti)"""
        raw = self._transport.request(
            OPERATIONS["ports.revokeToken"],
            path_params={"id": id, "portId": portId, "jti": jti},
            query={},
            body=None,
            timeout=timeout,
        )
        return None


class SandboxesResource:
    """Operations sandboxes.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def add_tools(self, id: str, body: Union[AddMachineToolsDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesAddToolsResponse:
        """POST /v1/sandboxes/{id}/tools - Add catalogue tools to a running machine (installed in the background; idempotent)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.addTools"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesAddToolsResponse.from_dict(raw)

    def bulk_pause(self, body: Union[BulkSandboxDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesBulkPauseResponse:
        """POST /v1/sandboxes/bulk/pause - Pause up to 50 machines (per-id results; already paused = ok)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.bulkPause"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesBulkPauseResponse.from_dict(raw)

    def bulk_resume(self, body: Union[BulkSandboxDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesBulkResumeResponse:
        """POST /v1/sandboxes/bulk/resume - Resume up to 50 machines (per-id results; already running = ok)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.bulkResume"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesBulkResumeResponse.from_dict(raw)

    def cancel_execution(self, id: str, executionId: str, *, timeout: Optional[float] = None) -> SandboxesCancelExecutionResponse:
        """POST /v1/sandboxes/{id}/executions/{executionId}/cancel - Stop a running execution (kills its process group in the machine; idempotent)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.cancelExecution"],
            path_params={"id": id, "executionId": executionId},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesCancelExecutionResponse.from_dict(raw)

    def create(self, body: Union[CreateSandboxDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesCreateResponse:
        """POST /v1/sandboxes - Create machine (idempotent via optional sandboxId)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.create"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesCreateResponse.from_dict(raw)

    def create_schedule(self, id: str, body: Union[CreateScheduleDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesCreateScheduleResponse:
        """POST /v1/sandboxes/{id}/schedules - Create a scheduled job: a cron expression (Europe/Istanbul, at least 15 minutes apart) and a command run with `sh` on the machine. At most 5 jobs per organization; closed during the first 7 days of an organization"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.createSchedule"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesCreateScheduleResponse.from_dict(raw)

    def destroy(self, id: str, *, timeout: Optional[float] = None) -> SandboxesDestroyResponse:
        """POST /v1/sandboxes/{id}/destroy - Delete machine (soft delete; env vars and secret links are hard-deleted)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.destroy"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesDestroyResponse.from_dict(raw)

    def download_file(self, id: str, *, path: str, timeout: Optional[float] = None) -> bytes:
        """GET /v1/sandboxes/{id}/files/raw - Download a file of the machine as raw bytes, streamed (≤ 100 MiB; 8 MiB on hosts not yet upgraded; path relative to /workspace; the machine must be running)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.downloadFile"],
            path_params={"id": id},
            query={"path": path},
            body=None,
            timeout=timeout,
        )
        return raw

    def exec(self, id: str, body: Union[ExecDaemonDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesExecResponse:
        """POST /v1/sandboxes/{id}/exec - Run a command in the machine (returns executionId + pid; stream the output separately)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.exec"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesExecResponse.from_dict(raw)

    def get(self, id: str, *, timeout: Optional[float] = None) -> SandboxesGetResponse:
        """GET /v1/sandboxes/{id} - Get machine by ID (adds envKeys: names only, never values)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.get"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesGetResponse.from_dict(raw)

    def list(self, *, limit: Optional[float] = None, page: Optional[float] = None, search: Optional[str] = None, sort_by: Optional[str] = None, sort_order: Optional[str] = None, status: Optional[str] = None, timeout: Optional[float] = None) -> SandboxesListResponse:
        """GET /v1/sandboxes - List machines (paginated, search/sort) with the machine quota"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.list"],
            path_params={},
            query={"limit": limit, "page": page, "search": search, "sortBy": sort_by, "sortOrder": sort_order, "status": status},
            body=None,
            timeout=timeout,
        )
        return SandboxesListResponse.from_dict(raw)

    def list_schedules(self, id: str, *, timeout: Optional[float] = None) -> SandboxesListSchedulesResponse:
        """GET /v1/sandboxes/{id}/schedules - Scheduled jobs of a machine"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.listSchedules"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesListSchedulesResponse.from_dict(raw)

    def list_tools(self, id: str, *, timeout: Optional[float] = None) -> SandboxesListToolsResponse:
        """GET /v1/sandboxes/{id}/tools - Tools of a machine with their install state"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.listTools"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesListToolsResponse.from_dict(raw)

    def pause(self, id: str, *, timeout: Optional[float] = None) -> SandboxesPauseResponse:
        """POST /v1/sandboxes/{id}/pause - Pause running machine"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.pause"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesPauseResponse.from_dict(raw)

    def read_file(self, id: str, *, path: str, timeout: Optional[float] = None) -> SandboxesReadFileResponse:
        """GET /v1/sandboxes/{id}/files - Read a file of the machine (path relative to the workspace; no escape from it)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.readFile"],
            path_params={"id": id},
            query={"path": path},
            body=None,
            timeout=timeout,
        )
        return SandboxesReadFileResponse.from_dict(raw)

    def resume(self, id: str, *, timeout: Optional[float] = None) -> SandboxesResumeResponse:
        """POST /v1/sandboxes/{id}/resume - Resume paused machine"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.resume"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesResumeResponse.from_dict(raw)

    def retry_tool(self, id: str, toolId: str, *, timeout: Optional[float] = None) -> SandboxesRetryToolResponse:
        """POST /v1/sandboxes/{id}/tools/{toolId}/retry - Re-queue a failed tool install"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.retryTool"],
            path_params={"id": id, "toolId": toolId},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesRetryToolResponse.from_dict(raw)

    def stop(self, id: str, *, timeout: Optional[float] = None) -> SandboxesStopResponse:
        """POST /v1/sandboxes/{id}/stop - Stop running/paused machine"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.stop"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesStopResponse.from_dict(raw)

    def stream_output(self, id: str, executionId: str, *, timeout: Optional[float] = None, idle_timeout: Optional[float] = None) -> StreamResponse:
        """GET /v1/sandboxes/{id}/executions/{executionId}/output - Stream the output of an execution (Server-Sent Events: stdout, stderr, exit)

        Returns an open StreamResponse: iterate it for chunks as they arrive (or use iter_lines()), then
        close it (it is a context manager). ``timeout`` bounds connect + response headers; ``idle_timeout``
        (default: the client stream_idle_timeout) bounds the wait for each chunk. Once the headers have
        arrived nothing is retried: a failure while reading raises HadronboxConnectionError.
        """
        return self._transport.stream(
            OPERATIONS["sandboxes.streamOutput"],
            path_params={"id": id, "executionId": executionId},
            query={},
            body=None,
            timeout=timeout,
            idle_timeout=idle_timeout,
        )

    def update(self, id: str, body: Union[UpdateSandboxSettingsDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesUpdateResponse:
        """PATCH /v1/sandboxes/{id} - Machine auto-pause settings: idleTimeoutMinutes (5..plan idleTimeoutMinutes) and autoPause"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.update"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesUpdateResponse.from_dict(raw)

    def upload_file(self, id: str, body: bytes, *, path: str, timeout: Optional[float] = None) -> SandboxesUploadFileResponse:
        """PUT /v1/sandboxes/{id}/files/raw - Upload a file to the machine as raw bytes, streamed (≤ 100 MiB with Content-Length; 8 MiB for chunked bodies and hosts not yet upgraded; replaces the file atomically, creates parent directories; the machine must be running)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.uploadFile"],
            path_params={"id": id},
            query={"path": path},
            body=body,
            timeout=timeout,
        )
        return SandboxesUploadFileResponse.from_dict(raw)

    def usage(self, id: str, *, timeout: Optional[float] = None) -> SandboxesUsageResponse:
        """GET /v1/sandboxes/{id}/usage - A machine's compute spend this month (Istanbul), its hourly rate, the approximate cost of the current run and its own budget"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.usage"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesUsageResponse.from_dict(raw)

    def write_file(self, id: str, body: Union[WriteFileDto, Mapping[str, Any]], *, path: str, timeout: Optional[float] = None) -> SandboxesWriteFileResponse:
        """PUT /v1/sandboxes/{id}/files - Write a file of the machine (path relative to the workspace; no escape from it)"""
        raw = self._transport.request(
            OPERATIONS["sandboxes.writeFile"],
            path_params={"id": id},
            query={"path": path},
            body=body,
            timeout=timeout,
        )
        return SandboxesWriteFileResponse.from_dict(raw)


class SchedulesResource:
    """Operations schedules.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def create(self, body: Union[CreateAgentScheduleDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SchedulesCreateResponse:
        """POST /v1/schedules - Create an agent job: every firing starts a new agent run in a new machine that is deleted when the run ends. Cron at least 1 hour apart (Europe/Istanbul). Shares the 5-jobs-per-organization limit with command jobs; closed during the first 7 days of an organization"""
        raw = self._transport.request(
            OPERATIONS["schedules.create"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return SchedulesCreateResponse.from_dict(raw)

    def delete(self, id: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/schedules/{id} - Delete a scheduled job (its history is no longer listed)"""
        raw = self._transport.request(
            OPERATIONS["schedules.delete"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    def get(self, id: str, *, timeout: Optional[float] = None) -> SchedulesGetResponse:
        """GET /v1/schedules/{id} - One scheduled job"""
        raw = self._transport.request(
            OPERATIONS["schedules.get"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SchedulesGetResponse.from_dict(raw)

    def list(self, *, kind: Optional[str] = None, timeout: Optional[float] = None) -> SchedulesListResponse:
        """GET /v1/schedules - Every scheduled job of the organization, command jobs and agent jobs; kind narrows it. Agent jobs have no machine, so they appear here and not under /sandboxes/{id}/schedules"""
        raw = self._transport.request(
            OPERATIONS["schedules.list"],
            path_params={},
            query={"kind": kind},
            body=None,
            timeout=timeout,
        )
        return SchedulesListResponse.from_dict(raw)

    def list_runs(self, id: str, *, timeout: Optional[float] = None) -> SchedulesListRunsResponse:
        """GET /v1/schedules/{id}/runs - Run history of a job: the last 50 runs, newest first (status, exit code, duration, output tail)"""
        raw = self._transport.request(
            OPERATIONS["schedules.listRuns"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SchedulesListRunsResponse.from_dict(raw)

    def rotate_trigger_token(self, id: str, *, timeout: Optional[float] = None) -> SchedulesRotateTriggerTokenResponse:
        """POST /v1/schedules/{id}/trigger-token - Create or rotate the incoming-trigger token. The raw token is in this answer only; the previous token stops working at once"""
        raw = self._transport.request(
            OPERATIONS["schedules.rotateTriggerToken"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SchedulesRotateTriggerTokenResponse.from_dict(raw)

    def run(self, id: str, *, timeout: Optional[float] = None) -> SchedulesRunResponse:
        """POST /v1/schedules/{id}/run - Run the job now (also when disabled). Returns the run at once; poll GET /schedules/{id}/runs. status skipped = a previous run is still going"""
        raw = self._transport.request(
            OPERATIONS["schedules.run"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SchedulesRunResponse.from_dict(raw)

    def update(self, id: str, body: Union[UpdateScheduleDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SchedulesUpdateResponse:
        """PATCH /v1/schedules/{id} - Change name, cron, timeout or enabled, and the command (command jobs) or repoUrl, branch, task, agent, size, secrets (agent jobs). enabled: true clears the failure counter and the disable reason"""
        raw = self._transport.request(
            OPERATIONS["schedules.update"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SchedulesUpdateResponse.from_dict(raw)


class ServicesResource:
    """Operations services.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def create(self, id: str, body: Union[CreateMachineServiceDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> ServicesCreateResponse:
        """POST /v1/sandboxes/{id}/services - Add a background service to a machine"""
        raw = self._transport.request(
            OPERATIONS["services.create"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return ServicesCreateResponse.from_dict(raw)

    def delete(self, id: str, name: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/sandboxes/{id}/services/{name} - Stop and remove a background service"""
        raw = self._transport.request(
            OPERATIONS["services.delete"],
            path_params={"id": id, "name": name},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    def list(self, id: str, *, timeout: Optional[float] = None) -> ServicesListResponse:
        """GET /v1/sandboxes/{id}/services - Background services of a machine with their state"""
        raw = self._transport.request(
            OPERATIONS["services.list"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return ServicesListResponse.from_dict(raw)

    def logs(self, id: str, name: str, *, tail: Optional[float] = None, timeout: Optional[float] = None) -> ServicesLogsResponse:
        """GET /v1/sandboxes/{id}/services/{name}/logs - Last output of a service (kept in the machine memory only, last 256 KiB)"""
        raw = self._transport.request(
            OPERATIONS["services.logs"],
            path_params={"id": id, "name": name},
            query={"tail": tail},
            body=None,
            timeout=timeout,
        )
        return ServicesLogsResponse.from_dict(raw)

    def restart(self, id: str, name: str, *, timeout: Optional[float] = None) -> ServicesRestartResponse:
        """POST /v1/sandboxes/{id}/services/{name}/restart - Restart a running service now (the machine must be running)"""
        raw = self._transport.request(
            OPERATIONS["services.restart"],
            path_params={"id": id, "name": name},
            query={},
            body=None,
            timeout=timeout,
        )
        return ServicesRestartResponse.from_dict(raw)

    def start(self, id: str, name: str, *, timeout: Optional[float] = None) -> ServicesStartResponse:
        """POST /v1/sandboxes/{id}/services/{name}/start - Start a stopped service (enabled = true; idempotent)"""
        raw = self._transport.request(
            OPERATIONS["services.start"],
            path_params={"id": id, "name": name},
            query={},
            body=None,
            timeout=timeout,
        )
        return ServicesStartResponse.from_dict(raw)

    def stop(self, id: str, name: str, *, timeout: Optional[float] = None) -> ServicesStopResponse:
        """POST /v1/sandboxes/{id}/services/{name}/stop - Stop a service and keep its definition (enabled = false; idempotent)"""
        raw = self._transport.request(
            OPERATIONS["services.stop"],
            path_params={"id": id, "name": name},
            query={},
            body=None,
            timeout=timeout,
        )
        return ServicesStopResponse.from_dict(raw)

    def update(self, id: str, name: str, body: Union[UpdateMachineServiceDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> ServicesUpdateResponse:
        """PATCH /v1/sandboxes/{id}/services/{name} - Change the command, working directory or restart policy of a service"""
        raw = self._transport.request(
            OPERATIONS["services.update"],
            path_params={"id": id, "name": name},
            query={},
            body=body,
            timeout=timeout,
        )
        return ServicesUpdateResponse.from_dict(raw)


class SnapshotsResource:
    """Operations snapshots.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def create(self, body: Union[CreateSnapshotDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SnapshotsCreateResponse:
        """POST /v1/snapshots - Take a snapshot of a running or paused machine (asynchronous)"""
        raw = self._transport.request(
            OPERATIONS["snapshots.create"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return SnapshotsCreateResponse.from_dict(raw)

    def delete(self, id: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/snapshots/{id} - Delete a snapshot (owner, admin or its creator)"""
        raw = self._transport.request(
            OPERATIONS["snapshots.delete"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    def fanout(self, id: str, body: Union[FanoutSnapshotDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SnapshotsFanoutResponse:
        """POST /v1/snapshots/{id}/fanout - Open 1..10 machines from one snapshot at once. The machine limit, credit balance and spend budget are checked first (allOrNothing, default true: nothing is opened when they do not cover every machine)"""
        raw = self._transport.request(
            OPERATIONS["snapshots.fanout"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SnapshotsFanoutResponse.from_dict(raw)

    def list(self, *, limit: Optional[float] = None, page: Optional[float] = None, search: Optional[str] = None, sort_by: Optional[str] = None, sort_order: Optional[str] = None, status: Optional[str] = None, timeout: Optional[float] = None) -> SnapshotsListResponse:
        """GET /v1/snapshots - List user snapshots (paginated, search/status/sort)"""
        raw = self._transport.request(
            OPERATIONS["snapshots.list"],
            path_params={},
            query={"limit": limit, "page": page, "search": search, "sortBy": sort_by, "sortOrder": sort_order, "status": status},
            body=None,
            timeout=timeout,
        )
        return SnapshotsListResponse.from_dict(raw)


class TemplatesResource:
    """Operations templates.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def list(self, *, timeout: Optional[float] = None) -> TemplatesListResponse:
        """GET /v1/templates - Machine template catalogue; locked = premium && !plan.premiumTemplates"""
        raw = self._transport.request(
            OPERATIONS["templates.list"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return TemplatesListResponse.from_dict(raw)


class TerminalsResource:
    """Operations terminals.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def create(self, id: str, body: Union[CreateTerminalSessionDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> TerminalsCreateResponse:
        """POST /v1/sandboxes/{id}/terminal-sessions - Open a terminal on a machine: returns a single-use 60 s ticket for wss://edge.hadronbox.tr/v1/term"""
        raw = self._transport.request(
            OPERATIONS["terminals.create"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return TerminalsCreateResponse.from_dict(raw)

    def delete(self, id: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/terminal-sessions/{id} - End a terminal session (its opener, or an owner/admin); the connection closes within 35 s"""
        raw = self._transport.request(
            OPERATIONS["terminals.delete"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    def get(self, id: str, *, timeout: Optional[float] = None) -> TerminalsGetResponse:
        """GET /v1/terminal-sessions/{id} - One terminal session (audit fields; never input or output)"""
        raw = self._transport.request(
            OPERATIONS["terminals.get"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return TerminalsGetResponse.from_dict(raw)

    def issue_ticket(self, id: str, body: Union[IssueTerminalTicketDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> TerminalsIssueTicketResponse:
        """POST /v1/terminal-sessions/{id}/tickets - New single-use ticket to reconnect to your own session (`resume: true` → send RESUME first)"""
        raw = self._transport.request(
            OPERATIONS["terminals.issueTicket"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return TerminalsIssueTicketResponse.from_dict(raw)

    def list(self, id: str, *, limit: Optional[float] = None, page: Optional[float] = None, status: Optional[str] = None, timeout: Optional[float] = None) -> TerminalsListResponse:
        """GET /v1/sandboxes/{id}/terminal-sessions - Terminal sessions of a machine, newest first (members see their own, owner/admin all)"""
        raw = self._transport.request(
            OPERATIONS["terminals.list"],
            path_params={"id": id},
            query={"limit": limit, "page": page, "status": status},
            body=None,
            timeout=timeout,
        )
        return TerminalsListResponse.from_dict(raw)


class UsageResource:
    """Operations usage.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def summary(self, *, range: Optional[str] = None, timeout: Optional[float] = None) -> UsageSummaryResponse:
        """GET /v1/usage/summary - Usage summary: machine/vCPU hours, daily series (Europe/Istanbul days), per machine, and every plan limit with used / limit / percent / state (ok | warning ≥80% | exceeded ≥100%)"""
        raw = self._transport.request(
            OPERATIONS["usage.summary"],
            path_params={},
            query={"range": range},
            body=None,
            timeout=timeout,
        )
        return UsageSummaryResponse.from_dict(raw)


class WorkspaceResource:
    """Operations workspace.* of the public API."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def get(self, *, timeout: Optional[float] = None) -> WorkspaceGetResponse:
        """GET /v1/workspace - Your persistent disk: size, choices and price above 20 GB"""
        raw = self._transport.request(
            OPERATIONS["workspace.get"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return WorkspaceGetResponse.from_dict(raw)

    def resize(self, body: Union[UpdateWorkspaceSizeDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> WorkspaceResizeResponse:
        """PUT /v1/workspace/size - Choose a larger persistent disk (20 / 50 / 100 GB, grow only, data kept)"""
        raw = self._transport.request(
            OPERATIONS["workspace.resize"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return WorkspaceResizeResponse.from_dict(raw)


class AsyncAgentsResource:
    """Operations agents.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def cancel_run(self, id: str, *, timeout: Optional[float] = None) -> AgentsCancelRunResponse:
        """POST /v1/agent-runs/{id}/cancel - Cancel an unfinished run: its command is stopped and the machine is paused (deleted with destroyOnFinish)"""
        raw = await self._transport.request(
            OPERATIONS["agents.cancelRun"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return AgentsCancelRunResponse.from_dict(raw)

    async def cancel_run_group(self, id: str, *, timeout: Optional[float] = None) -> AgentsCancelRunGroupResponse:
        """POST /v1/agent-run-groups/{id}/cancel - Cancel every unfinished run of a group (finished runs are left as they are)"""
        raw = await self._transport.request(
            OPERATIONS["agents.cancelRunGroup"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return AgentsCancelRunGroupResponse.from_dict(raw)

    async def create_run_group(self, body: Union[CreateAgentRunGroupDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> AgentsCreateRunGroupResponse:
        """POST /v1/agent-run-groups - Compare agents: run the same repository and task with 2..4 agents (one run and one machine each). The machine limit, credit balance and spend budget are checked for the whole group first; there is no queueing"""
        raw = await self._transport.request(
            OPERATIONS["agents.createRunGroup"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return AgentsCreateRunGroupResponse.from_dict(raw)

    async def get_run(self, id: str, *, timeout: Optional[float] = None) -> AgentsGetRunResponse:
        """GET /v1/agent-runs/{id} - Get an agent run: status, result (exit code, changed files, diff summary) and failure reason"""
        raw = await self._transport.request(
            OPERATIONS["agents.getRun"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return AgentsGetRunResponse.from_dict(raw)

    async def get_run_group(self, id: str, *, timeout: Optional[float] = None) -> AgentsGetRunGroupResponse:
        """GET /v1/agent-run-groups/{id} - Get a comparison group: per run status, duration, cost, exit code, changed files and diff summary side by side"""
        raw = await self._transport.request(
            OPERATIONS["agents.getRunGroup"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return AgentsGetRunGroupResponse.from_dict(raw)

    async def list_run_groups(self, *, limit: Optional[float] = None, page: Optional[float] = None, timeout: Optional[float] = None) -> AgentsListRunGroupsResponse:
        """GET /v1/agent-run-groups - List comparison groups (newest first, paginated)"""
        raw = await self._transport.request(
            OPERATIONS["agents.listRunGroups"],
            path_params={},
            query={"limit": limit, "page": page},
            body=None,
            timeout=timeout,
        )
        return AgentsListRunGroupsResponse.from_dict(raw)

    async def list_runs(self, *, agent: Optional[str] = None, limit: Optional[float] = None, page: Optional[float] = None, status: Optional[str] = None, timeout: Optional[float] = None) -> AgentsListRunsResponse:
        """GET /v1/agent-runs - List agent runs (newest first, paginated, filter by status / agent)"""
        raw = await self._transport.request(
            OPERATIONS["agents.listRuns"],
            path_params={},
            query={"agent": agent, "limit": limit, "page": page, "status": status},
            body=None,
            timeout=timeout,
        )
        return AgentsListRunsResponse.from_dict(raw)

    async def start_run(self, body: Union[CreateAgentRunDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> AgentsStartRunResponse:
        """POST /v1/agent-runs - Start an agent run: a fresh machine with the chosen AI CLI clones a public repository and runs the task headless. Returns the run (queued) at once"""
        raw = await self._transport.request(
            OPERATIONS["agents.startRun"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return AgentsStartRunResponse.from_dict(raw)

    async def stream_run_output(self, id: str, *, timeout: Optional[float] = None, idle_timeout: Optional[float] = None) -> AsyncStreamResponse:
        """GET /v1/agent-runs/{id}/output - Stream the command output of a run (Server-Sent Events: stdout, stderr, exit); known secret values are masked as ***. A finished run answers its stored tail

        Returns an open AsyncStreamResponse: iterate it with ``async for`` (or use aiter_lines()), then
        close it (``async with``). ``timeout`` bounds connect + response headers; ``idle_timeout``
        (default: the client stream_idle_timeout) bounds the wait for each chunk. Once the headers have
        arrived nothing is retried: a failure while reading raises HadronboxConnectionError.
        """
        return await self._transport.stream(
            OPERATIONS["agents.streamRunOutput"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
            idle_timeout=idle_timeout,
        )


class AsyncCreditsResource:
    """Operations credits.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def create_budget(self, body: Union[CreateBudgetDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> CreditsCreateBudgetResponse:
        """POST /v1/credits/budgets - Create a monthly spend budget for the organization (no sandboxId) or one machine. Defaults: warn at 80 %, pause at 100 %. Works whether or not the balance is enforced"""
        raw = await self._transport.request(
            OPERATIONS["credits.createBudget"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return CreditsCreateBudgetResponse.from_dict(raw)

    async def delete_budget(self, id: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/credits/budgets/{id} - Remove a budget. Machines it paused stay paused (resume them yourself)"""
        raw = await self._transport.request(
            OPERATIONS["credits.deleteBudget"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    async def get(self, *, timeout: Optional[float] = None) -> CreditsGetResponse:
        """GET /v1/credits - Credit balance (kuruş), state (ok | low ≤ 20 % of the cycle base | exhausted ≤ 0), burn rate, estimated remaining minutes, lots expiring within 14 days and whether the balance is enforced"""
        raw = await self._transport.request(
            OPERATIONS["credits.get"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return CreditsGetResponse.from_dict(raw)

    async def ledger(self, *, cursor: Optional[str] = None, from_: Optional[str] = None, limit: Optional[float] = None, to: Optional[str] = None, type: Optional[str] = None, timeout: Optional[float] = None) -> CreditsLedgerResponse:
        """GET /v1/credits/ledger - Credit ledger, newest first, keyset pages. Hourly usage rows are folded into one row per Istanbul day; filter by type and date range"""
        raw = await self._transport.request(
            OPERATIONS["credits.ledger"],
            path_params={},
            query={"cursor": cursor, "from": from_, "limit": limit, "to": to, "type": type},
            body=None,
            timeout=timeout,
        )
        return CreditsLedgerResponse.from_dict(raw)

    async def list_budgets(self, *, timeout: Optional[float] = None) -> CreditsListBudgetsResponse:
        """GET /v1/credits/budgets - Spend budgets of the organization with this month's (Europe/Istanbul) spend, percentage and live state; approximate (metering lags a few minutes)"""
        raw = await self._transport.request(
            OPERATIONS["credits.listBudgets"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return CreditsListBudgetsResponse.from_dict(raw)

    async def packages(self, *, timeout: Optional[float] = None) -> CreditsPackagesResponse:
        """GET /v1/credits/packages - Active credit packages in display order (price, credit, validity, purchasable); paid packages are monthly"""
        raw = await self._transport.request(
            OPERATIONS["credits.packages"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return CreditsPackagesResponse.from_dict(raw)

    async def update_budget(self, id: str, body: Union[UpdateBudgetDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> CreditsUpdateBudgetResponse:
        """PATCH /v1/credits/budgets/{id} - Change the limit, warning threshold or action of a budget. Machines it paused stay paused (resume them yourself)"""
        raw = await self._transport.request(
            OPERATIONS["credits.updateBudget"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return CreditsUpdateBudgetResponse.from_dict(raw)

    async def usage(self, *, from_: Optional[str] = None, group_by: Optional[str] = None, to: Optional[str] = None, timeout: Optional[float] = None) -> CreditsUsageResponse:
        """GET /v1/credits/usage - Spend breakdown from the usage accruals (compute and storage): per Istanbul day or per machine / volume / snapshot, in kuruş, minutes and GiB-hours"""
        raw = await self._transport.request(
            OPERATIONS["credits.usage"],
            path_params={},
            query={"from": from_, "groupBy": group_by, "to": to},
            body=None,
            timeout=timeout,
        )
        return CreditsUsageResponse.from_dict(raw)


class AsyncDesktopResource:
    """Operations desktop.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def action(self, id: str, body: Union[DesktopActionRequest, Mapping[str, Any]], *, timeout: Optional[float] = None) -> DesktopActionResponse:
        """POST /v1/sandboxes/{id}/desktop/actions - Perform one mouse / keyboard action on a desktop machine (click, type, key, scroll, drag, ...)"""
        raw = await self._transport.request(
            OPERATIONS["desktop.action"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return DesktopActionResponse.from_dict(raw)

    async def screenshot(self, id: str, *, scale: Optional[int] = None, timeout: Optional[float] = None) -> bytes:
        """GET /v1/sandboxes/{id}/desktop/screenshot - Screenshot of a desktop machine as PNG (optional downscale; the machine must be running)"""
        raw = await self._transport.request(
            OPERATIONS["desktop.screenshot"],
            path_params={"id": id},
            query={"scale": scale},
            body=None,
            timeout=timeout,
        )
        return raw


class AsyncMeResource:
    """Operations me.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def get(self, *, timeout: Optional[float] = None) -> MeGetResponse:
        """GET /v1/me - Current user, organization, memberships, plan and auth type. With an API key and User-Agent hadronbox-cli/… it also records the first CLI login once (onboarding)"""
        raw = await self._transport.request(
            OPERATIONS["me.get"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return MeGetResponse.from_dict(raw)


class AsyncPortsResource:
    """Operations ports.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def create_token(self, id: str, portId: str, body: Union[IssuePreviewTokenDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> PortsCreateTokenResponse:
        """POST /v1/sandboxes/{id}/ports/{portId}/tokens - Create a preview token for a private port (header X-Hadronbox-Preview-Token)"""
        raw = await self._transport.request(
            OPERATIONS["ports.createToken"],
            path_params={"id": id, "portId": portId},
            query={},
            body=body,
            timeout=timeout,
        )
        return PortsCreateTokenResponse.from_dict(raw)

    async def expose(self, id: str, body: Union[ExposePortDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> PortsExposeResponse:
        """POST /v1/sandboxes/{id}/ports - Expose a machine port at a private preview URL (https://<port>-<random>.hbox.tr)"""
        raw = await self._transport.request(
            OPERATIONS["ports.expose"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return PortsExposeResponse.from_dict(raw)

    async def get(self, id: str, portId: str, *, timeout: Optional[float] = None) -> PortsGetResponse:
        """GET /v1/sandboxes/{id}/ports/{portId} - Get one preview port of a machine"""
        raw = await self._transport.request(
            OPERATIONS["ports.get"],
            path_params={"id": id, "portId": portId},
            query={},
            body=None,
            timeout=timeout,
        )
        return PortsGetResponse.from_dict(raw)

    async def list(self, id: str, *, timeout: Optional[float] = None) -> PortsListResponse:
        """GET /v1/sandboxes/{id}/ports - List the preview ports of a machine"""
        raw = await self._transport.request(
            OPERATIONS["ports.list"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return PortsListResponse.from_dict(raw)

    async def remove(self, id: str, portId: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/sandboxes/{id}/ports/{portId} - Remove a preview port; its URL stops working at once and is never reused"""
        raw = await self._transport.request(
            OPERATIONS["ports.remove"],
            path_params={"id": id, "portId": portId},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    async def revoke_token(self, id: str, portId: str, jti: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/sandboxes/{id}/ports/{portId}/tokens/{jti} - Revoke a preview token (effective at the edge within 35 s; 204 for any well-formed jti)"""
        raw = await self._transport.request(
            OPERATIONS["ports.revokeToken"],
            path_params={"id": id, "portId": portId, "jti": jti},
            query={},
            body=None,
            timeout=timeout,
        )
        return None


class AsyncSandboxesResource:
    """Operations sandboxes.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def add_tools(self, id: str, body: Union[AddMachineToolsDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesAddToolsResponse:
        """POST /v1/sandboxes/{id}/tools - Add catalogue tools to a running machine (installed in the background; idempotent)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.addTools"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesAddToolsResponse.from_dict(raw)

    async def bulk_pause(self, body: Union[BulkSandboxDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesBulkPauseResponse:
        """POST /v1/sandboxes/bulk/pause - Pause up to 50 machines (per-id results; already paused = ok)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.bulkPause"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesBulkPauseResponse.from_dict(raw)

    async def bulk_resume(self, body: Union[BulkSandboxDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesBulkResumeResponse:
        """POST /v1/sandboxes/bulk/resume - Resume up to 50 machines (per-id results; already running = ok)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.bulkResume"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesBulkResumeResponse.from_dict(raw)

    async def cancel_execution(self, id: str, executionId: str, *, timeout: Optional[float] = None) -> SandboxesCancelExecutionResponse:
        """POST /v1/sandboxes/{id}/executions/{executionId}/cancel - Stop a running execution (kills its process group in the machine; idempotent)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.cancelExecution"],
            path_params={"id": id, "executionId": executionId},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesCancelExecutionResponse.from_dict(raw)

    async def create(self, body: Union[CreateSandboxDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesCreateResponse:
        """POST /v1/sandboxes - Create machine (idempotent via optional sandboxId)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.create"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesCreateResponse.from_dict(raw)

    async def create_schedule(self, id: str, body: Union[CreateScheduleDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesCreateScheduleResponse:
        """POST /v1/sandboxes/{id}/schedules - Create a scheduled job: a cron expression (Europe/Istanbul, at least 15 minutes apart) and a command run with `sh` on the machine. At most 5 jobs per organization; closed during the first 7 days of an organization"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.createSchedule"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesCreateScheduleResponse.from_dict(raw)

    async def destroy(self, id: str, *, timeout: Optional[float] = None) -> SandboxesDestroyResponse:
        """POST /v1/sandboxes/{id}/destroy - Delete machine (soft delete; env vars and secret links are hard-deleted)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.destroy"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesDestroyResponse.from_dict(raw)

    async def download_file(self, id: str, *, path: str, timeout: Optional[float] = None) -> bytes:
        """GET /v1/sandboxes/{id}/files/raw - Download a file of the machine as raw bytes, streamed (≤ 100 MiB; 8 MiB on hosts not yet upgraded; path relative to /workspace; the machine must be running)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.downloadFile"],
            path_params={"id": id},
            query={"path": path},
            body=None,
            timeout=timeout,
        )
        return raw

    async def exec(self, id: str, body: Union[ExecDaemonDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesExecResponse:
        """POST /v1/sandboxes/{id}/exec - Run a command in the machine (returns executionId + pid; stream the output separately)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.exec"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesExecResponse.from_dict(raw)

    async def get(self, id: str, *, timeout: Optional[float] = None) -> SandboxesGetResponse:
        """GET /v1/sandboxes/{id} - Get machine by ID (adds envKeys: names only, never values)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.get"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesGetResponse.from_dict(raw)

    async def list(self, *, limit: Optional[float] = None, page: Optional[float] = None, search: Optional[str] = None, sort_by: Optional[str] = None, sort_order: Optional[str] = None, status: Optional[str] = None, timeout: Optional[float] = None) -> SandboxesListResponse:
        """GET /v1/sandboxes - List machines (paginated, search/sort) with the machine quota"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.list"],
            path_params={},
            query={"limit": limit, "page": page, "search": search, "sortBy": sort_by, "sortOrder": sort_order, "status": status},
            body=None,
            timeout=timeout,
        )
        return SandboxesListResponse.from_dict(raw)

    async def list_schedules(self, id: str, *, timeout: Optional[float] = None) -> SandboxesListSchedulesResponse:
        """GET /v1/sandboxes/{id}/schedules - Scheduled jobs of a machine"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.listSchedules"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesListSchedulesResponse.from_dict(raw)

    async def list_tools(self, id: str, *, timeout: Optional[float] = None) -> SandboxesListToolsResponse:
        """GET /v1/sandboxes/{id}/tools - Tools of a machine with their install state"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.listTools"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesListToolsResponse.from_dict(raw)

    async def pause(self, id: str, *, timeout: Optional[float] = None) -> SandboxesPauseResponse:
        """POST /v1/sandboxes/{id}/pause - Pause running machine"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.pause"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesPauseResponse.from_dict(raw)

    async def read_file(self, id: str, *, path: str, timeout: Optional[float] = None) -> SandboxesReadFileResponse:
        """GET /v1/sandboxes/{id}/files - Read a file of the machine (path relative to the workspace; no escape from it)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.readFile"],
            path_params={"id": id},
            query={"path": path},
            body=None,
            timeout=timeout,
        )
        return SandboxesReadFileResponse.from_dict(raw)

    async def resume(self, id: str, *, timeout: Optional[float] = None) -> SandboxesResumeResponse:
        """POST /v1/sandboxes/{id}/resume - Resume paused machine"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.resume"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesResumeResponse.from_dict(raw)

    async def retry_tool(self, id: str, toolId: str, *, timeout: Optional[float] = None) -> SandboxesRetryToolResponse:
        """POST /v1/sandboxes/{id}/tools/{toolId}/retry - Re-queue a failed tool install"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.retryTool"],
            path_params={"id": id, "toolId": toolId},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesRetryToolResponse.from_dict(raw)

    async def stop(self, id: str, *, timeout: Optional[float] = None) -> SandboxesStopResponse:
        """POST /v1/sandboxes/{id}/stop - Stop running/paused machine"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.stop"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesStopResponse.from_dict(raw)

    async def stream_output(self, id: str, executionId: str, *, timeout: Optional[float] = None, idle_timeout: Optional[float] = None) -> AsyncStreamResponse:
        """GET /v1/sandboxes/{id}/executions/{executionId}/output - Stream the output of an execution (Server-Sent Events: stdout, stderr, exit)

        Returns an open AsyncStreamResponse: iterate it with ``async for`` (or use aiter_lines()), then
        close it (``async with``). ``timeout`` bounds connect + response headers; ``idle_timeout``
        (default: the client stream_idle_timeout) bounds the wait for each chunk. Once the headers have
        arrived nothing is retried: a failure while reading raises HadronboxConnectionError.
        """
        return await self._transport.stream(
            OPERATIONS["sandboxes.streamOutput"],
            path_params={"id": id, "executionId": executionId},
            query={},
            body=None,
            timeout=timeout,
            idle_timeout=idle_timeout,
        )

    async def update(self, id: str, body: Union[UpdateSandboxSettingsDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SandboxesUpdateResponse:
        """PATCH /v1/sandboxes/{id} - Machine auto-pause settings: idleTimeoutMinutes (5..plan idleTimeoutMinutes) and autoPause"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.update"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SandboxesUpdateResponse.from_dict(raw)

    async def upload_file(self, id: str, body: bytes, *, path: str, timeout: Optional[float] = None) -> SandboxesUploadFileResponse:
        """PUT /v1/sandboxes/{id}/files/raw - Upload a file to the machine as raw bytes, streamed (≤ 100 MiB with Content-Length; 8 MiB for chunked bodies and hosts not yet upgraded; replaces the file atomically, creates parent directories; the machine must be running)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.uploadFile"],
            path_params={"id": id},
            query={"path": path},
            body=body,
            timeout=timeout,
        )
        return SandboxesUploadFileResponse.from_dict(raw)

    async def usage(self, id: str, *, timeout: Optional[float] = None) -> SandboxesUsageResponse:
        """GET /v1/sandboxes/{id}/usage - A machine's compute spend this month (Istanbul), its hourly rate, the approximate cost of the current run and its own budget"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.usage"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SandboxesUsageResponse.from_dict(raw)

    async def write_file(self, id: str, body: Union[WriteFileDto, Mapping[str, Any]], *, path: str, timeout: Optional[float] = None) -> SandboxesWriteFileResponse:
        """PUT /v1/sandboxes/{id}/files - Write a file of the machine (path relative to the workspace; no escape from it)"""
        raw = await self._transport.request(
            OPERATIONS["sandboxes.writeFile"],
            path_params={"id": id},
            query={"path": path},
            body=body,
            timeout=timeout,
        )
        return SandboxesWriteFileResponse.from_dict(raw)


class AsyncSchedulesResource:
    """Operations schedules.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def create(self, body: Union[CreateAgentScheduleDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SchedulesCreateResponse:
        """POST /v1/schedules - Create an agent job: every firing starts a new agent run in a new machine that is deleted when the run ends. Cron at least 1 hour apart (Europe/Istanbul). Shares the 5-jobs-per-organization limit with command jobs; closed during the first 7 days of an organization"""
        raw = await self._transport.request(
            OPERATIONS["schedules.create"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return SchedulesCreateResponse.from_dict(raw)

    async def delete(self, id: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/schedules/{id} - Delete a scheduled job (its history is no longer listed)"""
        raw = await self._transport.request(
            OPERATIONS["schedules.delete"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    async def get(self, id: str, *, timeout: Optional[float] = None) -> SchedulesGetResponse:
        """GET /v1/schedules/{id} - One scheduled job"""
        raw = await self._transport.request(
            OPERATIONS["schedules.get"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SchedulesGetResponse.from_dict(raw)

    async def list(self, *, kind: Optional[str] = None, timeout: Optional[float] = None) -> SchedulesListResponse:
        """GET /v1/schedules - Every scheduled job of the organization, command jobs and agent jobs; kind narrows it. Agent jobs have no machine, so they appear here and not under /sandboxes/{id}/schedules"""
        raw = await self._transport.request(
            OPERATIONS["schedules.list"],
            path_params={},
            query={"kind": kind},
            body=None,
            timeout=timeout,
        )
        return SchedulesListResponse.from_dict(raw)

    async def list_runs(self, id: str, *, timeout: Optional[float] = None) -> SchedulesListRunsResponse:
        """GET /v1/schedules/{id}/runs - Run history of a job: the last 50 runs, newest first (status, exit code, duration, output tail)"""
        raw = await self._transport.request(
            OPERATIONS["schedules.listRuns"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SchedulesListRunsResponse.from_dict(raw)

    async def rotate_trigger_token(self, id: str, *, timeout: Optional[float] = None) -> SchedulesRotateTriggerTokenResponse:
        """POST /v1/schedules/{id}/trigger-token - Create or rotate the incoming-trigger token. The raw token is in this answer only; the previous token stops working at once"""
        raw = await self._transport.request(
            OPERATIONS["schedules.rotateTriggerToken"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SchedulesRotateTriggerTokenResponse.from_dict(raw)

    async def run(self, id: str, *, timeout: Optional[float] = None) -> SchedulesRunResponse:
        """POST /v1/schedules/{id}/run - Run the job now (also when disabled). Returns the run at once; poll GET /schedules/{id}/runs. status skipped = a previous run is still going"""
        raw = await self._transport.request(
            OPERATIONS["schedules.run"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return SchedulesRunResponse.from_dict(raw)

    async def update(self, id: str, body: Union[UpdateScheduleDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SchedulesUpdateResponse:
        """PATCH /v1/schedules/{id} - Change name, cron, timeout or enabled, and the command (command jobs) or repoUrl, branch, task, agent, size, secrets (agent jobs). enabled: true clears the failure counter and the disable reason"""
        raw = await self._transport.request(
            OPERATIONS["schedules.update"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SchedulesUpdateResponse.from_dict(raw)


class AsyncServicesResource:
    """Operations services.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def create(self, id: str, body: Union[CreateMachineServiceDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> ServicesCreateResponse:
        """POST /v1/sandboxes/{id}/services - Add a background service to a machine"""
        raw = await self._transport.request(
            OPERATIONS["services.create"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return ServicesCreateResponse.from_dict(raw)

    async def delete(self, id: str, name: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/sandboxes/{id}/services/{name} - Stop and remove a background service"""
        raw = await self._transport.request(
            OPERATIONS["services.delete"],
            path_params={"id": id, "name": name},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    async def list(self, id: str, *, timeout: Optional[float] = None) -> ServicesListResponse:
        """GET /v1/sandboxes/{id}/services - Background services of a machine with their state"""
        raw = await self._transport.request(
            OPERATIONS["services.list"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return ServicesListResponse.from_dict(raw)

    async def logs(self, id: str, name: str, *, tail: Optional[float] = None, timeout: Optional[float] = None) -> ServicesLogsResponse:
        """GET /v1/sandboxes/{id}/services/{name}/logs - Last output of a service (kept in the machine memory only, last 256 KiB)"""
        raw = await self._transport.request(
            OPERATIONS["services.logs"],
            path_params={"id": id, "name": name},
            query={"tail": tail},
            body=None,
            timeout=timeout,
        )
        return ServicesLogsResponse.from_dict(raw)

    async def restart(self, id: str, name: str, *, timeout: Optional[float] = None) -> ServicesRestartResponse:
        """POST /v1/sandboxes/{id}/services/{name}/restart - Restart a running service now (the machine must be running)"""
        raw = await self._transport.request(
            OPERATIONS["services.restart"],
            path_params={"id": id, "name": name},
            query={},
            body=None,
            timeout=timeout,
        )
        return ServicesRestartResponse.from_dict(raw)

    async def start(self, id: str, name: str, *, timeout: Optional[float] = None) -> ServicesStartResponse:
        """POST /v1/sandboxes/{id}/services/{name}/start - Start a stopped service (enabled = true; idempotent)"""
        raw = await self._transport.request(
            OPERATIONS["services.start"],
            path_params={"id": id, "name": name},
            query={},
            body=None,
            timeout=timeout,
        )
        return ServicesStartResponse.from_dict(raw)

    async def stop(self, id: str, name: str, *, timeout: Optional[float] = None) -> ServicesStopResponse:
        """POST /v1/sandboxes/{id}/services/{name}/stop - Stop a service and keep its definition (enabled = false; idempotent)"""
        raw = await self._transport.request(
            OPERATIONS["services.stop"],
            path_params={"id": id, "name": name},
            query={},
            body=None,
            timeout=timeout,
        )
        return ServicesStopResponse.from_dict(raw)

    async def update(self, id: str, name: str, body: Union[UpdateMachineServiceDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> ServicesUpdateResponse:
        """PATCH /v1/sandboxes/{id}/services/{name} - Change the command, working directory or restart policy of a service"""
        raw = await self._transport.request(
            OPERATIONS["services.update"],
            path_params={"id": id, "name": name},
            query={},
            body=body,
            timeout=timeout,
        )
        return ServicesUpdateResponse.from_dict(raw)


class AsyncSnapshotsResource:
    """Operations snapshots.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def create(self, body: Union[CreateSnapshotDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SnapshotsCreateResponse:
        """POST /v1/snapshots - Take a snapshot of a running or paused machine (asynchronous)"""
        raw = await self._transport.request(
            OPERATIONS["snapshots.create"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return SnapshotsCreateResponse.from_dict(raw)

    async def delete(self, id: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/snapshots/{id} - Delete a snapshot (owner, admin or its creator)"""
        raw = await self._transport.request(
            OPERATIONS["snapshots.delete"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    async def fanout(self, id: str, body: Union[FanoutSnapshotDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> SnapshotsFanoutResponse:
        """POST /v1/snapshots/{id}/fanout - Open 1..10 machines from one snapshot at once. The machine limit, credit balance and spend budget are checked first (allOrNothing, default true: nothing is opened when they do not cover every machine)"""
        raw = await self._transport.request(
            OPERATIONS["snapshots.fanout"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return SnapshotsFanoutResponse.from_dict(raw)

    async def list(self, *, limit: Optional[float] = None, page: Optional[float] = None, search: Optional[str] = None, sort_by: Optional[str] = None, sort_order: Optional[str] = None, status: Optional[str] = None, timeout: Optional[float] = None) -> SnapshotsListResponse:
        """GET /v1/snapshots - List user snapshots (paginated, search/status/sort)"""
        raw = await self._transport.request(
            OPERATIONS["snapshots.list"],
            path_params={},
            query={"limit": limit, "page": page, "search": search, "sortBy": sort_by, "sortOrder": sort_order, "status": status},
            body=None,
            timeout=timeout,
        )
        return SnapshotsListResponse.from_dict(raw)


class AsyncTemplatesResource:
    """Operations templates.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def list(self, *, timeout: Optional[float] = None) -> TemplatesListResponse:
        """GET /v1/templates - Machine template catalogue; locked = premium && !plan.premiumTemplates"""
        raw = await self._transport.request(
            OPERATIONS["templates.list"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return TemplatesListResponse.from_dict(raw)


class AsyncTerminalsResource:
    """Operations terminals.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def create(self, id: str, body: Union[CreateTerminalSessionDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> TerminalsCreateResponse:
        """POST /v1/sandboxes/{id}/terminal-sessions - Open a terminal on a machine: returns a single-use 60 s ticket for wss://edge.hadronbox.tr/v1/term"""
        raw = await self._transport.request(
            OPERATIONS["terminals.create"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return TerminalsCreateResponse.from_dict(raw)

    async def delete(self, id: str, *, timeout: Optional[float] = None) -> None:
        """DELETE /v1/terminal-sessions/{id} - End a terminal session (its opener, or an owner/admin); the connection closes within 35 s"""
        raw = await self._transport.request(
            OPERATIONS["terminals.delete"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return None

    async def get(self, id: str, *, timeout: Optional[float] = None) -> TerminalsGetResponse:
        """GET /v1/terminal-sessions/{id} - One terminal session (audit fields; never input or output)"""
        raw = await self._transport.request(
            OPERATIONS["terminals.get"],
            path_params={"id": id},
            query={},
            body=None,
            timeout=timeout,
        )
        return TerminalsGetResponse.from_dict(raw)

    async def issue_ticket(self, id: str, body: Union[IssueTerminalTicketDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> TerminalsIssueTicketResponse:
        """POST /v1/terminal-sessions/{id}/tickets - New single-use ticket to reconnect to your own session (`resume: true` → send RESUME first)"""
        raw = await self._transport.request(
            OPERATIONS["terminals.issueTicket"],
            path_params={"id": id},
            query={},
            body=body,
            timeout=timeout,
        )
        return TerminalsIssueTicketResponse.from_dict(raw)

    async def list(self, id: str, *, limit: Optional[float] = None, page: Optional[float] = None, status: Optional[str] = None, timeout: Optional[float] = None) -> TerminalsListResponse:
        """GET /v1/sandboxes/{id}/terminal-sessions - Terminal sessions of a machine, newest first (members see their own, owner/admin all)"""
        raw = await self._transport.request(
            OPERATIONS["terminals.list"],
            path_params={"id": id},
            query={"limit": limit, "page": page, "status": status},
            body=None,
            timeout=timeout,
        )
        return TerminalsListResponse.from_dict(raw)


class AsyncUsageResource:
    """Operations usage.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def summary(self, *, range: Optional[str] = None, timeout: Optional[float] = None) -> UsageSummaryResponse:
        """GET /v1/usage/summary - Usage summary: machine/vCPU hours, daily series (Europe/Istanbul days), per machine, and every plan limit with used / limit / percent / state (ok | warning ≥80% | exceeded ≥100%)"""
        raw = await self._transport.request(
            OPERATIONS["usage.summary"],
            path_params={},
            query={"range": range},
            body=None,
            timeout=timeout,
        )
        return UsageSummaryResponse.from_dict(raw)


class AsyncWorkspaceResource:
    """Operations workspace.* of the public API (async)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    async def get(self, *, timeout: Optional[float] = None) -> WorkspaceGetResponse:
        """GET /v1/workspace - Your persistent disk: size, choices and price above 20 GB"""
        raw = await self._transport.request(
            OPERATIONS["workspace.get"],
            path_params={},
            query={},
            body=None,
            timeout=timeout,
        )
        return WorkspaceGetResponse.from_dict(raw)

    async def resize(self, body: Union[UpdateWorkspaceSizeDto, Mapping[str, Any]], *, timeout: Optional[float] = None) -> WorkspaceResizeResponse:
        """PUT /v1/workspace/size - Choose a larger persistent disk (20 / 50 / 100 GB, grow only, data kept)"""
        raw = await self._transport.request(
            OPERATIONS["workspace.resize"],
            path_params={},
            query={},
            body=body,
            timeout=timeout,
        )
        return WorkspaceResizeResponse.from_dict(raw)


class GeneratedResources:
    """One attribute per resource; the Hadronbox client extends this."""

    def __init__(self, transport: Transport) -> None:
        self.agents = AgentsResource(transport)
        self.credits = CreditsResource(transport)
        self.desktop = DesktopResource(transport)
        self.me = MeResource(transport)
        self.ports = PortsResource(transport)
        self.sandboxes = SandboxesResource(transport)
        self.schedules = SchedulesResource(transport)
        self.services = ServicesResource(transport)
        self.snapshots = SnapshotsResource(transport)
        self.templates = TemplatesResource(transport)
        self.terminals = TerminalsResource(transport)
        self.usage = UsageResource(transport)
        self.workspace = WorkspaceResource(transport)


class AsyncGeneratedResources:
    """One attribute per resource; the AsyncHadronbox client extends this."""

    def __init__(self, transport: AsyncTransport) -> None:
        self.agents = AsyncAgentsResource(transport)
        self.credits = AsyncCreditsResource(transport)
        self.desktop = AsyncDesktopResource(transport)
        self.me = AsyncMeResource(transport)
        self.ports = AsyncPortsResource(transport)
        self.sandboxes = AsyncSandboxesResource(transport)
        self.schedules = AsyncSchedulesResource(transport)
        self.services = AsyncServicesResource(transport)
        self.snapshots = AsyncSnapshotsResource(transport)
        self.templates = AsyncTemplatesResource(transport)
        self.terminals = AsyncTerminalsResource(transport)
        self.usage = AsyncUsageResource(transport)
        self.workspace = AsyncWorkspaceResource(transport)


__all__ = [
    "API_PREFIX",
    "AddMachineToolsDto",
    "AgentRun",
    "AgentRunGroup",
    "AgentRunGroupRun",
    "AgentsCancelRunGroupResponse",
    "AgentsCancelRunResponse",
    "AgentsCreateRunGroupResponse",
    "AgentsGetRunGroupResponse",
    "AgentsGetRunResponse",
    "AgentsListRunGroupsResponse",
    "AgentsListRunsResponse",
    "AgentsResource",
    "AgentsStartRunResponse",
    "ApiError",
    "AsyncAgentsResource",
    "AsyncCreditsResource",
    "AsyncDesktopResource",
    "AsyncGeneratedResources",
    "AsyncMeResource",
    "AsyncPortsResource",
    "AsyncSandboxesResource",
    "AsyncSchedulesResource",
    "AsyncServicesResource",
    "AsyncSnapshotsResource",
    "AsyncTemplatesResource",
    "AsyncTerminalsResource",
    "AsyncUsageResource",
    "AsyncWorkspaceResource",
    "Budget",
    "BudgetList",
    "BulkItemError",
    "BulkItemResult",
    "BulkResult",
    "BulkSandboxDto",
    "CancelExecution",
    "CreateAgentRunDto",
    "CreateAgentRunGroupDto",
    "CreateAgentScheduleDto",
    "CreateBudgetDto",
    "CreateMachineServiceDto",
    "CreateSandboxDto",
    "CreateScheduleDto",
    "CreateSnapshotDto",
    "CreateTerminalSessionDto",
    "Credit",
    "CreditActiveLot",
    "CreditExpiringLot",
    "CreditLedgerEntry",
    "CreditLedgerPage",
    "CreditPackage",
    "CreditUsage",
    "CreditUsageRow",
    "CreditUsageTotals",
    "CreditsCreateBudgetResponse",
    "CreditsGetResponse",
    "CreditsLedgerResponse",
    "CreditsListBudgetsResponse",
    "CreditsPackagesResponse",
    "CreditsResource",
    "CreditsUpdateBudgetResponse",
    "CreditsUsageResponse",
    "DesktopActionRequest",
    "DesktopActionResponse",
    "DesktopActionResult",
    "DesktopCursor",
    "DesktopResource",
    "ERROR_CODES",
    "ErrorCode",
    "ExecDaemonDto",
    "ExecStarted",
    "ExposePortDto",
    "ExposedPort",
    "FanoutSnapshotDto",
    "GeneratedResources",
    "IssuePreviewTokenDto",
    "IssueTerminalTicketDto",
    "Machine",
    "MachineDetail",
    "MachineQuota",
    "MachineService",
    "MachineServiceLogs",
    "MachineSource",
    "MachineTool",
    "MachineUsage",
    "MachineUsageRun",
    "MeApiKey",
    "MeAuth",
    "MeBetaInvites",
    "MeConsent",
    "MeConsentChanged",
    "MeConsentCurrent",
    "MeCredit",
    "MeFeatures",
    "MeGetResponse",
    "MeMachineSize",
    "MeMembership",
    "MeMembershipItem",
    "MeOrganization",
    "MePackage",
    "MePlan",
    "MeResource",
    "MeResponse",
    "MeUser",
    "OPERATIONS",
    "Pagination",
    "PlanLimits",
    "PortsCreateTokenResponse",
    "PortsExposeResponse",
    "PortsGetResponse",
    "PortsListResponse",
    "PortsResource",
    "PreviewToken",
    "ReadFile",
    "ResponseMeta",
    "SandboxEnvVarDto",
    "SandboxesAddToolsResponse",
    "SandboxesBulkPauseResponse",
    "SandboxesBulkResumeResponse",
    "SandboxesCancelExecutionResponse",
    "SandboxesCreateResponse",
    "SandboxesCreateScheduleResponse",
    "SandboxesDestroyResponse",
    "SandboxesExecResponse",
    "SandboxesGetResponse",
    "SandboxesListResponse",
    "SandboxesListSchedulesResponse",
    "SandboxesListToolsResponse",
    "SandboxesPauseResponse",
    "SandboxesReadFileResponse",
    "SandboxesResource",
    "SandboxesResumeResponse",
    "SandboxesRetryToolResponse",
    "SandboxesStopResponse",
    "SandboxesUpdateResponse",
    "SandboxesUploadFileResponse",
    "SandboxesUsageResponse",
    "SandboxesWriteFileResponse",
    "Schedule",
    "ScheduleAgent",
    "ScheduleRun",
    "SchedulesCreateResponse",
    "SchedulesGetResponse",
    "SchedulesListResponse",
    "SchedulesListRunsResponse",
    "SchedulesResource",
    "SchedulesRotateTriggerTokenResponse",
    "SchedulesRunResponse",
    "SchedulesUpdateResponse",
    "ServicesCreateResponse",
    "ServicesListResponse",
    "ServicesLogsResponse",
    "ServicesResource",
    "ServicesRestartResponse",
    "ServicesStartResponse",
    "ServicesStopResponse",
    "ServicesUpdateResponse",
    "Snapshot",
    "SnapshotFanout",
    "SnapshotFanoutEstimate",
    "SnapshotFanoutFailure",
    "SnapshotSourceMachine",
    "SnapshotsCreateResponse",
    "SnapshotsFanoutResponse",
    "SnapshotsListResponse",
    "SnapshotsResource",
    "Template",
    "TemplatesListResponse",
    "TemplatesResource",
    "TerminalSession",
    "TerminalTicket",
    "TerminalsCreateResponse",
    "TerminalsGetResponse",
    "TerminalsIssueTicketResponse",
    "TerminalsListResponse",
    "TerminalsResource",
    "TriggerToken",
    "UpdateBudgetDto",
    "UpdateMachineServiceDto",
    "UpdateSandboxSettingsDto",
    "UpdateScheduleDto",
    "UpdateWorkspaceSizeDto",
    "UsageDay",
    "UsageDisk",
    "UsageLimit",
    "UsageMachine",
    "UsageQuota",
    "UsageRange",
    "UsageResource",
    "UsageSummary",
    "UsageSummaryResponse",
    "WorkspaceGetResponse",
    "WorkspaceResizeResponse",
    "WorkspaceResource",
    "WorkspaceSizeSchema",
    "WriteFile",
    "WriteFileDto",
]
