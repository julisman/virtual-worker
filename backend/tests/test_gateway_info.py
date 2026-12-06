"""GET /api/gateway/info: the Chat page reads ``defaultModel`` from it."""

import asyncio

import config
from routes import gateway_info


def _info(monkeypatch, default):
    monkeypatch.setattr(config, "MODEL_MAP", {})
    monkeypatch.setattr(config, "DEFAULT_MODEL", default)

    async def unmanaged():
        return {"healthy": False, "managed": False}
    monkeypatch.setattr(gateway_info.llama_manager, "status", unmanaged)
    return asyncio.run(gateway_info.gateway_info())


def test_default_model_reported_for_external_upstream(monkeypatch):
    info = _info(monkeypatch, "qwen4-35b-a3b")
    assert info["defaultModel"] == "qwen4-35b-a3b"
    assert info["resolvedModel"] == "qwen4-35b-a3b"


def test_no_default_model(monkeypatch):
    assert _info(monkeypatch, None)["defaultModel"] is None
