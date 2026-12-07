"""Free-hosting support: Neon/Postgres URLs and waiting out provider rate limits."""
import pytest

from backend.app import llm
from backend.app.db import normalize_url


@pytest.mark.parametrize("raw,expected", [
    ("postgresql://u:p@ep-x-pooler.neon.tech/db?sslmode=require", "postgresql+psycopg://u:p@ep-x-pooler.neon.tech/db?sslmode=require"),
    ("postgres://u:p@host/db", "postgresql+psycopg://u:p@host/db"),
    ("sqlite:///data/study.db", "sqlite:///data/study.db"),
    ("postgresql+psycopg://u:p@host/db", "postgresql+psycopg://u:p@host/db"),
])
def test_normalize_url(raw, expected):
    assert normalize_url(raw) == expected


class _Err(Exception):
    def __init__(self, msg, headers=None):
        super().__init__(msg)
        self.response = type("R", (), {"headers": headers or {}})()


def test_retry_after_parsing():
    assert llm._retry_after_seconds(_Err("x", {"retry-after": "3"})) == 3.0
    assert llm._retry_after_seconds(_Err("Please try again in 6.82s. Need more tokens?")) == pytest.approx(6.82)
    assert llm._retry_after_seconds(_Err("Please try again in 899.99ms.")) == pytest.approx(0.89999)
    assert llm._retry_after_seconds(_Err("Please try again in 1m26.4s.")) == pytest.approx(86.4)
    assert llm._retry_after_seconds(_Err("no hint")) == 5.0


def test_rate_limit_is_waited_out(monkeypatch):
    import httpx
    import openai

    calls = {"n": 0}
    resp = httpx.Response(429, request=httpx.Request("POST", "https://api.groq.com"), headers={"retry-after": "1"})

    def flaky(*a, **k):
        calls["n"] += 1
        if calls["n"] < 3:
            raise openai.RateLimitError("Rate limit reached. Please try again in 1s.", response=resp, body=None)
        return llm.LLMResult("ok", "m", None)

    slept = []
    monkeypatch.setattr(llm, "_openai_chat_once", flaky)
    monkeypatch.setattr(llm.time, "sleep", slept.append)
    assert llm._openai_chat(None, [], "m", None, 10).text == "ok"
    assert calls["n"] == 3 and len(slept) == 2 and all(s <= 30 for s in slept)
