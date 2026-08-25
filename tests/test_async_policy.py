from __future__ import annotations

import asyncio

from src import async_policy


def test_non_posix_install_keeps_default_policy(monkeypatch) -> None:
    current = asyncio.get_event_loop_policy()
    monkeypatch.setattr(async_policy.os, "name", "nt")

    async_policy.install_asyncio_policy()

    assert asyncio.get_event_loop_policy() is current
