"""Helpers for validating FortiManager operation responses."""

from dataclasses import dataclass
from typing import Optional

from pyfortimanager.core.errors import FortiManagerError


@dataclass(frozen=True)
class Status:
    code: int
    message: Optional[str] = None


def read_status(result):
    if not isinstance(result, dict):
        raise FortiManagerError("Missing FortiManager result.")
    status = result.get("status")
    if not isinstance(status, dict) or type(status.get("code")) is not int:
        raise FortiManagerError("Invalid FortiManager status.")
    message = status.get("message")
    if message is not None and not isinstance(message, str):
        raise FortiManagerError("Invalid FortiManager status.")
    return Status(code=status["code"], message=message)


def first_result(payload):
    results = payload.get("result") if isinstance(payload, dict) else None
    if not isinstance(results, list) or not results:
        raise FortiManagerError("Missing FortiManager result.")
    result = results[0]
    read_status(result)
    return result


def require_success(result):
    status = read_status(result)
    if status.code != 0:
        raise FortiManagerError(status.message or f"FortiManager error {status.code}.")


def inventory(result, *, allow_missing=False):
    require_success(result)
    if allow_missing and "data" not in result:
        return []
    rows = result.get("data")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise FortiManagerError("Invalid FortiManager inventory.")
    return rows
