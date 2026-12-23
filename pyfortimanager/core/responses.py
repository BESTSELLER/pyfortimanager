"""FortiManager JSON-RPC transport and operation results."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, ValidationError
from requests.exceptions import RequestException


class FortiManagerError(RequestException):
    """The appliance did not confirm the requested operation."""


class Status(BaseModel):
    model_config = ConfigDict(strict=True)

    code: int
    message: str | None = None


def read_status(result: object) -> Status:
    if not isinstance(result, dict):
        raise FortiManagerError("Missing FortiManager result.")
    try:
        return Status.model_validate(result.get("status"))
    except ValidationError as exc:
        raise FortiManagerError("Invalid FortiManager status.") from exc


def first_result(payload: object) -> dict:
    results = payload.get("result") if isinstance(payload, dict) else None
    if not isinstance(results, list) or not results:
        raise FortiManagerError("Missing FortiManager result.")
    result = results[0]
    read_status(result)
    return result


def require_success(result: dict) -> None:
    status = read_status(result)
    if status.code != 0:
        raise FortiManagerError(status.message or f"FortiManager error {status.code}.")


def inventory(result: dict, *, allow_missing: bool = False) -> list[dict]:
    require_success(result)
    # empty switch and ap inventories can omit data; explicit null is invalid
    if allow_missing and "data" not in result:
        return []
    rows = result.get("data")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise FortiManagerError("Invalid FortiManager inventory.")
    return rows
