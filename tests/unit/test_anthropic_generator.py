"""AnthropicGenerator, the cache prices and their spend (B193, thesis plan
sdd/2026-12-02-B193-fable-elicitation, rulings R3 to R6).

Offline: the Anthropic SDK client is a mock (tests/unit/anthropic_mock_sdk.py),
so no request leaves the process and no key is read.
"""

from __future__ import annotations

import json

import pytest
from tests.fixtures.model_parameters import declared, write_table
from tests.unit.anthropic_mock_sdk import FailsMidStream, install, message

from tere4ai.extract_norms.model_clients import (
    GENERATOR_MAX_TOKENS,
    REQUEST_FRAMING_TOKENS,
    SERVICE_POLICY,
    USAGE_KEYS,
    AnthropicGenerator,
    AnthropicJudge,
    ReplyNotUsable,
    request_worst_case_usd,
    strip_json_fence,
)
from tere4ai.judge.config import (
    ConfigurationError,
    DeclaredParameterRefused,
    ModelConfigError,
    anthropic_api_key,
    elicitor_public_dict,
    load_elicitor_parameters,
    load_model_prices,
    missing_cache_prices,
)
from tere4ai.rejudge.cost import CostStop, usage_cost

PRICE = {"input": 8.0, "output": 40.0, "cache_write_5m": 10.0, "cache_read": 0.2}
ROW = declared("claude-x", "anthropic", temperature="N/A", effort="high")


def _client(monkeypatch, replies, row=ROW, price=PRICE, **kw):
    sdk = install(monkeypatch, replies)
    client = AnthropicGenerator(row, "test-key", price, **kw)
    client._wait = staticmethod(lambda seconds: None)
    return client, sdk


def test_the_request_carries_the_cached_system_block_the_effort_and_no_temperature_or_thinking(monkeypatch):
    client, sdk = _client(monkeypatch, [message('{"a": 1}')])
    assert client.complete("the system prompt", "a scoring system for loans") == '{"a": 1}'
    (request,) = sdk.requests
    assert request == {
        "model": "claude-x",
        "max_tokens": 32000,
        "system": [{"type": "text", "text": "the system prompt", "cache_control": {"type": "ephemeral"}}],
        "messages": [{"role": "user", "content": "a scoring system for loans"}],
        "output_config": {"effort": "high"},
    }
    assert "temperature" not in request and "thinking" not in request and "fallbacks" not in request
    assert sdk.built_with == {"api_key": "test-key", "max_retries": 0}
    assert client.inference_backend == "anthropic" and client.json_mode == "N/A" and client.effort == "high"


def test_a_declared_temperature_is_sent_as_the_judge_sends_it(monkeypatch):
    client, sdk = _client(monkeypatch, [message()], row=declared("claude-x", "anthropic", temperature="0"))
    client.complete("s", "u")
    assert sdk.requests[0]["temperature"] == 0


def test_the_usage_records_the_cache_tokens_and_the_spend_prices_them(monkeypatch):
    client, _ = _client(monkeypatch, [message(cache_write=1000), message(cache_read=1000)])
    client.complete("s", "u")
    client.complete("s", "u")
    assert set(client.usage) == {*USAGE_KEYS, "cache_creation_input_tokens", "cache_read_input_tokens",
                                 "failed_attempts_with_usage", "unreported_attempts", "unreported_input_tokens"}
    assert client.usage["input_tokens"] == 100 and client.usage["output_tokens"] == 400
    assert client.usage["cache_creation_input_tokens"] == 1000 and client.usage["cache_read_input_tokens"] == 1000
    assert client.usage["reasoning_tokens"] == 300 and client.usage["requests_sent"] == 2
    # 100 * 8 + 400 * 40 + 1000 * 10 + 1000 * 0.2 = 27,000 USD per million tokens
    assert usage_cost(client.usage, PRICE) == pytest.approx(0.027)


def test_a_refusal_is_raised_with_its_category_counted_and_never_sent_again(monkeypatch):
    client, sdk = _client(monkeypatch, [message("", "refusal", category="cyber"), message()])
    with pytest.raises(ReplyNotUsable) as raised:
        client.complete("s", "u")
    assert len(sdk.requests) == 1
    assert raised.value.as_record() == {"stop_reason": "refusal", "category": "cyber", "explanation": "declined"}
    assert str(raised.value) == "claude-x refused the request (stop_reason refusal, category cyber)"
    assert client.usage["calls"] == 1 and client.usage["requests_sent"] == 1 and client.usage["output_tokens"] == 200
    assert not isinstance(raised.value, (RuntimeError, ValueError))


def test_a_refusal_without_a_category_says_so(monkeypatch):
    client, _ = _client(monkeypatch, [message("", "refusal")])
    with pytest.raises(ReplyNotUsable, match="category not given"):
        client.complete("s", "u")


@pytest.mark.parametrize("stop_reason", ["max_tokens", "model_context_window_exceeded"])
def test_a_cut_reply_is_raised_and_never_parsed(monkeypatch, stop_reason):
    client, sdk = _client(monkeypatch, [message('{"flags": {"a": tr', stop_reason)])
    with pytest.raises(ReplyNotUsable) as raised:
        client.complete("s", "u")
    assert raised.value.stop_reason == stop_reason and raised.value.category is None
    assert "not parsed" in str(raised.value) and len(sdk.requests) == 1
    if stop_reason == "max_tokens":
        assert "cut at max_tokens 32000" in str(raised.value)


def test_a_failure_that_may_pass_is_sent_again_under_the_retry_policy(monkeypatch):
    class Overloaded(Exception):
        status_code = 529

    client, sdk = _client(monkeypatch, [Overloaded("overloaded"), message()])
    assert client.complete("s", "u") == '{"flags": {}}'
    assert len(sdk.requests) == 2 and client.usage["requests_sent"] == 2 and client.usage["requests_refused"] == 1
    assert client._retry_policy is SERVICE_POLICY


def test_a_refused_declared_effort_is_a_configuration_error(monkeypatch):
    class BadRequest(Exception):
        status_code = 400

    client, _ = _client(monkeypatch, [BadRequest("output_config.effort: unsupported value")])
    with pytest.raises(DeclaredParameterRefused, match="refused the declared effort high"):
        client.complete("s", "u")


@pytest.mark.parametrize("missing", ["cache_write_5m", "cache_read"])
def test_a_price_row_without_a_cache_price_is_refused_before_the_sdk_is_built(monkeypatch, missing):
    sdk = install(monkeypatch, [message()])
    price = {k: v for k, v in PRICE.items() if k != missing}
    with pytest.raises(ConfigurationError, match=f"no {missing} price"):
        AnthropicGenerator(ROW, "test-key", price)
    assert sdk.built_with == {} and sdk.requests == []


def test_an_openai_row_is_refused(monkeypatch):
    sdk = install(monkeypatch, [message()])
    with pytest.raises(ConfigurationError, match="inference backend openai"):
        AnthropicGenerator(declared("g", "openai"), "test-key", PRICE)
    assert sdk.built_with == {}


def test_the_judge_keeps_its_request():
    """B193 moved what the two Anthropic clients share into one base; the judge's request is unchanged."""
    judge = AnthropicJudge.__new__(AnthropicJudge)
    judge.model, judge._max_tokens, judge._declared = "claude-j", 16000, ROW
    assert judge._request_kwargs("s", "u") == {"model": "claude-j", "max_tokens": 16000, "system": "s",
                                               "messages": [{"role": "user", "content": "u"}],
                                               "output_config": {"effort": "high"}}
    assert judge.json_mode == "N/A" and judge.inference_backend == "anthropic"


# The price table (plan R3)

def _price_row(**extra):
    return {"inference_backend": "anthropic", "input": "8.00", "output": "40.00", "batch_input": "4.00",
            "batch_output": "20.00", "pricing": {"url": "https://prices.example.invalid", "read_on": "2026-12-02"},
            **extra}


def _prices(tmp_path, rows):
    path = tmp_path / "prices.json"
    path.write_text(json.dumps({"schema_version": 1, "models": rows}), encoding="utf-8")
    return path


def test_the_cache_prices_are_read_as_floats_and_rows_without_them_stay_valid(tmp_path):
    prices = load_model_prices(_prices(tmp_path, {
        "with": _price_row(cache_write_5m="10.00", cache_read="0.20"), "without": _price_row()}))
    assert prices["with"]["cache_write_5m"] == 10.0 and prices["with"]["cache_read"] == 0.2
    assert "cache_read" not in prices["without"] and prices["without"]["input"] == 8.0
    assert missing_cache_prices(prices["with"]) == [] and missing_cache_prices(prices["without"]) == [
        "cache_write_5m", "cache_read"]


@pytest.mark.parametrize(("value", "problem"), [("-1", "cache_read is negative"),
                                                 ("cheap", "cache_read is not a decimal string")])
def test_a_malformed_cache_price_is_refused(tmp_path, value, problem):
    with pytest.raises(ConfigurationError, match=problem):
        load_model_prices(_prices(tmp_path, {"m": _price_row(cache_read=value)}))


def test_the_repositorys_fable_row_holds_the_quoted_prices():
    row = load_model_prices()["claude-fable-5-2"]
    assert (row["input"], row["output"], row["batch_input"], row["batch_output"]) == (8.0, 40.0, 4.0, 20.0)
    assert (row["cache_write_5m"], row["cache_read"]) == (10.0, 0.2)
    assert row["pricing"]["read_on"] == "2026-12-02"
    assert "| Claude Fable 5.2 | $8 / MTok | $10 / MTok | $16 / MTok | $0.20 / MTok<sup>1</sup> | $40 / MTok |" in row["quote"]


def test_usage_with_cache_tokens_and_a_row_without_the_price_is_a_configuration_error():
    plain = {"input": 8.0, "output": 40.0}
    assert usage_cost({"input_tokens": 1000, "output_tokens": 0, "cache_read_input_tokens": 0}, plain) == 0.008
    with pytest.raises(ConfigurationError, match="no cache_read price"):
        usage_cost({"input_tokens": 1000, "cache_read_input_tokens": 5}, plain)


# The declaration of the model that elicits

def test_the_elicitor_row_is_an_anthropic_row_and_its_digest_follows_the_row(tmp_path):
    path = write_table(tmp_path / "parameters.json", ROW, declared("g", "openai"))
    row = load_elicitor_parameters("claude-x", path)
    public = elicitor_public_dict(row)
    assert public["elicitor_model"] == "claude-x" and public["elicitor_effort"] == "high"
    assert public["elicitor_temperature"] == "N/A" and public["elicitor_inference_backend"] == "anthropic"
    other = elicitor_public_dict(declared("claude-x", "anthropic", temperature="N/A", effort="max"))
    assert other["model_parameters_sha256"] != public["model_parameters_sha256"]
    with pytest.raises(ConfigurationError, match="declares no row for model 'claude-y'"):
        load_elicitor_parameters("claude-y", path)
    with pytest.raises(ConfigurationError, match="inference backend openai"):
        load_elicitor_parameters("g", path)


def test_the_repositorys_fable_row_is_declared_as_read():
    row = load_elicitor_parameters("claude-fable-5-2")
    assert (row.temperature, row.effort, row.json_mode) == ("N/A", "high", "N/A")
    assert row.documentation_read_on == "2026-12-02"


def test_the_api_key_is_refused_when_unset_and_never_named_by_value():
    with pytest.raises(ModelConfigError, match="ANTHROPIC_API_KEY"):
        anthropic_api_key({})
    assert anthropic_api_key({"ANTHROPIC_API_KEY": "k-test"}) == "k-test"


# Fix round 1 of B193 task 1

# F1: the ceiling is checked before every physical request. Fix round 2 (G1): the
# worst case of a request of 292 + 292 characters (584 UTF-8 bytes) is 584 + 2,000
# framing tokens at the cache write price and max_tokens at the output price:
# 2,584 * 10 + 32,000 * 40 = 1,305,840 per million, 1.30584 USD.
SYSTEM, USER = "s" * 292, "u" * 292


def test_a_request_whose_worst_case_would_pass_the_ceiling_is_never_sent(monkeypatch):
    client, sdk = _client(monkeypatch, [message()], max_usd=1.0)
    with pytest.raises(CostStop, match="spent 0.0000 USD of 1.0000 USD"):
        client.complete(SYSTEM, USER)
    assert sdk.requests == [] and client.usage["requests_sent"] == 0


def test_the_ceiling_counts_what_was_spent_before_each_request(monkeypatch):
    # after one reply (50 * 8 + 200 * 40 = 8,400 per million, 0.0084 USD) the second
    # request's worst case brings the total to 1.31424 USD, past 1.31
    client, sdk = _client(monkeypatch, [message(), message()], max_usd=1.31)
    client.complete(SYSTEM, USER)
    with pytest.raises(CostStop, match="spent 0.0084 USD of 1.3100 USD"):
        client.complete(SYSTEM, USER)
    assert len(sdk.requests) == 1


def test_a_retry_of_the_retry_policy_is_checked_against_the_ceiling_too(monkeypatch):
    class Overloaded(Exception):
        status_code = 529

    # the failed attempt reported no usage, so it counts as its estimated 200 input tokens
    # (584 / 2.92) at the cache write price (0.002 USD); the retry's worst case would then
    # bring the total to 1.30784 USD, past 1.307
    client, sdk = _client(monkeypatch, [Overloaded("busy"), message()], max_usd=1.307)
    with pytest.raises(CostStop):
        client.complete(SYSTEM, USER)
    assert len(sdk.requests) == 1 and client.usage["unreported_attempts"] == 1


def test_without_a_ceiling_the_client_sends_as_before(monkeypatch):
    client, sdk = _client(monkeypatch, [message()])
    client.complete(SYSTEM, USER)
    assert len(sdk.requests) == 1


# F3: the usage of a failed attempt is kept

def test_usage_reported_before_a_stream_failed_is_added_once(monkeypatch):
    class Dropped(Exception):
        status_code = 500

    partial = message(input_tokens=50, output_tokens=30, cache_write=1000, thinking_tokens=0)
    client, _ = _client(monkeypatch, [FailsMidStream(partial, Dropped("stream lost")),
                                      message(input_tokens=50, output_tokens=200, cache_read=1000)])
    assert client.complete("s", "u") == '{"flags": {}}'
    assert client.usage["input_tokens"] == 100 and client.usage["output_tokens"] == 230
    assert client.usage["cache_creation_input_tokens"] == 1000 and client.usage["cache_read_input_tokens"] == 1000
    assert client.usage["calls"] == 1 and client.usage["replies_with_usage"] == 1
    assert client.usage["failed_attempts_with_usage"] == 1 and client.usage["unreported_attempts"] == 0
    assert client.usage["requests_sent"] == 2


def test_an_attempt_that_failed_with_no_usage_is_counted_at_the_cache_write_price(monkeypatch):
    class Overloaded(Exception):
        status_code = 529

    client, _ = _client(monkeypatch, [Overloaded("busy"), message(input_tokens=0, output_tokens=0)])
    client.complete(SYSTEM, USER)
    assert client.usage["unreported_attempts"] == 1 and client.usage["unreported_input_tokens"] == 200
    assert client.usage["input_tokens"] == 0
    # 200 * 10 = 2,000 per million
    assert usage_cost(client.usage, PRICE) == pytest.approx(0.002)


def test_a_status_rejected_before_processing_is_not_counted_as_spend(monkeypatch):
    """Spec F D-F32: the seven statuses are taken not to be billed; the attempt is
    counted in requests_rejected_before_processing, not as unreported spend."""
    class TooMany(Exception):
        status_code = 429

    client, _ = _client(monkeypatch, [TooMany("slow down"), message()])
    client.complete(SYSTEM, USER)
    assert client.usage["unreported_attempts"] == 0 and client.usage["requests_rejected_before_processing"] == 1


def test_unreported_input_with_a_row_without_the_cache_write_price_is_a_configuration_error():
    with pytest.raises(ConfigurationError, match="no cache_write_5m price"):
        usage_cost({"unreported_input_tokens": 5}, {"input": 8.0, "output": 40.0})


# F4: one surrounding markdown fence is taken off the reply

@pytest.mark.parametrize(("reply", "expected"), [
    ('```json\n{"a": 1}\n```', '{"a": 1}'),
    ('  \n```json\n{"a": 1}\n```\n  ', '{"a": 1}'),
    ('```\n{"a": 1}\n```', '{"a": 1}'),
    ('```json\n{"a": 1}```', '{"a": 1}'),
    ('{"a": 1}', '{"a": 1}'),
    ('the facts:\n```json\n{"a": 1}\n```', 'the facts:\n```json\n{"a": 1}\n```'),
    ('```json\n{"a": 1}\n```\nand\n```json\n{"b": 2}\n```',
     '```json\n{"a": 1}\n```\nand\n```json\n{"b": 2}\n```'),
    ('{"a": "```"}', '{"a": "```"}'),
])
def test_one_surrounding_fence_is_taken_off_and_anything_else_is_unchanged(reply, expected):
    assert strip_json_fence(reply) == expected


def test_a_fenced_reply_reaches_the_caller_without_its_fence(monkeypatch):
    client, _ = _client(monkeypatch, [message('```json\n{"features": {}}\n```')])
    assert json.loads(client.complete("s", "u")) == {"features": {}}



# Fix round 2 of B193 task 1

def test_the_worst_case_is_an_upper_bound_not_the_measured_average(monkeypatch):
    """G1, the Codex probe: a reply reporting more input tokens than characters over 2.92
    (584 for 584 characters) and 32,000 output tokens. Call 1 costs 584 * 8 + 32,000 * 40 =
    1,284,672 per million. Before call 2 the average would have given 200 * 10 + 1,280,000 =
    1,282,000, a total of 2.566672 USD, under 2.58; the upper bound gives 2,584 * 10 +
    1,280,000 = 1,305,840, a total of 2.590512 USD, past it, so call 2 is never sent."""
    probe = message(input_tokens=584, output_tokens=32_000)
    client, sdk = _client(monkeypatch, [probe, probe], max_usd=2.58)
    client.complete(SYSTEM, USER)
    with pytest.raises(CostStop, match="spent 1.2847 USD of 2.5800 USD"):
        client.complete(SYSTEM, USER)
    assert len(sdk.requests) == 1


def test_the_worst_case_counts_utf8_bytes_and_the_framing(monkeypatch):
    # "é" is 2 UTF-8 bytes: 100 of them are 200 bytes, so 2,200 tokens at 10 and 32,000 at 40
    assert request_worst_case_usd("é" * 100, "", PRICE, 32_000) == pytest.approx((2_200 * 10 + 32_000 * 40) / 1e6)
    assert REQUEST_FRAMING_TOKENS == 2_000 and GENERATOR_MAX_TOKENS == 32_000


@pytest.mark.parametrize(("reply", "expected"), [
    ('```json\r\n{"a": 1}\r\n```', '{"a": 1}'),
    ('```json\r\n{"a": 1,\r\n "b": 2}\r\n```\r\n', '{"a": 1,\r\n "b": 2}'),
    ('```\r\n{"a": 1}\r\n```', '{"a": 1}'),
])
def test_a_fence_with_crlf_line_endings_is_taken_off_and_the_text_inside_kept(reply, expected):
    assert strip_json_fence(reply) == expected
