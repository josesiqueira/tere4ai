"""A mock Anthropic SDK client for the tests of AnthropicGenerator (B193).

Mock data only: no network, no key. install() replaces anthropic.Anthropic
with a factory that returns one MockSdk, which records every request the
client streams and answers each with the next scripted reply (a message or an
exception to raise).
"""

from __future__ import annotations

from types import SimpleNamespace


def message(text: str = '{"flags": {}}', stop_reason: str = "end_turn", *, input_tokens: int = 50,
            output_tokens: int = 200, cache_write: int = 0, cache_read: int = 0, thinking_tokens: int = 150,
            category: str | None = None) -> SimpleNamespace:
    """A final message as get_final_message returns it: a thinking block (empty,
    as the model's default display gives it) before the text block."""
    stop_details = (SimpleNamespace(type="refusal", category=category, explanation="declined")
                    if stop_reason == "refusal" else None)
    return SimpleNamespace(
        content=[SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=text)],
        stop_reason=stop_reason,
        stop_details=stop_details,
        usage=SimpleNamespace(input_tokens=input_tokens, output_tokens=output_tokens,
                              cache_creation_input_tokens=cache_write, cache_read_input_tokens=cache_read,
                              output_tokens_details=SimpleNamespace(thinking_tokens=thinking_tokens)),
    )


class FailsMidStream:
    """A scripted reply whose stream raises after the backend reported usage:
    current_message_snapshot holds what the events received so far gave."""

    def __init__(self, snapshot: SimpleNamespace, error: BaseException):
        self.snapshot, self.error = snapshot, error


class _Stream:
    def __init__(self, reply):
        self._reply = reply

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    @property
    def current_message_snapshot(self):
        if isinstance(self._reply, FailsMidStream):
            return self._reply.snapshot
        return self._reply

    def get_final_message(self):
        if isinstance(self._reply, FailsMidStream):
            raise self._reply.error
        return self._reply


class MockSdk:
    def __init__(self, replies: list):
        self.replies = list(replies)
        self.requests: list[dict] = []
        self.built_with: dict = {}
        self.messages = SimpleNamespace(stream=self._stream)

    def _stream(self, **kwargs):
        self.requests.append(kwargs)
        reply = self.replies.pop(0)
        if isinstance(reply, BaseException):
            raise reply
        return _Stream(reply)


def install(monkeypatch, replies: list) -> MockSdk:
    """Replace anthropic.Anthropic for the test; returns the mock the client gets."""
    import anthropic

    sdk = MockSdk(replies)

    def factory(**kwargs):
        sdk.built_with = kwargs
        return sdk

    monkeypatch.setattr(anthropic, "Anthropic", factory)
    return sdk
