"""Model clients for the MILESTONE2 norm-extraction pipeline.

@implements: DEC-07
@implements: DEC-24
@grounded_by: REF-24

The generator (norm extraction) runs on the OpenAI family and the extraction
judge runs on an independent non-OpenAI family (Anthropic Claude), because
same-family judges have correlated failure modes (architecture.md Section 7,
decided 2026-07-08). All model ids come from tere4ai.judge.config.ModelConfig,
never hardcoded here. B193: AnthropicGenerator elicits the benchmark's facts
with a Claude model the caller names (scripts/elicit_benchmark_features.py
--elicitor-model), a comparison set beside the generator of record; no served
tool builds it. API keys are used to construct SDK clients and are
never logged or echoed.
"""

from __future__ import annotations

import math
import re
import sys
import threading
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Protocol

from tere4ai.judge.config import (
    NOT_APPLICABLE,
    ConfigurationError,
    DeclaredParameterRefused,
    DemoJudgeConfig,
    GeneratorConfig,
    ModelConfig,
    ModelParameters,
    missing_cache_prices,
)
from tere4ai.rejudge.cost import TOKENS_PER_PRICE_UNIT, CostStop, usage_cost


class ModelClient(Protocol):
    """Minimal contract the pipeline needs from any model backend."""

    model: str

    def complete(self, system: str, user: str) -> str:
        """Return the raw text completion for one system + user exchange."""
        ...


# B91 (spec F D-F26 (g)): beside the token sums the inference backend reports, every
# client counts the requests it sent and the replies that reported usage,
# so a total can say whether it is complete: sent > with usage means some
# request may have been billed without a figure. Final review A3: a sixth
# count, requests_refused, counts the failed attempts the inference backend answered
# with an HTTP error status (a 429 or a 5xx included), so a paid run can tell
# a refused request from one that failed without a reply (connection error,
# timeout, interrupt) and may have been billed. requests_sent counts every
# attempt the SDK sent, a 400 refusing a declared parameter included; a
# refusal the SDK raises before sending is not a request sent (spec F D-F29).
# Spec F D-F32: a seventh count, requests_rejected_before_processing, counts
# the attempts the inference backend answered with one of the seven statuses below,
# known by the status alone (the D-F26 (e) class, which the inference backends are
# taken not to bill: Anthropic's billing guidance; for OpenAI inferred, no
# invoice checked). It is a subset of requests_refused, and each such attempt stays in
# requests_sent. The name spells the class out so it is never read as
# requests_refused; the dashboard pins its own copy of the seven (spend.ts).
# B133: an eighth and ninth count, reasoning_tokens and replies_with_reasoning,
# record the reasoning part the inference backend reports inside the output figure
# (never added to output_tokens); replies_with_reasoning counts the replies that
# reported it with a complete usage block, so it is at most replies_with_usage.
USAGE_KEYS = ("calls", "input_tokens", "output_tokens", "requests_sent", "replies_with_usage",
              "requests_refused", "requests_rejected_before_processing",
              "reasoning_tokens", "replies_with_reasoning")
REJECTED_BEFORE_PROCESSING_STATUSES = (400, 401, 403, 404, 413, 422, 429)


def _new_usage() -> dict[str, int]:
    return {key: 0 for key in USAGE_KEYS}


def usage_snapshot(client: object) -> dict[str, int] | None:
    """A copy of the client's usage record, or None for a client without one (a stub)."""
    usage = getattr(client, "usage", None)
    return dict(usage) if isinstance(usage, dict) else None


def usage_since(client: object, before: dict[str, int] | None) -> dict[str, int] | None:
    """The client's usage since the snapshot `before`; None when either side is missing."""
    now = usage_snapshot(client)
    if now is None or before is None:
        return None
    return {key: now.get(key, 0) - before.get(key, 0) for key in now}


# Spec F D-F29 (2026-09-27): each model's temperature, effort and JSON mode
# are declared in config/model_parameters.json and sent as declared on every
# request; a parameter declared N/A is never sent. Nothing is learned: a
# declared parameter the inference backend or its SDK refuses is a configuration error
# (DeclaredParameterRefused) that stops the run. A client built without a
# declaration (the offline tests build clients with __new__) sends none of
# the three and reports "not declared".
NOT_DECLARED = "not declared"


def declared_sampling(generator: object, judge: object | None) -> dict[str, str | None]:
    """The execution record's sampling (spec F D-F29): each model component's
    declared temperature under the keys the records have always used and again
    under <component>_temperature (review X-C1), the declared efforts and the
    generator's JSON mode; "unknown" for a stub without them. A run that built no
    judge (the harness without a condition that calls the runtime judge, a judge
    constructor that raised) gets null judge keys, as its records
    stored before B99."""
    def field(client: object, name: str) -> str | None:
        return None if client is None else str(getattr(client, name, "unknown"))
    return {"generator": field(generator, "sampling"), "judge": field(judge, "sampling"),
            "generator_temperature": field(generator, "temperature"),
            "judge_temperature": field(judge, "temperature"),
            "generator_effort": field(generator, "effort"), "judge_effort": field(judge, "effort"),
            "generator_json_mode": field(generator, "json_mode")}


def _first_line(exc: BaseException) -> str:
    text = str(exc).strip().splitlines()
    return text[0][:200] if text else ""


@dataclass(frozen=True)
class RetryPolicy:
    """How a client meets a failure that may pass (spec F D-F30), chosen by the
    caller at construction. pauses[n] is the wait before attempt n + 2, so a
    policy makes len(pauses) + 1 attempts. retry_after_lengthens_only: a
    inference backend's Retry-After only lengthens a pause (terminal) instead of
    replacing it (service); either way it is capped at retry_after_cap.
    retry_after_reads_dates_and_ms: the header is read in milliseconds, in
    seconds or as a date (terminal), or in seconds only, as before B99
    (service). stop_on_refusal: a failure no retry fixes is raised as
    InferenceBackendRefused (terminal) or as the SDK's own error (service)."""

    name: str
    pauses: tuple[float, ...]
    retry_after_cap: float
    retry_after_lengthens_only: bool
    retry_after_reads_dates_and_ms: bool
    quota_429_retryable: bool
    alert: bool
    stop_when_exhausted: bool
    stop_on_refusal: bool

    @property
    def attempts(self) -> int:
        return len(self.pauses) + 1

    def pause(self, retries_used: int, retry_after: float | None) -> float:
        planned = self.pauses[retries_used]
        if retry_after is None:
            return planned
        if self.retry_after_lengthens_only:
            return min(max(planned, retry_after), self.retry_after_cap)
        return min(retry_after, self.retry_after_cap)


# The facade, the MCP server and the evaluation harness outside
# run_ablations: today's two retries at 1 and 4 s, Retry-After in place of
# the pause, read in seconds only, capped at 60 s (pre-B74 plan ruling R3,
# unchanged by B99: review T-M2); a failure after them
# raises and the caller answers degraded with its spend (f220480).
SERVICE_POLICY = RetryPolicy(name="service", pauses=(1.0, 4.0), retry_after_cap=60.0,
                             retry_after_lengthens_only=False, retry_after_reads_dates_and_ms=False,
                             quota_429_retryable=True, alert=False, stop_when_exhausted=False,
                             stop_on_refusal=False)
# The terminal runs with a checkpoint and a resume (extract_norms, align_hleg,
# scripts/run_ablations.py, scripts/elicit_benchmark_features.py): five growing pauses, an alert line on standard
# error before each, a quota refusal never waited out, a refusal no retry
# fixes raised as InferenceBackendRefused, and a stop the command records and
# resumes (spec F D-F30).
TERMINAL_POLICY = RetryPolicy(name="terminal", pauses=(10.0, 30.0, 90.0, 270.0, 600.0), retry_after_cap=600.0,
                              retry_after_lengthens_only=True, retry_after_reads_dates_and_ms=True,
                              quota_429_retryable=False, alert=True, stop_when_exhausted=True,
                              stop_on_refusal=True)


class InferenceBackendUnavailable(Exception):
    """The terminal policy's stop (spec F D-F30): the last attempt failed for a
    reason that may pass. Not a RuntimeError or ValueError, so no per-item or
    parse handler absorbs it; the terminal commands record it and print the
    resume command."""

    def __init__(self, attempts: int, cause: str):
        super().__init__(f"inference backend unavailable after {attempts} attempts: {cause}")
        self.attempts, self.cause = attempts, cause


class InferenceBackendRefused(Exception):
    """The terminal policy's refusal (spec F D-F30, review T-I1): the inference backend
    answered with a status no retry fixes (a 4xx other than 408, 409 and a
    passable 429; a quota 429), or the SDK refused the request before
    sending. The run stops at once; never an item's error."""

    def __init__(self, cause: str):
        super().__init__(f"inference backend refused the request: {cause}")
        self.cause = cause


def _is_connection_error(exc: BaseException) -> bool:
    """A lost connection or a timeout, matched by class name (APIConnectionError;
    both SDKs' APITimeoutError subclasses it) so this module imports no SDK."""
    return any(cls.__name__ == "APIConnectionError" for cls in type(exc).__mro__)


def _is_quota_refusal(exc: BaseException) -> bool:
    """OpenAI answers an exhausted quota with 429 and the error code
    insufficient_quota, on the exception's code or in its body."""
    codes = [getattr(exc, "code", None)]
    body = getattr(exc, "body", None)
    if isinstance(body, dict):
        codes.append(body.get("code"))
        nested = body.get("error")
        if isinstance(nested, dict):
            codes.append(nested.get("code"))
    return "insufficient_quota" in codes


def _is_retryable(exc: BaseException, policy: RetryPolicy) -> bool:
    """408, 409, 429 (a quota refusal only where the policy allows it), any 5xx
    (529 included), a timeout or a lost connection; every other failure is not
    retried."""
    status = getattr(exc, "status_code", None)
    if isinstance(status, int):
        if status == 429:
            return policy.quota_429_retryable or not _is_quota_refusal(exc)
        return status in (408, 409) or status >= 500
    return _is_connection_error(exc)


def _status_or_error(exc: BaseException) -> str:
    """The cause in a stop reason, an alert line and a configuration error:
    "HTTP 529: <first line of the inference backend's message, cut to 200 characters>"
    (or "HTTP 529" when the message is empty), or the error's class and first
    line for a failure without a status; the dashboard's failureText prints
    the same (coordinator ruling S1 of B101)."""
    status = getattr(exc, "status_code", None)
    line = _first_line(exc)
    if isinstance(status, int):
        return f"HTTP {status}: {line}" if line else f"HTTP {status}"
    return f"{type(exc).__name__}: {line}" if line else type(exc).__name__


def _retry_after_header_seconds(exc: BaseException) -> float | None:
    """The service policy's reading, exactly as before B99 (model_clients.py
    at 9673819, lines 205 to 213): Retry-After as a number of seconds, any
    other form ignored."""
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", None) if response is not None else None
    getter = getattr(headers, "get", None) if headers is not None else None
    raw = getter("retry-after") if callable(getter) else None
    if raw is None:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def retry_after_seconds(exc: BaseException, now: datetime) -> float | None:
    """The inference backend's requested wait: retry-after-ms when present, else
    Retry-After in seconds or as an HTTP date; None when absent or unreadable."""
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", None) if response is not None else None
    getter = getattr(headers, "get", None) if headers is not None else None
    if not callable(getter):
        return None
    millis = getter("retry-after-ms")
    if millis is not None:
        try:
            value = float(millis) / 1000.0
        except (TypeError, ValueError):
            value = math.nan
        if math.isfinite(value) and value >= 0:
            return value
    raw = getter("retry-after")
    if raw is None:
        return None
    try:
        value = float(raw)
    except (TypeError, ValueError):
        value = math.nan
    if math.isfinite(value):
        return value if value >= 0 else None
    try:
        when = parsedate_to_datetime(str(raw))
    except (TypeError, ValueError, IndexError):
        return None
    if when is None:
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=UTC)
    return max(0.0, (when - now).total_seconds())


def _utc_now() -> datetime:
    return datetime.now(UTC)


class _SamplingRecord:
    """Mixin: the declared parameters, the usage counts and the retries."""

    # Class-level default so an instance built without __init__ (the offline
    # tests construct clients with __new__ and a stub transport) starts with
    # no declaration.
    _declared: ModelParameters | None = None

    # The wait between attempts and the clock of the alert line, class
    # attributes so a test replaces them and never sleeps (spec F D-F30).
    _wait = staticmethod(time.sleep)
    _now = staticmethod(_utc_now)
    _retry_policy: RetryPolicy = SERVICE_POLICY

    # B164 (ruling R10): one lock for every client's counts. usage[key] += n is
    # a read and a write, so two calls in flight could lose one; a class
    # attribute, so a client built with __new__ (the offline tests) has it too.
    _usage_lock = threading.Lock()

    @property
    def temperature(self) -> str:
        return self._declared.temperature if self._declared is not None else NOT_DECLARED

    @property
    def sampling(self) -> str:
        """The declared temperature, under the name the records have always used."""
        return self.temperature

    @property
    def effort(self) -> str:
        return self._declared.effort if self._declared is not None else NOT_DECLARED

    @property
    def json_mode(self) -> str:
        return self._declared.json_mode if self._declared is not None else NOT_DECLARED

    def _declared_value(self, parameter: str) -> str:
        return {"temperature": self.temperature, "effort": self.effort, "json_mode": self.json_mode}[parameter]

    def _count_sent(self) -> None:
        with self._usage_lock:
            self.usage["requests_sent"] = self.usage.get("requests_sent", 0) + 1

    def _count_refused(self, exc: BaseException) -> None:
        """A failed attempt the inference backend answered with an HTTP error status
        (any numeric status_code) is refused (final review A3); a connection
        error, a timeout or an interrupt carries no status and is not. One of
        the seven statuses is also rejected before processing (spec F D-F32)."""
        with self._usage_lock:
            status = getattr(exc, "status_code", None)
            if isinstance(status, int):
                self.usage["requests_refused"] = self.usage.get("requests_refused", 0) + 1
                if status in REJECTED_BEFORE_PROCESSING_STATUSES:
                    key = "requests_rejected_before_processing"
                    self.usage[key] = self.usage.get(key, 0) + 1

    def _count_reply(self, reported: object, input_field: str, output_field: str,
                     reasoning_path: tuple[str, str] | None = None) -> None:
        """One reply received: add the inference backend's token figures; count the reply as
        reporting usage only when both figures are integers (a partial block is
        not a complete report). reasoning_path names the details attribute and
        the field holding the reasoning part of the output figure (B133); a
        reply counts as reporting reasoning only when that figure is an integer
        and the usage block is complete."""
        with self._usage_lock:
            self.usage["calls"] += 1
            if reported is None:
                return
            input_tokens = getattr(reported, input_field, None)
            output_tokens = getattr(reported, output_field, None)
            if isinstance(input_tokens, int):
                self.usage["input_tokens"] += input_tokens
            if isinstance(output_tokens, int):
                self.usage["output_tokens"] += output_tokens
            if isinstance(input_tokens, int) and isinstance(output_tokens, int):
                self.usage["replies_with_usage"] = self.usage.get("replies_with_usage", 0) + 1
                if reasoning_path is not None:
                    details = getattr(reported, reasoning_path[0], None)
                    reasoning = getattr(details, reasoning_path[1], None)
                    if isinstance(reasoning, int):
                        self.usage["reasoning_tokens"] = self.usage.get("reasoning_tokens", 0) + reasoning
                        self.usage["replies_with_reasoning"] = self.usage.get("replies_with_reasoning", 0) + 1

    def _alert(self, exc: BaseException, failed_attempt: int, attempts: int, pause: float) -> None:
        """Spec F D-F30: one line on standard error before each pause, in the
        one shape both repositories print (review X-M1); the pause in whole
        seconds rounded up, as the dashboard prints it (B101 ruling S1)."""
        when = self._now().astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        # B164 (R10): one write, so the alert lines of calls in flight never interleave
        sys.stderr.write(f"ALERT {when} {self.inference_backend}:{self.model}: {_status_or_error(exc)}; attempt "
                         f"{failed_attempt} of {attempts} failed; next attempt in {math.ceil(pause)} s\n")
        sys.stderr.flush()

    def _send(self, do_request, parameter_named, before_attempt=None):
        """Send one request through do_request() under the client's retry
        policy. Every attempt the SDK sent counts one requests_sent. A 400
        naming a declared parameter (counted), or a refusal raised before
        sending that names one (not counted), is DeclaredParameterRefused at
        once. A failure that may pass is sent again after the policy's pause;
        when the attempts run out, the terminal policy raises
        InferenceBackendUnavailable and the service policy raises the last error. A
        failure no retry fixes is InferenceBackendRefused under the terminal policy
        and the SDK's own error under the service policy. An interrupt, in a
        request or in a pause, is raised at once. before_attempt (B193), when
        given, is called before every attempt, outside the retry handling, so
        what it raises (AnthropicGenerator's ceiling) stops the request
        unsent; no other client passes it."""
        policy = self._retry_policy
        retries_used = 0
        while True:
            if before_attempt is not None:
                before_attempt()
            try:
                response = do_request()
            except Exception as exc:  # noqa: BLE001
                status = getattr(exc, "status_code", None)
                parameter = parameter_named(exc)
                if parameter is not None and (status == 400 or (status is None and not _is_connection_error(exc))):
                    if status is not None:
                        self._count_sent()  # the inference backend answered: a request sent (spec F D-F29)
                        self._count_refused(exc)
                    raise DeclaredParameterRefused(
                        self.inference_backend, self.model, parameter, self._declared_value(parameter),
                        _status_or_error(exc),
                    ) from exc
                self._count_sent()  # it may have been billed; count every physical attempt
                self._count_refused(exc)
                if not _is_retryable(exc, policy):
                    # a lost connection is always retryable, so every failure here is a
                    # inference backend's answer or an SDK error raised before sending (ruling P21)
                    if policy.stop_on_refusal:
                        raise InferenceBackendRefused(_status_or_error(exc)) from exc
                    raise
                if retries_used == len(policy.pauses):
                    if policy.stop_when_exhausted:
                        raise InferenceBackendUnavailable(policy.attempts, _status_or_error(exc)) from exc
                    raise
                retry_after = (retry_after_seconds(exc, self._now()) if policy.retry_after_reads_dates_and_ms
                               else _retry_after_header_seconds(exc))
                pause = policy.pause(retries_used, retry_after)
                if policy.alert:
                    self._alert(exc, retries_used + 1, policy.attempts, pause)
                self._wait(pause)
                retries_used += 1
                continue
            except BaseException:
                self._count_sent()  # an interrupt mid-request: the request may have been billed
                raise
            self._count_sent()
            return response


class OpenAIGenerator(_SamplingRecord):
    """Generator client (OpenAI family, cfg.generator_model).

    Sends the model's declared temperature (0), JSON mode and reasoning
    effort, each only where the table declares it (spec F D-F29); a refusal
    of one is DeclaredParameterRefused, never learned. .usage accumulates
    the token counts the inference backend reports plus requests_sent, replies_with_usage,
    requests_refused (spec F D-F26 (g)) and requests_rejected_before_processing
    (spec F D-F32). B133: it also records the reasoning part of
    completion_tokens (completion_tokens_details.reasoning_tokens) as
    reasoning_tokens and replies_with_reasoning. The SDK's own retries are off
    (max_retries=0); the retry policy is the caller's (spec F D-F30).
    """

    inference_backend = "openai"

    def __init__(self, cfg: ModelConfig | GeneratorConfig, retry_policy: RetryPolicy = SERVICE_POLICY):
        from openai import OpenAI  # imported lazily so offline tests need no SDK

        self.model = cfg.generator_model
        self.usage = _new_usage()
        self._declared = cfg.generator_parameters
        self._retry_policy = retry_policy
        self._client = OpenAI(api_key=cfg.generator_api_key, max_retries=0)

    def _request_kwargs(self, messages: list[dict[str, str]]) -> dict:
        kwargs: dict = {"model": self.model, "messages": messages}
        declared = self._declared
        if declared is not None:
            if declared.temperature != NOT_APPLICABLE:
                kwargs["temperature"] = 0
            if declared.json_mode != NOT_APPLICABLE:
                kwargs["response_format"] = {"type": "json_object"}
            if declared.effort != NOT_APPLICABLE:
                kwargs["reasoning_effort"] = declared.effort
        return kwargs

    @staticmethod
    def _parameter_named(exc: BaseException, kwargs: dict) -> str | None:
        message = str(exc)
        for keyword, parameter in (("temperature", "temperature"), ("response_format", "json_mode"),
                                   ("reasoning_effort", "effort")):
            if keyword in kwargs and keyword in message:
                return parameter
        return None

    def complete(self, system: str, user: str) -> str:
        kwargs = self._request_kwargs([
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ])
        response = self._send(lambda: self._client.chat.completions.create(**kwargs),
                              lambda exc: self._parameter_named(exc, kwargs))
        self._count_reply(getattr(response, "usage", None), "prompt_tokens", "completion_tokens",
                          ("completion_tokens_details", "reasoning_tokens"))
        return response.choices[0].message.content or ""


class OpenAIDemoJudge(OpenAIGenerator):
    """DEC-24's demo judge: an OpenAI model as the judge, built from its
    own configuration (TERE4AI_DEMO_JUDGE_MODEL, its declared row), never from
    DEC-07's judge settings. It sends what its row declares, as the generator
    does; only the facade's judge routes build it.
    """

    def __init__(self, cfg: DemoJudgeConfig, retry_policy: RetryPolicy = SERVICE_POLICY):
        from openai import OpenAI  # imported lazily so offline tests need no SDK

        self.model = cfg.model
        self.usage = _new_usage()
        self._declared = cfg.parameters
        self._retry_policy = retry_policy
        self._client = OpenAI(api_key=cfg.api_key, max_retries=0)


class _AnthropicRequests(_SamplingRecord):
    """What the two Anthropic clients share: the inference backend, the absent
    JSON mode parameter and the reading of a refused declared parameter."""

    inference_backend = "anthropic"

    @property
    def json_mode(self) -> str:
        """The Anthropic clients have no JSON mode parameter; every anthropic row declares N/A."""
        return NOT_APPLICABLE

    @staticmethod
    def _parameter_named(exc: BaseException, kwargs: dict) -> str | None:
        message = str(exc)
        if "temperature" in kwargs and "temperature" in message:
            return "temperature"
        if "output_config" in kwargs and ("effort" in message or "output_config" in message):
            return "effort"
        return None


class AnthropicJudge(_AnthropicRequests):
    """Judge client (independent Claude family, cfg.judge_model).

    Sends the model's declared temperature (0) and effort (output_config),
    each only where the table declares it (spec F D-F29); a refusal of one
    is DeclaredParameterRefused, never learned. The output cap defaults to
    16000 tokens because current Claude models think before answering and
    the thinking counts against max_tokens: the former 2048 would have
    truncated the judge's JSON mid-rationale. Only text blocks are returned; thinking
    blocks (empty by default) are skipped. .usage accumulates
    the token counts the inference backend reports plus requests_sent, replies_with_usage,
    requests_refused (spec F D-F26 (g)) and requests_rejected_before_processing
    (spec F D-F32); a response without a complete
    usage block adds to calls and requests_sent only (thinking tokens are
    inside output_tokens; B133: the reported figure, output_tokens_details.
    thinking_tokens, is recorded too as reasoning_tokens and
    replies_with_reasoning, never added to output_tokens). The SDK's own retries are off (max_retries=0);
    the retry policy is the caller's (spec F D-F30).
    """

    def __init__(self, cfg: ModelConfig, max_tokens: int = 16000, retry_policy: RetryPolicy = SERVICE_POLICY):
        import anthropic  # imported lazily so offline tests need no SDK

        self.model = cfg.judge_model
        self.usage = _new_usage()
        self._declared = cfg.judge_parameters
        self._retry_policy = retry_policy
        self._max_tokens = max_tokens
        self._client = anthropic.Anthropic(api_key=cfg.judge_api_key, max_retries=0)

    def _request_kwargs(self, system: str, user: str) -> dict:
        kwargs: dict = dict(
            model=self.model,
            max_tokens=self._max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        declared = self._declared
        if declared is not None:
            if declared.temperature != NOT_APPLICABLE:
                kwargs["temperature"] = 0
            if declared.effort != NOT_APPLICABLE:
                kwargs["output_config"] = {"effort": declared.effort}
        return kwargs

    def complete(self, system: str, user: str) -> str:
        kwargs = self._request_kwargs(system, user)
        response = self._send(lambda: self._client.messages.create(**kwargs),
                              lambda exc: self._parameter_named(exc, kwargs))
        self._count_reply(getattr(response, "usage", None), "input_tokens", "output_tokens",
                          ("output_tokens_details", "thinking_tokens"))
        return "".join(
            block.text for block in response.content if getattr(block, "type", "") == "text"
        )


# B193: the stop reasons whose reply is the model's whole answer; any other
# (refusal, max_tokens, model_context_window_exceeded, ...) is ReplyNotUsable.
USABLE_STOP_REASONS = ("end_turn", "stop_sequence")
CACHE_USAGE_KEYS = ("cache_creation_input_tokens", "cache_read_input_tokens")
# B193 fix round 1 (F1, F3): characters per token of an anthropic model,
# chars_per_token_anthropic of scripts/estimate_benchmark_cost.py (measured on
# Opus 5, whose tokenizer Fable 5.2 shares), for the estimated input of a failed
# attempt that reported no usage (the ceiling's worst case is not an average:
# request_worst_case_usd, fix round 2).
CHARS_PER_TOKEN_ANTHROPIC = 2.92
# F3: what AnthropicGenerator counts for an attempt that failed:
# failed_attempts_with_usage, the attempts whose usage the stream had reported
# before it failed (that usage is added to the token figures); and
# unreported_attempts with unreported_input_tokens, the attempts that failed
# with no usage reported, counted as their estimated input, which usage_cost
# prices at the cache write price.
FAILED_ATTEMPT_KEYS = ("failed_attempts_with_usage", "unreported_attempts", "unreported_input_tokens")
# F4: one markdown fence around the whole reply (```json or ``` with nothing
# else on its line, then the closing ```), with no fence inside it; fix round 2
# (G2): the line endings around the fences may be CRLF.
_JSON_FENCE = re.compile(r"\A\s*```(?:json)?[ \t]*\r?\n((?:(?!```).)*?)(?:\r?\n)?[ \t]*```\s*\Z", re.DOTALL)
# Fix round 2 (G1): the admission check's worst case of one request is a true
# upper bound, never the measured average: no token is shorter than one UTF-8
# byte, so the input is at most its UTF-8 byte count (system plus user), plus
# REQUEST_FRAMING_TOKENS for what the request adds around the text (roles,
# blocks, the system's framing), all at the cache write price, as if the
# request missed the cache; and max_tokens at the output price.
REQUEST_FRAMING_TOKENS = 2_000
GENERATOR_MAX_TOKENS = 32_000


def request_worst_case_usd(system: str, user: str, price: dict, max_tokens: int) -> float:
    """G1: the most one request can cost, in USD at list price, for the ceiling."""
    input_tokens = len(system.encode("utf-8")) + len(user.encode("utf-8")) + REQUEST_FRAMING_TOKENS
    return (input_tokens * float(price["cache_write_5m"])
            + max_tokens * float(price["output"])) / TOKENS_PER_PRICE_UNIT


def strip_json_fence(text: str) -> str:
    """B193 fix round 1 (F4): the text inside one markdown fence that surrounds
    the whole reply (prompt v12 shows its example reply inside a json fence, and
    the anthropic row sends no JSON mode); any other text is returned unchanged,
    a fence in the middle of the text or two fences included."""
    match = _JSON_FENCE.match(text)
    return match.group(1) if match else text


def estimated_input_tokens(system: str, user: str) -> int:
    """The input tokens of one request at CHARS_PER_TOKEN_ANTHROPIC, rounded up."""
    return math.ceil((len(system) + len(user)) / CHARS_PER_TOKEN_ANTHROPIC)


class ReplyNotUsable(Exception):
    """B193 (plan R5): the inference backend answered, but the reply is not an
    answer to parse: the model refused (stop_reason "refusal", with the
    category stop_details gives when it gives one) or the reply was cut
    (stop_reason "max_tokens" and any other stop reason outside
    USABLE_STOP_REASONS). The reply was billed and is counted in the usage;
    it is never parsed, never sent again and never sent to another model.
    Not a RuntimeError or ValueError, so no parse handler absorbs it; the
    caller records it on the item and goes on to the next one."""

    def __init__(self, model: str, stop_reason: str | None, category: str | None = None,
                 explanation: str | None = None, max_tokens: int | None = None):
        self.model, self.stop_reason, self.category, self.explanation = model, stop_reason, category, explanation
        if stop_reason == "refusal":
            text = f"{model} refused the request (stop_reason refusal, category {category or 'not given'})"
        elif stop_reason == "max_tokens":
            text = f"the reply of {model} was cut at max_tokens {max_tokens} (stop_reason max_tokens); not parsed"
        else:
            text = f"the reply of {model} ended with stop_reason {stop_reason}; not parsed"
        super().__init__(text)

    def as_record(self) -> dict[str, str | None]:
        return {"stop_reason": self.stop_reason, "category": self.category, "explanation": self.explanation}


class AnthropicGenerator(_AnthropicRequests):
    """A generator client on the anthropic backend for a model the caller names
    and config/model_parameters.json declares (B193: the benchmark's facts by
    claude-fable-5-2, a comparison set beside the generator of record).

    It sends the declared effort (output_config) and temperature only where
    the row declares them, and no thinking parameter (Fable 5.2 always thinks
    and refuses any thinking setting other than adaptive). The system prompt
    is one text block with cache_control ephemeral, the 5 minute cache (plan
    R4), so calls that share it read what the call before wrote; a price row
    without both cache prices is refused before any call (plan R3). The reply
    is read by streaming with max_tokens 32000 by default (plan R6), since the
    model's thinking counts against max_tokens. A refusal or a cut reply is
    ReplyNotUsable (plan R5); no fallbacks parameter is sent, so a refused
    request never goes to another model. .usage holds the counts of the
    other clients plus cache_creation_input_tokens and cache_read_input_tokens,
    which Anthropic's input_tokens leaves out, and the counts of failed
    attempts (FAILED_ATTEMPT_KEYS). The SDK's own retries are off
    (max_retries=0); the retry policy is the caller's (spec F D-F30). The API
    key is used to build the SDK client only.

    max_usd (fix round 1, F1), when given, is a hard ceiling: before every
    attempt, a retry and an elicitor's second attempt included, the client
    raises CostStop, sending nothing, when the spend so far (usage_cost of its
    usage, the failed attempts included) plus the worst case of that request
    would pass it. The worst case is request_worst_case_usd (fix round 2, G1):
    the request's input as its UTF-8 byte count plus REQUEST_FRAMING_TOKENS at
    the cache write price, as if it missed the cache, and max_tokens at the
    output price. A reply wrapped in one markdown fence is returned without it
    (strip_json_fence, F4).
    """

    def __init__(self, parameters: ModelParameters, api_key: str, price: dict, max_tokens: int = GENERATOR_MAX_TOKENS,
                 retry_policy: RetryPolicy = SERVICE_POLICY, max_usd: float | None = None):
        if parameters.inference_backend != "anthropic":
            raise ConfigurationError(
                f"configuration error: {parameters.model_id!r} is declared with inference backend "
                f"{parameters.inference_backend}, but the anthropic generator is configured to use it")
        missing = missing_cache_prices(price)
        if missing:
            raise ConfigurationError(
                f"configuration error: config/model_prices.json gives {parameters.model_id!r} no "
                f"{' and no '.join(missing)} price; the client sends cache_control, so its spend cannot be known; "
                "no model call made")
        import anthropic  # imported lazily so offline tests need no SDK

        self.model = parameters.model_id
        self.usage = {**_new_usage(), **{key: 0 for key in (*CACHE_USAGE_KEYS, *FAILED_ATTEMPT_KEYS)}}
        self._declared = parameters
        self._retry_policy = retry_policy
        self._max_tokens = max_tokens
        self._price = price
        self._max_usd = max_usd
        self._client = anthropic.Anthropic(api_key=api_key, max_retries=0)

    def _request_kwargs(self, system: str, user: str) -> dict:
        kwargs: dict = dict(
            model=self.model,
            max_tokens=self._max_tokens,
            system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
            messages=[{"role": "user", "content": user}],
        )
        declared = self._declared
        if declared is not None:
            if declared.temperature != NOT_APPLICABLE:
                kwargs["temperature"] = 0
            if declared.effort != NOT_APPLICABLE:
                kwargs["output_config"] = {"effort": declared.effort}
        return kwargs

    def _count_cache(self, reported: object) -> None:
        if reported is None:
            return
        with self._usage_lock:
            for key in CACHE_USAGE_KEYS:
                value = getattr(reported, key, None)
                if isinstance(value, int):
                    self.usage[key] = self.usage.get(key, 0) + value

    def _check_ceiling(self, system: str, user: str) -> None:
        """F1: raise CostStop, before the attempt is sent, when the spend so far
        plus the worst case of the request (request_worst_case_usd, G1) would
        pass max_usd."""
        if self._max_usd is None:
            return
        with self._usage_lock:
            usage = dict(self.usage)
        spent = usage_cost(usage, self._price)
        worst = request_worst_case_usd(system, user, self._price, self._max_tokens)
        if spent + worst > self._max_usd:
            raise CostStop(spent, self._max_usd)

    def _count_failed_attempt(self, stream: object, exc: BaseException, input_tokens: int) -> None:
        """F3: an attempt that failed after it was sent. The usage the stream had
        reported is added once (the success path never runs for it); with none
        reported, the attempt counts as its estimated input, unless the backend
        answered with a status rejected before processing (spec F D-F32), which is
        taken not to be billed."""
        reported = None
        if stream is not None:
            try:
                reported = getattr(stream.current_message_snapshot, "usage", None)
            except Exception:  # noqa: BLE001  no event received yet: the SDK holds no snapshot
                reported = None
        figures = {key: getattr(reported, key, None)
                   for key in ("input_tokens", "output_tokens", *CACHE_USAGE_KEYS)} if reported is not None else {}
        figures = {key: value for key, value in figures.items() if isinstance(value, int)}
        with self._usage_lock:
            if figures:
                for key, value in figures.items():
                    self.usage[key] = self.usage.get(key, 0) + value
                self.usage["failed_attempts_with_usage"] += 1
            elif getattr(exc, "status_code", None) not in REJECTED_BEFORE_PROCESSING_STATUSES:
                self.usage["unreported_attempts"] += 1
                self.usage["unreported_input_tokens"] += input_tokens

    def complete(self, system: str, user: str) -> str:
        kwargs = self._request_kwargs(system, user)
        input_tokens = estimated_input_tokens(system, user)

        def request():
            stream = None
            try:
                with self._client.messages.stream(**kwargs) as opened:
                    stream = opened
                    return opened.get_final_message()
            except BaseException as exc:
                self._count_failed_attempt(stream, exc, input_tokens)
                raise

        response = self._send(request, lambda exc: self._parameter_named(exc, kwargs),
                              before_attempt=lambda: self._check_ceiling(system, user))
        reported = getattr(response, "usage", None)
        self._count_reply(reported, "input_tokens", "output_tokens", ("output_tokens_details", "thinking_tokens"))
        self._count_cache(reported)
        stop_reason = getattr(response, "stop_reason", None)
        if stop_reason not in USABLE_STOP_REASONS:
            details = getattr(response, "stop_details", None)
            raise ReplyNotUsable(self.model, stop_reason, getattr(details, "category", None),
                                 getattr(details, "explanation", None), self._max_tokens)
        return strip_json_fence("".join(
            block.text for block in response.content if getattr(block, "type", "") == "text"
        ))


class FakeClient:
    """Scripted offline client for unit tests. Never calls a network.

    scripted maps a substring key (typically a source node id) to either a
    single response string or a list of response strings consumed in order,
    which lets tests script a parse failure followed by a retry. Every call
    is recorded in .calls as (system, user) so tests can assert on inputs.

    B164: complete() runs under a lock, so a test can call one FakeClient from
    several threads; give each item a key of its own (for instance "Source unit
    node id: <id>\n"), since two threads matching one key with a list of
    replies take them in an order no test controls.
    """

    def __init__(self, scripted: dict, model: str = "fake-model"):
        self.model = model
        self._scripted = {key: list(value) if isinstance(value, list) else [value]
                          for key, value in scripted.items()}
        self.calls: list[tuple[str, str]] = []
        self._lock = threading.Lock()

    def complete(self, system: str, user: str) -> str:
        with self._lock:
            self.calls.append((system, user))
            for key, responses in self._scripted.items():
                if key in user:
                    if len(responses) > 1:
                        return responses.pop(0)
                    return responses[0]
            raise KeyError(f"FakeClient has no scripted response matching this input; keys: {sorted(self._scripted)}")
