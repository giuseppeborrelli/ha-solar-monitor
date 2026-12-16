"""Minimal client for the Solar Monitor local status page (GET /status.json)."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .const import REQUEST_TIMEOUT, STATUS_PATH


class SolarMonitorError(Exception):
    """The display could not be reached or answered with invalid data."""


async def async_fetch_status(
    session: aiohttp.ClientSession, host: str, port: int
) -> dict[str, Any]:
    """Return the decoded /status.json of a display."""
    url = f"http://{host}:{port}{STATUS_PATH}"
    try:
        async with asyncio.timeout(REQUEST_TIMEOUT):
            async with session.get(url) as resp:
                resp.raise_for_status()
                data = await resp.json(content_type=None)
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        raise SolarMonitorError(f"{url}: {err}") from err
    if not isinstance(data, dict) or not data.get("device_id"):
        raise SolarMonitorError(f"{url}: unexpected answer")
    return data
